---
name: portfolio-standards
description: Yılmaz Ersoy portfolyosunun (Vite + React 19 + TypeScript + Tailwind 4 + React Three Fiber + GSAP ScrollTrigger + Lenis, Blender ile üretilen 3D sahne) kod kuralları ve yazım standardı. src/ altında bileşen, bölüm, hook, içerik metni, stil, scroll animasyonu veya 3D/R3F kodu yazarken, değiştirirken ya da gözden geçirirken; public/ altına model, doku veya görsel eklerken; art/blender/ altındaki Blender scriptlerine dokunurken MUTLAKA kullan.
---

# Portfolyo Standartları (portfolio-standards)

Bu kurallar `src/`, `public/` ve `art/` için bağlayıcıdır. Kural dışına çıkmak gerekiyorsa nedenini kodun yanına kısa bir yorumla yazın.

Site, tek gecelik bir hikâye anlatır (21:37 → 03:00): kamera masadaki cihazların ekranına dalar, her ekran bir bölüm olur (telefon = Hakkımda, tablet = Hizmetler, monitör = Süreç, laptop = Projeler, 03:00 bildirimi = İletişim). Yeni kod bu kurguya hizmet etmelidir.

## 1. Klasör yapısı: her şeyin tek bir yeri var

```
src/
  App.tsx                 Yalnızca birleştirir: ScrollProvider + Experience (3D) + Story (HTML bölümler)
  main.tsx                Giriş noktası; başka mantık yok
  components/common/      Genel arayüz parçaları: Button, Tag, SectionHeading, ExternalLink, VisuallyHidden ...
  components/layout/      Sayfa iskeleti: Nav, Loader, NoWebGLFallback, ScrollHint
  components/sections/    Hikâye bölümleri, bölüm başına klasör: intro/, about/, services/, process/, projects/, contact/
                          Ana dosya bölüm adıyla aynı (About.tsx); alt parçalar aynı klasörde (AboutExperience.tsx)
  three/                  Tüm 3D: Experience.tsx (Canvas), scene/ (Room, Desk, Devices, Screens, Lights),
                          camera/ (CameraRig), effects/ (PostFx), palette.ts, quality.ts
  story/chapters.ts       Hikâyenin TEK kaynağı: bölüm kimliği, scroll aralığı, kamera durağı, saat etiketi
  hooks/                  useXxx: useLenis, useStoryProgress, useReducedMotion, useQualityTier, useInView
  content/tr.ts           Ekranda görünen TÜM arayüz metinleri (`T.xxx`)
  content/<area>.ts       Tipli içerik verisi: about.ts, services.ts, process.ts, projects.ts, contact.ts
  lib/constants.ts        Sayılar, süreler, kırılma noktaları, scroll ve kamera ayarları
  lib/assets.ts           public/ altındaki TÜM dosya yolları (model, doku, ekran görüntüsü, poster)
  lib/gsap.ts             GSAP ve eklentilerin tek kayıt yeri (registerPlugin burada, bir kez)
  types/                  Paylaşılan tipler (Chapter, Project, Service ...)
  styles/index.css        Tailwind `@theme` tasarım değişkenleri (renk, font, boşluk, gölge) ve global stil
public/
  models/                 Optimize edilmiş .glb (Draco/Meshopt sıkıştırmalı)
  textures/               .ktx2 / .webp dokular, lightmap'ler
  screens/                Cihaz ekranlarına giden proje görüntüleri (.webp)
  fonts/                  Kendi barındırdığımız fontlar (woff2)
art/
  blender/                Blender scriptleri (setup.py, char.py, anim.py, export_glb.py) ve README.md
  CREDITS.md              Dış kaynaklı her varlığın kaynağı ve lisansı
scripts/line-limits.mjs   Satır sınırı denetimi
```

Mevcut eski yapı (`components/<area>/_partials/*Data.ts`, varsayılan dışa aktarmalar) bu düzene taşınır. Dokunduğunuz dosya iş kapsamınızdaysa taşıyın, yoksa olduğu gibi bırakın.

