# Katalog Klaster 02: 3D WebGL, Three.js, Diorama & Game Studio (15 Skill)

Katalog lengkap seluruh 15 skill pemodelan 3D interaktif, simulator biomekanik/mekanikal, diorama miniatur Three.js, VFX pixel-art, dan studio game AI di Master Hub `agentic AI`.

---

## Matriks Keputusan Cepat (3D & Game Routing)

| Tujuan Proyek | Pilih Skill Ini |
| :--- | :--- |
| **Konfigurator produk/prostesis 3D + Draco GLB + kinematika + HUD HTML5** | `3d-configurator-simulator` + modul `threejs-*` relevan |
| **Simulator mesin/mekanikal interaktif + exploded view + cutaway + rekam 60fps** | `teardown` |
| **Diorama miniatur rotatable Three.js (`pixel`, `stroked-toon`, `pixel-stroke`)** | `diorama` |
| **Efek VFX & sprite sheet pixel-art prosedural (Phaser/Godot/Unity/Three.js)** | `pixelfx` |
| **Generasi aset game 2D/3D/rig/audio & playtest otomatis via OhMyGame MCP** | `ohmygame-studio` |
| **Rekayasa komponen WebGL Three.js terfokus (shader, lighting, PBR, post-FX)** | Pilih spesifik dari 10 modul `threejs-*` |

---

## Daftar Lengkap 15 Skill

- `3d-configurator-simulator`: WebGL 3D Configurator & Biomechanical Prosthesis Simulator (Three.js, `DRACOLoader` 85%-95% kompresi mesh, `GLTFLoader`, kinematika & ROM, material PBR carbon fiber/titanium/silicone, exploded view, raycasting, HTML5 HUD overlay, cap `devicePixelRatio <= 2.0`, & disiplin `.dispose()`).
- `diorama`: Playbook & code kit Three.js diorama miniatur interaktif (`@sloemo/diorama` v5.7.0, MIT): 3 preset visual (`pixel` 64-warna dither + ink contour, `stroked-toon`, `pixel-stroke`), 3 mode sourcing aset berlisensi komersial (`SOURCES.md` + `CREDITS.md`), mode narasi & edukasi dengan inspeksi part reversibel, animasi murni `f(t)`, serta 8 skrip QA Playwright (`shoot.mjs`, `audit.mjs`, `frames.mjs`, `strip.mjs`, `sweep.mjs`, `portrait.mjs`, `probe.py`, `tile.py`).
- `ohmygame-studio`: Integrasi AI Game Studio via MCP `ohmygame-studio` (generasi aset 2D/3D/rig/audio via provider pengguna, validasi Design & Asset Canvas `canvas_check`, web game Phaser/Three.js/R3F, multiplayer rooms/saves/leaderboards, playable interactive story nodes, plugin SDK Godot/Unity/Unreal/Blender/Aseprite/Tiled, dan playtest otomatis `game_use`).
- `pixelfx`: Pustaka 244 efek VFX & animasi pixel-art prosedural tanpa gambar (`patch-gg/pixelfx` v0.3.1, MIT, library zero-dependency di `~/pixelfx`): dual buffer `color` + `light` aditif, acting kerangka 3D 12fps dengan hitstop/shake/push (`createAct`), ekspor sprite sheet PNG + JSON format Aseprite (`tools/render.mjs --sheet`) untuk Phaser/PixiJS/Three.js/Godot/Unity, serta loop draft-render-look-refine (`tools/new.mjs`, `tools/check.mjs`).
- `teardown`: Simulator 3D mesin & mekanikal interaktif offline single-page HTML, exploded view / cutaways, kinematic linkages, live telemetry HUD panels, auto tour interaktif, dan 60fps video capture via Playwright & Three.js.
- `threejs-animation`: Keyframe animation, skeletal animation, morph targets, dan animation mixing pada Three.js.
- `threejs-fundamentals`: Setup scene, kamera, renderer, hierarki `Object3D`, dan sistem koordinat Three.js.
- `threejs-geometry`: Bentuk bawaan, `BufferGeometry`, geometri kustom, dan GPU instancing.
- `threejs-interaction`: Raycasting presisi, kontrol kamera (`OrbitControls`), input mouse/touch, dan seleksi objek 3D.
- `threejs-lighting`: Tipe pencahayaan, shadow mapping, environment lighting, dan light helpers.
- `threejs-loaders`: Pemuatan aset GLTF/GLB/Draco, texture loading, pola asinkron, dan resource caching.
- `threejs-materials`: Material PBR (`MeshStandardMaterial`/`MeshPhysicalMaterial`), basic/phong, dan `ShaderMaterial`.
- `threejs-postprocessing`: `EffectComposer`, bloom, depth-of-field (DOF), screen effects, dan custom post-processing passes.
- `threejs-shaders`: Dasar GLSL, `ShaderMaterial`, uniforms/varyings, dan efek shader kustom.
- `threejs-textures`: Tipe tekstur PBR, UV mapping, environment maps, dan `WebGLRenderTarget`.
