# Supabase Storage Buckets & Media Engineering Guide (Documents, Images & Large Files)

This reference covers production-ready design, security, upload/download protocols, image transformations, and database synchronization for **Supabase Storage**.

---

## 1. Bucket Architecture: Private vs Public

Never mix sensitive documents and public assets in the same bucket. Design explicit, purpose-bound buckets:

| Bucket ID Pattern | `public` Flag | Typical Content | Access Pattern |
| :--- | :---: | :--- | :--- |
| `private-documents` | `false` | KTP/ID cards, PDFs, invoices, signed contracts, medical/HR attachments, tax receipts | Authenticated + `storage.objects` RLS + short-lived `createSignedUrl(path, 60..300)` |
| `org-attachments` | `false` | Team/tenant files shared across organization members | `storage.objects` RLS checking org membership table + short-lived Signed URLs |
| `public-assets` | `true` | User avatars, product catalog images, public thumbnails, marketing banners | Public CDN URL + Image Transformations; writes still locked down by `storage.objects` RLS |
| `media-uploads` | `false` or `true` | Videos, audio recordings, large ZIPs/PDFs (>6 MB) | TUS Resumable Upload to direct storage hostname + controlled delivery |

### Non-Negotiable Security Rules for Buckets
1. **Never rely on random UUID filenames inside a Public bucket for privacy**: Public bucket URLs bypass `SELECT` RLS on download and can leak via browser history, referrer headers, proxies, or logs. Sensitive documents MUST live in a **Private** bucket.
2. **Always configure `file_size_limit` and `allowed_mime_types`** at the bucket level (in addition to app-level validation).
3. **Block untrusted `image/svg+xml` and `text/html` in Public buckets**: SVG files can embed JavaScript (stored XSS if served inline on the same origin or opened directly). Restrict user image buckets to raster formats (`image/jpeg`, `image/png`, `image/webp`, `image/avif`) or force download (`Content-Disposition: attachment`).
4. **Always pass explicit `contentType` when uploading** from server/Buffer/ArrayBuffer/React Native so Storage does not default to `text/plain` or `application/octet-stream`.

### Declarative / SQL Bucket Provisioning Example
```sql
-- 1) Private bucket for user/org documents (max 10 MB, PDF & raster images only)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'private-documents',
  'private-documents',
  false,
  10485760, -- 10 MiB
  array['application/pdf', 'image/jpeg', 'image/png', 'image/webp']
)
on conflict (id) do update set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;

-- 2) Public bucket for avatars / product images (max 5 MB, no raw SVG)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'public-assets',
  'public-assets',
  true,
  5242880, -- 5 MiB
  array['image/jpeg', 'image/png', 'image/webp', 'image/avif']
)
on conflict (id) do update set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;
```

---

## 2. `storage.objects` RLS Policies (Folder Isolation & Upsert Trap)

### Critical Supabase Storage RLS Mechanics
- **File operations evaluate RLS on `storage.objects`**, NOT `storage.buckets`.
- **The Upsert Trap**: Calling `.upload(path, file, { upsert: true })` requires **ALL THREE** policies on `storage.objects`: **`INSERT` + `SELECT` + `UPDATE`**. If you only create an `INSERT` policy, new uploads succeed while file replacements fail silently or with 403/RLS errors.
- Always wrap `auth.uid()` in `(select auth.uid())` so Postgres evaluates it once per statement (initPlan) instead of per row.
- Use `storage.foldername(name)` (returns 1-indexed `text[]` of path segments) to enforce strict folder prefixes like `<user_id>/<category>/<file>`.

### Pattern A: Per-User Private Document Folder (`<user_id>/<doc_type>/<uuid>.pdf`)
```sql
-- SELECT: User can read/list only files inside their own top-level folder
create policy "private_docs_select_own"
on storage.objects for select
to authenticated
using (
  bucket_id = 'private-documents'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

-- INSERT: User can upload only inside their own top-level folder
create policy "private_docs_insert_own"
on storage.objects for insert
to authenticated
with check (
  bucket_id = 'private-documents'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

-- UPDATE: Required for upsert: true / move; MUST include BOTH USING and WITH CHECK
create policy "private_docs_update_own"
on storage.objects for update
to authenticated
using (
  bucket_id = 'private-documents'
  and (storage.foldername(name))[1] = (select auth.uid())::text
)
with check (
  bucket_id = 'private-documents'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

-- DELETE: User can remove only their own documents
create policy "private_docs_delete_own"
on storage.objects for delete
to authenticated
using (
  bucket_id = 'private-documents'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);
```