## 1a. İsimlendirme: kod İngilizce, ekran Türkçe

- Dosya, klasör, değişken, fonksiyon, tip, prop, CSS sınıfı ve değişkeni, `public/` dosya adları **İngilizce** yazılır.
- Değişken, fonksiyon ve prop'lar `camelCase`; bileşen ve tipler `PascalCase`; modül düzeyi sabitler `UPPER_SNAKE_CASE`; CSS sınıfları ve `public/` dosya adları `kebab-case` (`desk-scene.glb`).
- Bileşen dosya adı bileşen adıyla aynıdır (`CameraRig.tsx`), diğer `.ts` dosyaları `camelCase` (`chapters.ts`).
- Kod yorumları İngilizce. Ekranda görünen metinler Türkçe kalır ve yalnızca `content/` altında durur.
- Blender'daki obje ve malzeme adları da İngilizce ve `snake_case` (`screen_laptop`, `led_strip`). Kod bu adlarla obje bulduğu için ad değişikliği iki tarafta birden yapılır.

## 2. Tekrar etme: bileşen ve hook çıkar

- Aynı JSX parçası veya mantık **ikinci kez** yazılacaksa önce `components/common/` veya `hooks/` altına çıkarın, sonra iki yerde de onu kullanın.
- Düğme, etiket (tag), bölüm başlığı, dış bağlantı gibi parçalar **yalnızca** `components/common/` üzerinden kullanılır; bölümde çıplak `<a className="...">` desenleri çoğaltılmaz.
- Bir bileşende 15 satırı geçen `useState`/`useEffect` mantığı varsa bir `useXxx` hook'una taşınır. Bileşen görüntüden, hook davranıştan sorumludur.
- Scroll ilerlemesi yalnızca `useStoryProgress` üzerinden okunur; kamera ve HTML bölümleri aynı değeri kullanır, ikisi ayrı ayrı hesaplamaz.

## 3. Tanım tek yerde yapılır, her yerde oradan kullanılır

| Ne | Tek kaynağı | Yasak |
|---|---|---|
| Hikâye bölümleri, kamera durakları, saat etiketleri | `story/chapters.ts` | Bileşende scroll yüzdesi veya kamera konumu yazmak |
| Görünen metin | `content/tr.ts` (`T.xxx`) | JSX içinde Türkçe metin yazmak (`aria-label` ve `alt` dahil) |
| İçerik verisi (deneyim, hizmet, proje) | `content/<area>.ts` | Bileşen içinde dizi tanımlamak |
| Dosya yolları | `lib/assets.ts` | Kodda `'/models/...'` gibi yazı |
| Sabit sayı | `lib/constants.ts` | Kod içinde sihirli sayı (`0.92`, `1200`) |
| Arayüz rengi, font, gölge | `styles/index.css` `@theme` | Bileşende `#hex` veya `bg-[#...]` |
| 3D renkleri (LED, ekran, malzeme) | `three/palette.ts` | Bileşende `new Color('#...')` |
| GSAP eklenti kaydı | `lib/gsap.ts` | Bileşende `gsap.registerPlugin` |
| Paylaşılan tipler | `types/` | Aynı tipi ikinci kez tanımlamak |

İngilizce sürüm gerekirse yalnızca `content/en.ts` eklenmelidir; bileşenlere dokunulmaz.

## 4. Satır ve boyut sınırları

| Öğe | Sınır |
|---|---|
| Bileşen dosyası (`.tsx`) | **en fazla 150 satır** (içe aktarmalar dahil). Geçiyorsa parçalara bölün |
| Hook veya yardımcı dosya (`.ts`) | en fazla 200 satır |
| `content/` altındaki veri dosyaları | sınır yok (yalnızca veri, mantık yok) |
| Tek fonksiyon / bileşen gövdesi | en fazla 60 satır |
| Dosya başına dışa aktarılan bileşen | 1 ana bileşen (küçük özel yardımcılar sınır içinde kalabilir) |
| Prop sayısı | en fazla 7; fazlası tek bir nesne propunda toplanır |
| JSX iç içe derinliği | en fazla 5 seviye; derinleşiyorsa alt bileşen |
| Blender scripti (`art/blender/*.py`) | sınır yok, ama her aşama ayrı fonksiyonda |

