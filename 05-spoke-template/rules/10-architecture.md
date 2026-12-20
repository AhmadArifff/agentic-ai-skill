---
description: Backend Architecture Standards - Controller, Service, Repository, Model (app/**)
globs: app/**
---

# 10. Backend Architecture (Controller ➔ Service ➔ Repository)

Sistem `adminShuttleV3` menerapkan arsitektur berorientasi lapisan (*layered architecture*) yang memisahkan tanggung jawab secara tegas (*Separation of Concerns*).

```
   [ Client / Browser ]
            │
            ▼
    [ Controller ]      ──► Validasi Form Request & Otorisasi RBAC
            │
            ▼
      [ Service ]       ──► Logika Bisnis, Kalkulasi, Transformasi Finansial
            │
            ▼
    [ Repository ]      ──► Akses Database, Eloquent Model, Query Builder
            │
            ▼
     [ Database ]
```

---

## 1. Controller (`app/Http/Controllers/`)
* **Tanggung Jawab**:
  1. Menerima `Request` dari route HTTP.
  2. Memeriksa izin hak akses via `$this->permission('read'|'create'|'update'|'delete')`.
  3. Meneruskan data ke **Service** terkait.
  4. Mengembalikan respon: `View`, `JsonResponse`, atau `BinaryFileResponse` (download file).
* **Aturan Mutlak**:
  * ❌ **JANGAN** menulis logika perhitungan finansial di controller.
  * ❌ **JANGAN** memanggil `DB::table()`, Model Eloquent, atau query langsung.
  * ❌ **JANGAN** menginjeksi atau memanggil Repository secara langsung.

```php
// ✅ CONTOH YANG BENAR
namespace App\Http\Controllers\Settlement;

use App\Http\Controllers\Controller;
use App\Services\Settlement\SettlementPackageService;
use Illuminate\Http\Request;
use Illuminate\View\View;

class SettlementPackageController extends Controller
{
    protected SettlementPackageService $settlementService;

    public function __construct(SettlementPackageService $settlementService)
    {
        parent::__construct();
        $this->settlementService = $settlementService;
        $this->parent_url = 'settlement-packages/index';
    }

    public function index(Request $request): View
    {
        $this->permission('read');
        $filters = $request->only(['date_type', 'daterange', 'payment_method']);
        $result = $this->settlementService->getSettlementData($filters);

        return view('apps.settlements.package.index', $result);
    }
}
```

---

## 2. Service (`app/Services/`)
* **Tanggung Jawab**:
  1. Pusat seluruh logika bisnis (*business logic*), alur transaksi, dan perhitungan formula.
  2. Menginjeksi satu atau lebih **Repository**.
  3. Memanipulasi struktur data untuk kebutuhan tampilan atau ekspor file.
  4. Mengatur database transaction (`DB::beginTransaction()`, `commit()`, `rollback()`) bila terjadi mutasi multi-tabel.
* **Aturan Mutlak**:
  * ❌ **JANGAN** mengimpor Eloquent Model secara langsung di file Service.
  * ❌ **JANGAN** menulis kueri database SQL / `DB::table()` di dalam Service.
  * ❌ **DILARANG** menggunakan inline Fully Qualified Class Name (FQCN) seperti `\Illuminate\Support\Facades\Log::error(...)` atau `\Carbon\Carbon::now()` di dalam fungsi/metode. Seluruh class WAJIB di-import di atas berkas menggunakan `use`.
  * ✅ **Standar Error Handling**: Wajib mengembalikan `ServiceResult::failed($message, $code, $errors)` dan mencatat log via `Log::error(...)` sebelum me-return kegagalan (dilarang menelan error secara bisu tanpa log/pesan).

```php
// ✅ CONTOH YANG BENAR
namespace App\Services\Settlement;

use App\Repositories\Settlement\SettlementPackageRepository;

class SettlementPackageService
{
    protected SettlementPackageRepository $repository;

    public function __construct(SettlementPackageRepository $repository)
    {
        $this->repository = $repository;
    }

    public function getSettlementData(array $filters): array
    {
        $rawData = $this->repository->getSettlementPackages($filters);
        // Lakukan transformasi kalkulasi finansial di sini...
        return ['reportData' => $processed, 'summaryCards' => $summary];
    }
}
```

---

## 3. Repository (`app/Repositories/`)
* **Tanggung Jawab**:
  1. Satu-satunya lapisan yang berhak berkomunikasi dengan basis data.
  2. Mengeksekusi kueri menggunakan Eloquent Model atau Query Builder (`DB::table`).
  3. Melakukan filter SQL, join tabel, pencarian, dan pagination.
* **Aturan Mutlak**:
  * ❌ **JANGAN** menaruh logika bisnis atau formula kalkulasi aplikasi di Repository.
  * ❌ **JANGAN** mengembalikan respon HTTP dari Repository.

```php
// ✅ CONTOH YANG BENAR
namespace App\Repositories\Settlement;

use Illuminate\Support\Collection;
use Illuminate\Support\Facades\DB;

class SettlementPackageRepository
{
    public function getSettlementPackages(array $filters): Collection
    {
        return DB::table('connex.package_transaction as pt')
            ->leftJoin('outlets as dep', 'pt.from', '=', 'dep.code')
            ->where('pt.payment_status', 'paid')
            ->get();
    }
}
```

---

## 4. Model (`app/Models/`)
* **Tanggung Jawab**:
  1. Merepresentasikan struktur tabel database.
  2. Mendefinisikan relasi (`hasOne`, `hasMany`, `belongsTo`).
  3. Mendefinisikan cast atribut (`$casts`), accessor, mutator, dan local query scope.
* **Aturan Mutlak**:
  * ❌ **JANGAN** memanggil Model di Controller atau Service.
  * Model hanya boleh berinteraksi dengan **Repository**.

---

## 5. Standar Kontrak JSON Murni Endpoint GET & DataTables (Zero Raw HTML/Badge)
1. **DILARANG Mengirim Tag HTML / Badge Mentah di Payload JSON**:
   * Seluruh endpoint `GET` (DataTables AJAX, `JsonResource`, maupun API list/detail) **WAJIB hanya mengembalikan data terstruktur murni** (*primitive scalar*: string teks polos, integer/float numerik, boolean, ISO timestamp, URL bersih, atau array/object data).
   * **DILARANG KERAS** menyisipkan markup HTML (`<span class="badge ...">`, `<a href=...>`, `<div>`, `<i>`, `<br>`, atau tombol HTML `<button>`) di dalam Service, Repository, maupun `JsonResource`.
   * Pengecualian khusus format karakter seperti `'∞'` gunakan karakter Unicode langsung, bukan entitas HTML (`&infin;`).
2. **Keamanan Data, Anti-Error 500 & Pencarian Server-Side DataTables**:
   * Lapisan `Service` pada endpoint DataTables/AJAX wajib membungkus pengambilan & pemetaan data dalam `try/catch` yang mencatat error via `Log::error(...)` (import via `use`) serta mengembalikan JSON terstruktur kosong + flag pesan eror (status HTTP `500`), bukan HTML stack-trace/exception yang memicu `DataTables Ajax error`.
   * Parsing filter tanggal/parameter eksternal di `Repository` (misal `daterange` via `Carbon::parse`) wajib dilindungi blok `try/catch` agar input tidak valid tidak menjatuhkan query.
   * Jika DataTables memakai `serverSide: true`, `Repository` wajib memproses parameter `search[value]` secara aman pada kolom bisnis yang relevan.
3. **Alur Tanggung Jawab (*Separation of Concerns*)**:
   * **Backend (`Repository -> Service -> Resource/Controller`)**: Kueri, kalkulasi metrik/status mentah, format data murni (`type`, `status`, `delay_minutes`, `booked_count`, `net_profit`, dll.).
   * **Frontend (`public/js/apps/...`)**: Rendering visual badge, warna, ikon, link detail, dan tombol aksi via `columns[].render` dengan sanitasi XSS (`escapeHtml()`), sesuai [`rules/30-ui-frontend.md`](./30-ui-frontend.md) Bagian 12.

---

## 6. Standar Modularitas Backend, Batas Baris File (`<= 1.500` Baris) & Jaminan Preservasi Logic

Untuk mencegah lahirnya *God-Service* atau *God-Controller* (`>= 2.000` baris) lintas stack backend (Laravel/PHP, Node/TypeScript, Python/FastAPI):

1. **Batas Ukuran Berkas Backend (`app/**`, `src/server/**`, `api/**`)**:
   * **Sweet Spot (Ideal)**: `200 - 800` baris per file (hindari *premature abstraction* ke file @30 baris).
   * **Zona Peringatan**: `1.001 - 1.500` baris -> evaluasi pemecahan di tahap Review Task sebelum menambah fitur baru.
   * **Hard Cap Mutlak**: **`<= 1.500` baris** untuk setiap file baru maupun hasil refaktor.
2. **Protokol *Grandfather + Boy Scout***:
   * File legacy eksisting yang sudah `> 1.500` baris **tidak dibongkar mendadak** (0 risiko regresi), tetapi fitur baru pada domain tersebut **wajib diekstrak ke sub-service / helper baru** sehingga ukuran file lama tidak boleh bertambah.
3. **Pola Pemecahan & Reusable (*Rule of 2*)**:
   * Logika/kalkulasi/query yang dipakai **`>= 2` modul** wajib dipusatkan 1 kali:
     * **Pure Helper / Formula / Formatter** (`app/Support/`, `src/lib/`): kalkulasi, normalisasi nomor/tanggal, result wrapper.
     * **Shared Query / Master Lookup** (`app/Repositories/Shared/`, `src/repositories/shared/`): lookup master lintas-laporan.
     * **Pola *Facade Orchestrator*** (`app/Services/<Domain>/` atau `src/services/<domain>/`): pertahankan service induk sebagai facade tipis (~150-250 baris) yang mendelegasikan ke sub-service kohesif (`*PricingService`, `*PaymentService`, `*ExportService`) sehingga Controller/Route tidak perlu berubah.
4. **Jaminan Mutlak Preservasi Logic & Output (*Zero Logic Drift*)**:
   * Pemecahan file dilarang mengubah hasil perhitungan, struktur payload JSON, status HTTP, urutan data, atau perilaku transaksi.
   * Verifikasi batas ukuran berkas dengan `node .agents/scripts/check-file-size.mjs --changed` sebelum menyerahkan kode.

---

## 7. Integritas Kalkulasi Finansial (*Zero Hardcoded Fallback*) & Pola Reusable *Opt-In* Input Normalizer

1. **Zero Hardcoded Business/Financial Fallback**:
   * Semua kalkulasi tarif, harga, komisi, diskon, pajak, ongkir, refund, insentif, dan payout CPM wajib membaca 100% data real dari database/master/konfigurasi resmi.
   * Dilarang keras memakai fallback angka buatan saat nilai master `0` atau `NULL` (misal `$commission > 0 ? $commission : 30.0`); kembalikan validasi terstruktur (`HTTP 422`) beserta pesan ramah pengguna yang meminta kelengkapan data master.
2. **Pola Reusable *Opt-In* Input Normalizer & Validator**:
   * Untuk jenis input berulang lintas form (contoh: Nama Orang yang harus bersih dari angka/simbol acak seperti `DADANG****` serta menormalisasi apostrof/tanda hubung menjadi spasi aman, atau Nomor HP/Telepon), pusatkan logika sanitasi dan aturan validasinya ke 1 helper + 1 rule reusable (`Support/PersonNameNormalizer`, `lib/validators/person-name.ts`) alih-alih copy-paste regex di tiap form.
   * **Scope Guard Wajib (*Opt-In*)**: Terapkan hanya pada field yang relevan (misal Nama Pemesan/Penumpang/Pengirim/Pelanggan); **dilarang** menerapkan filter huruf-only pada field bisnis yang sah mengandung angka atau simbol (seperti `username`, kode voucher/promo, nomor plat, atau alamat).