### Pattern B: Multi-Tenant / Organization Bucket (`<org_id>/<entity>/<uuid>.pdf`)
Ensure you have a composite index on `public.organization_members (organization_id, user_id)` so RLS checks stay fast:
```sql
create policy "org_attachments_select_member"
on storage.objects for select
to authenticated
using (
  bucket_id = 'org-attachments'
  and exists (
    select 1
    from public.organization_members m
    where m.organization_id::text = (storage.foldername(name))[1]
      and m.user_id = (select auth.uid())
  )
);
```
Mirror the same membership check on `INSERT` (`with check`), `UPDATE` (`using` + `with check`, optionally restricted to `m.role in ('owner', 'admin', 'editor')`), and `DELETE`.

### Pattern C: Public Assets Bucket (Public Read, Authenticated/Admin Write)
For a `public = true` bucket, public CDN reads work automatically via `getPublicUrl()`, while **writes (`INSERT`/`UPDATE`/`DELETE`) MUST still be locked down via `storage.objects` RLS** (e.g., own avatar folder or admin `app_metadata` role check). Do not leave open `INSERT` policies on public buckets.

---

## 3. Upload Strategies (Standard, Signed Upload URL, TUS Resumable, S3)

### Rule: Do Not Proxy Large File Uploads Through Serverless RAM
Routing 10-500 MB uploads through Next.js API Routes, Vercel Functions, or Express buffers hits payload limits (often 4.5 MB on Vercel) and causes OOM crashes. Upload **directly from the browser/mobile client to Supabase Storage**.

### Strategy 1: Standard Direct Upload (<= 6 MB, Authenticated Supabase Client)
```ts
const ext = file.name.split('.').pop()?.toLowerCase() ?? 'bin';
const safeKey = `${userId}/invoices/${crypto.randomUUID()}.${ext}`;

const { data, error } = await supabase.storage
  .from('private-documents')
  .upload(safeKey, file, {
    contentType: file.type,
    cacheControl: '3600',
    upsert: false, // prefer immutable versioned keys; set true only if INSERT+SELECT+UPDATE RLS exist
  });
```

### Strategy 2: Backend-Authorized Signed Upload URL (Custom Auth / Quotas / Server Checks)
When your backend (Next.js Server Action, Express API, Better Auth) must check subscription quota, file type, or business rules before granting a single-use upload slot:
```ts
// 1) Server side (authenticated & quota-checked; uses server client / secret key carefully)
const storagePath = `${orgId}/docs/${crypto.randomUUID()}.pdf`;
const { data, error } = await supabaseAdmin.storage
  .from('private-documents')
  .createSignedUploadUrl(storagePath);
// Return { path: data.path, token: data.token } to the browser

// 2) Client side (direct upload to Supabase Storage, zero server RAM used)
const { error: uploadErr } = await supabase.storage
  .from('private-documents')
  .uploadToSignedUrl(path, token, file, { contentType: file.type });
```

### Strategy 3: TUS Resumable Upload (> 6 MB up to 50 GB)
Use `@tus/tus-js-client` or Uppy for videos, large PDFs, archives, or unstable mobile connections.
- **Direct Storage Hostname Optimization**: Point TUS to `https://<project-ref>.storage.supabase.co/storage/v1/upload/resumable` instead of `https://<project-ref>.supabase.co/...` for optimal routing on large files.
- **Required Headers & Metadata**:
  - `authorization: Bearer <user_jwt>`
  - `x-upsert: 'true'` (optional, requires `INSERT+SELECT+UPDATE` RLS)
  - `chunkSize: 6 * 1024 * 1024` (Supabase recommends 6 MB chunks; check current docs via `.md` if tuning)
  - `metadata: { bucketName, objectName, contentType, cacheControl: '3600' }`