Kontrol: `npm run check:lines`. Dosya sınırlarını script denetler; fonksiyon uzunluğu, prop sayısı ve JSX derinliği gözden geçirmede kontrol edilir.

## 5. Bileşen yazım kuralları

- Dosya adı = bileşen adı, adlandırılmış dışa aktarma (`export function About`). Varsayılan dışa aktarma yalnızca `App.tsx` için.
- Props tipi bileşenin hemen üstünde `type XxxProps = {...}` olarak yazılır. `any` yasak; dış veri `unknown` ile alınıp doğrulanır.
- Olay işleyici adları `onXxx` (prop) ve `handleXxx` (iç fonksiyon). Boolean adları durum bildirir: `open`, `loading`, `active`.
- Yan etkiler `useEffect` içinde, temizliği (`return () => ...`) yazılarak. Zamanlayıcı, dinleyici, ScrollTrigger, Lenis örneği ve 3D kaynak mutlaka temizlenir.
- Tailwind sınıfları yalnızca `@theme` değişkenlerinden türeyen değerleri kullanır (`text-ink`, `bg-surface`). Rastgele değer (`w-[437px]`) yalnızca gerekçesi yorumda yazılıysa.

## 6. Scroll hikâyesi ve animasyon

- Lenis tek örnektir ve `useLenis` ile `App` seviyesinde kurulur; GSAP `ticker` ile senkronlanır. Başka bileşen kendi smooth scroll'unu kurmaz.
- GSAP animasyonları `@gsap/react` içindeki `useGSAP` ile yazılır (otomatik temizlik). Bileşen dışında global `ScrollTrigger.create` yok.
- Bölüm zamanlaması piksel ile değil, `story/chapters.ts` içindeki 0–1 aralığı ile tanımlanır. Yeni bölüm eklemek yalnızca bu dosyaya bir kayıt eklemek demektir.
- Kamera hareketi `CameraRig` içinde, `useStoryProgress` değerinden türetilir; kamera konumu başka yerde değiştirilmez.
- `prefers-reduced-motion` açıksa: Lenis kapalı, kamera geçişleri yumuşak kaymak yerine kesme/solma ile yapılır, otomatik dönen animasyon yok.
- Animasyonlar yalnızca `transform` ve `opacity` üzerinden yapılır; `top/left/width/height` animasyonu yasak.

## 7. 3D (React Three Fiber) kuralları

- `useFrame` içinde nesne oluşturulmaz (`new Vector3` vb. döngü dışında `useRef`/`useMemo` ile).
- Geometri, malzeme ve dokular `useMemo` ile önbelleğe alınır, `useEffect` temizliğinde `dispose` edilir. `useGLTF` ile yüklenen modeller `useGLTF.preload` ile önceden yüklenir.
- Modeller yalnızca `art/blender/export_glb.py` çıktısından gelir; `.glb` dosyası elle düzenlenmez. Objelere kodda Blender adıyla erişilir (`nodes.screen_laptop`).
- Işık: sabit sahne (duvar, zemin, masa) gölgeleri ve ışığı Blender'da **lightmap olarak bake edilir**; gerçek zamanlı ışık sayısı en fazla 4, gerçek zamanlı gölge yalnızca hareketli objelerde.
- Bloom yalnızca parlayan yüzeylere (LED, ekran) uygulanır: `luminanceThreshold` ile, tüm sahneye değil.
- Performans bütçesi (masaüstü / mobil):

