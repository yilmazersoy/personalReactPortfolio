# Blender hattı

Sahne, karakter ve animasyon bu scriptlerle üretilir. Blender 5.3 ile, arayüz açmadan (`-b`) çalışır.
Aşağıdaki komutlarda `BLENDER` Blender'ın tam yoludur, örneğin
`"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"`.

| Script | Ne yapar | Çıktı |
|---|---|---|
| `setup_scene.py` | Oda, masa, cihazlar, ışıklar; isteğe bağlı karakter ve animasyonla render | `setup.blend`, render'lar |
| `character.py` | MPFB2 ile karakter (oturma pozu veya iskeletli) | `char.blend`, `sit_pose.json` |
| `animate.py` | CMU mocap kliplerini karaktere uyarlar (yürü → otur → yaz) | `char.blend` (animasyonlu), `anim_meta.json` |
| `encode_video.py` | Render karelerinden MP4 | `.mp4` |
| `export_glb.py` | Web için sahne: karakter hariç, Draco, WebP | `public/models/desk-scene.glb`, `public/screens/*.webp`, `src/three/sceneAnchors.ts` |

## Hazırlık

- **Dokular:** Poly Haven'dan 2k JPG setleri (`diff`, `rough`, `nor_gl`, `disp`): `wood_table_001` ve `herringbone_parquet`.
  Dosyaları `<önek>_<tür>.jpg` adıyla (`wood_table_001_diff.jpg`, `wood_table_001_nor.jpg` ...) `art/blender/textures/`
  klasörüne koyun ya da yolu `PORTFOLIO_TEX` ortam değişkeniyle verin. Dokular commit edilmez.
- **Karakter:** Blender'a MPFB2 eklentisi kurulu olmalı.
- **Mocap:** CMU BVH dosyaları (`13_01.bvh` oturma, `07_04.bvh` yürüme), kaynak: `github.com/sfd158/cmu-mocap`.

## Sıra

```sh
# 1. Karakter: oturma pozu ve iskeletli sürüm
BLENDER -b --factory-startup -P art/blender/character.py -- <out>/sit --pose sit --twist 110
BLENDER -b --factory-startup -P art/blender/character.py -- <out>/rig --pose rig --twist 110

# 2. Animasyon
BLENDER -b <out>/rig/char.blend -P art/blender/animate.py -- <out>/anim 13_01.bvh --walk 07_04.bvh --walk-t 0.3,2.3

# 3. Sahne ve render (anim kareleri için --shots anim)
BLENDER -b --factory-startup -P art/blender/setup_scene.py -- <out>/scene --char <out>/anim/char.blend --samples 40 --res 1280 800 --shots anim

# 4. Web dışa aktarımı (setup_scene.py'nin kaydettiği setup.blend üzerinden)
BLENDER -b <out>/scene/setup.blend --factory-startup -P art/blender/export_glb.py -- <repo kökü> <out>/scene
```

`export_glb.py` sahneyi metreye ve Y-yukarı eksene çevirir, aynı gruptaki parçaları birleştirir (çizim çağrısı için),
LED parlaklığını web'e göre kısar ve ekran/ışık konumlarını `src/three/sceneAnchors.ts` dosyasına yazar.
Bu dosya elle düzenlenmez.

## Commit edilmeyenler

`.blend` dosyaları, render kareleri, dokular, mocap dosyaları ve kişisel fotoğraflar. Yalnızca `public/` altına giden
son dosyalar commit edilir.