### Strategy 4: S3 Protocol Compatibility
Use Supabase Storage's native S3-compatible endpoint when integrating ETL tools, video transcoders, backup tools (`rclone`, AWS SDK v3), or legacy libraries:
- **Server-side S3 access keys**: Generated in Storage Settings (bypass RLS, server-only, NEVER ship to browsers).
- **User-scoped S3 credentials**: Respects PostgreSQL RLS on `storage.objects` when using session-scoped auth.

---

## 4. Downloads, Signed URLs & On-the-Fly Image Transformations

### Private Document Downloads (Short-Lived Signed URLs)
```ts
// Single private document (expires in 120 seconds; forces safe download filename)
const { data, error } = await supabase.storage
  .from('private-documents')
  .createSignedUrl(doc.storage_path, 120, {
    download: doc.original_filename,
  });

// Batch signed URLs for a list/gallery (prevents N sequential network calls!)
const { data: signedList } = await supabase.storage
  .from('private-documents')
  .createSignedUrls(paths, 120);
```
- Keep Signed URL TTL short (60-300 seconds for sensitive docs; never generate multi-year signed URLs as a substitute for authorization).
- Never persist temporary signed URLs in Postgres columns; generate them on demand when rendering or opening the file.

### On-the-Fly Image Transformations (Pro+ / Check Current Plan Support)
Instead of pre-generating multiple thumbnail sizes on upload, request resized variants dynamically (automatically cached by Smart CDN and negotiated to WebP/AVIF when supported by the browser):
```ts
// Public bucket thumbnail
const { data } = supabase.storage
  .from('public-assets')
  .getPublicUrl(product.image_path, {
    transform: {
      width: 600,
      height: 600,
      resize: 'cover', // 'cover' | 'contain' | 'fill'
      quality: 80,
    },
  });

// Private bucket transformed preview
const { data: signedThumb } = await supabase.storage
  .from('private-documents')
  .createSignedUrl(doc.storage_path, 120, {
    transform: { width: 400, resize: 'contain', quality: 75 },
  });
```
> **Cache-Busting & Versioning Tip**: When a user updates their avatar or product photo in a public bucket, prefer saving to a **new unique filename** (`<user_id>/avatar-<uuid>.webp`) and deleting the old object rather than overwriting the same path with `upsert: true`, because CDN caches may serve the stale file until `cacheControl` expires. For audit trails or automatic retention cleanup, also check **Supabase Storage Object Versioning & Lifecycle Policies** (`https://supabase.com/changelog/object-versioning-lifecycle-policies`, Public Alpha as of Dec 2026) via `.md` docs before building custom version tables.

---

## 5. Database <-> Storage Synchronization & Orphan Cleanup

### Canonical Document Metadata Table Pattern
Always store canonical file metadata in Postgres alongside your domain record:
```sql
create table public.documents (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  bucket_id text not null check (bucket_id in ('private-documents', 'public-assets')),
  storage_path text not null unique,
  original_filename text not null,
  mime_type text not null,
  size_bytes bigint not null check (size_bytes > 0),
  sha256 text,
  deleted_at timestamptz,
  created_at timestamptz not null default now()
);

create index idx_documents_owner_active
  on public.documents (owner_id, created_at desc)
  where deleted_at is null;

alter table public.documents enable row level security;
```

### Critical Rule: NEVER Delete Storage Objects via Raw SQL
- **NEVER run `DELETE FROM storage.objects ...` in SQL or Postgres Triggers.** Direct SQL deletes remove only the Postgres metadata row while leaving orphaned binary blobs in the backing S3 storage (which still incur storage costs and can break path reuse).
- **Correct Cleanup Pattern**:
  1. **Synchronous small delete**: Call `supabase.storage.from(bucket).remove([storagePath])` via the Storage API, then delete or soft-delete the DB row (or vice versa with retry logging).
  2. **Reliable async cleanup (Recommended for Production)**: Mark `deleted_at = now()` in Postgres inside your transaction and enqueue a deletion message in **`pgmq` (Supabase Queues)** (or record in a `storage_delete_queue` table processed by a scheduled Edge Function via `pg_cron`) that calls the Storage API `remove()` in batches and marks the cleanup completed.
  3. **Upload-before-DB-commit rollback**: If client uploads a file and the subsequent DB `INSERT` fails, either immediately call `.remove([path])` in the error handler or run a periodic reconciliation job comparing `storage.objects` against `public.documents.storage_path` for objects older than 24 hours.