| Ölçüt | Masaüstü | Mobil |
|---|---|---|
| Üçgen | ≤ 300 bin | ≤ 120 bin |
| Çizim çağrısı | ≤ 150 | ≤ 80 |
| Toplam 3D indirme (model + doku) | ≤ 5 MB | ≤ 3 MB |
| En büyük doku | 2048 px | 1024 px |
| Piksel oranı (`dpr`) | [1, 2] | [1, 1.5] |
| Hedef kare hızı | 60 fps | 30+ fps |

- Kalite kademesi `useQualityTier` ile seçilir (drei `PerformanceMonitor`); düşük kademede bloom ve gölgeler kapanır, doku çözünürlüğü düşer.
- WebGL yoksa veya hata verirse `NoWebGLFallback` Blender'dan alınmış statik poster görselini gösterir; içerik yine okunabilir kalır.
- Sekme görünmezken veya canvas ekran dışındayken render durur (`frameloop` kontrolü).

## 8. Görsel dil ve özgünlük

- Tasarım hiçbir sitenin kopyası olamaz; başka bir sitenin düzeni, modeli, animasyonu veya görseli birebir alınmaz.
- LED ve ekran ışıkları **beyaz** tonlardadır; **mor ve turuncu** ışık/ekran rengi kullanılmaz. Değerler `three/palette.ts`'te durur.
- Modellerde ve ekran görüntülerinde hiçbir marka logosu yok (Apple, Logitech vb. dahil).
- Dış kaynaklı her varlık (doku, HDRI, mocap) yalnızca kullanımı serbest lisanslıysa (CC0 veya eşdeğeri) kullanılır ve `art/CREDITS.md`'ye kaynak + lisans olarak yazılır.

## 9. Erişilebilirlik ve SEO

- Tüm metin içerik DOM'da HTML olarak bulunur; yalnızca 3D dokunun içinde duran metin olamaz. Canvas `aria-hidden="true"`.
- Sayfada tek `<h1>`; bölümler `<section>` + `<h2>` ile sıralı. `index.html` içinde `lang="tr"`.
- Bilgi yalnızca renkle verilmez; odak halkası (`:focus-visible`) kaldırılmaz; dokunma hedefi en az 44 px.
- Dış bağlantılar `ExternalLink` bileşeni ile (`rel="noopener noreferrer"`).
- Görsellerde `alt` metni `content/tr.ts`'ten gelir; süs amaçlı görsellerde `alt=""`.

## 10. Gizlilik ve güvenlik

- Kişisel fotoğraflar (`images/`), yüz taramaları ve karakterin kaynak `.blend` dosyaları **asla commit edilmez** ve kullanıcının açık onayı olmadan hiçbir üçüncü taraf servise yüklenmez. Bu klasörler `.gitignore`'da durur.
- Üçüncü taraf analiz, reklam veya izleme betiği eklenmez. Fontlar `public/fonts/` altından kendimiz sunarız; yeni harici font veya CDN bağlantısı eklenmez.
- E-posta adresi ve telefon gibi iletişim bilgileri yalnızca `content/contact.ts`'te durur.
- `dangerouslySetInnerHTML`, `eval`, `new Function` yasak.

## 11. Blender hattı (art/blender)

- Sahne, karakter ve animasyon scriptle üretilir; elle yapılan değişiklik scripte geri işlenmeden kalıcı sayılmaz.
- Her script komut satırı parametresiyle çalışır ve çalıştırma komutu `art/blender/README.md`'de yazılıdır.
- Ara çıktılar (render kareleri, `.blend` dosyaları, bake önbellekleri) commit edilmez; yalnızca `public/` altına giden optimize edilmiş son dosyalar commit edilir.

## 12. Bitirmeden önce

1. `npm run lint`
2. `npm run typecheck`
3. `npm run check:lines`
4. `npm run build`
5. Değişiklik görselse tarayıcıda masaüstü (1440 px) ve mobil (390 px) genişlikte bakın; 3D değiştiyse kare hızını kontrol edin.
6. Yeni metin `content/` altında, yeni yol `lib/assets.ts`'te, yeni sayı `lib/constants.ts`'te mi? Adlar İngilizce mi? Kontrol edin.
