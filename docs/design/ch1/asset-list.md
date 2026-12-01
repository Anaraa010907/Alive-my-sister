# 1-р бүлэг «Хил» — зургийн жагсаалт (asset list)

> **Эх баримт:** байршил, эд зүйл, тоо → `sections.md` (canonical). Энэ файл зөрвөл `sections.md`-г дагана.
> Art director · v2: critic-review, sections v2, story-bible, puzzles v2-ийн дагуу шинэчлэв.

## 1. Товч ба нийт тоо

- 1-р бүлэгт нийт **387 зураг/кадр**, үүсгэх удаа ≈**174** (дүрийн кадрыг мөрөөр, prop-ыг хуудсаар нь).
- **P1 = 239** (≈104 удаа): бүх дүрийн гол хөдөлгөөн, тэнгэр ба газар, дурсамжийн дэвсгэр, түүхийн гол эд зүйл, prop. P2 = 133, P3 = 15.
- P1 = будсан зураггүй бол хэсэг гарахгүй. P2 = эхлээд вектор/кодын орлуулгаар явж болно (оньсогоны хэрэгсэл, тэмдэг, жижиг эд). P3 = гоёл.
- Prompt бүр англиар, хуулахад бэлэн. Дээр нь бичсэн «Хавсаргах» зургийг заавал хавсаргана. Хэв маяг, өнгө: `style-guide.md`.

| Багц | Юу | Зураг | Үүсгэх удаа | P1 | P2 | P3 |
|---|---|---|---|---|---|---|
| A · Phase 2 | дүрийн шинэ хөдөлгөөн | 167 кадр | 41 мөр + 11 засвар | 158 | 9 | 0 |
| B · Phase 3 | орчны давхарга, дурсамжийн дэвсгэр, tile | 73 | 73 | 37 | 22 | 14 |
| C · Phase 3 | эд зүйл, prop, FX, UI | 141 | 43 хуудас | 43 | 97 | 1 |
| D · Phase 9 | бүлгийн карт + нууц дурсамжийн 5 зураг | 6 | 6 | 1 | 5 | 0 |
| **Нийт** | | **387** | **174** | **239** | **133** | **15** |

**v2-д юу өөрчлөгдсөн бэ**
- Хасав: `pr-log` (3A-ийн хөвөх мод), `pr-fence` (→ `pr-pen`), `it-hook` (→ `it-anchors`), `s-ledge`, `s-rope`, `bs-hug` (нүүр нүүрээрээ тэврэлт 1-р бүлэгт байхгүй; тоглоомын төгсгөлд хэрэгтэй болно), `b-mem` (→ `b-write`, `b-carve`). 6B, s1-ийн 2-р талбай, 2B-ийн 2-р ангалд тусгай зураг байгаагүй.
- Засав: E2 зөвхөн §2; E5 = §5 §6; Д2 = өвлийн эхэн (`e8`); `e7`, `e8` → P1; `e7b` (тэр шөнө) нэмэв; нууц 5 зургийг story-bible-ийн сэдвээр (`mem1`–`mem5` = Н1–Н5); хонх = зэс; морины хэсэг = толгой, бие, савлуур.
- Нэмэв: Д3-ын ханцуй татах (`bs-tug`, `b-carve`, `sa-window`), шүүмжлэгчийн бүх дүр/prop-ын цоорхой, sections-ийн бүх prop (нурсан хашаа, мөсөн хүрхрээ, мөсөн хөшиг/хаалга, цасан хана, суудлын чулуу, эмээл, хүрдэн чулуу, салхин хүрд, 5 тавиур, бараан хадны уруул, хавтгай чулуу B, хар хана, цог, сэмэрсэн олс г.м.), бүлгийн карт.

**Ашиглах заавар**
1. Дараалал: `it-lantern`, `it-sled`, `it-bell`, `it-horse` (A-д лавлагаа) → Багц A → B (хэсгийн дарааллаар) → C → D.
2. Хавсаргах файлууд: sheet ба киноны кадр `/home/claude/intro/src/` (00…12), одоогийн давхарга `assets/bg0-*.jpg`, тоглоомын зураг `/home/claude/shots/hoyor-yertonts-v03.jpg`. Өмнө үүсгэсэн зургийг id-аар нь.
3. Баг урьдчилан бэлдэх лавлагаа: `ref-walk-b.png`, `ref-walk-s.png` (chars.png-ийн алхааны мөр), `sa-src-01…11.png` (дүүгийн одоогийн 11 кадр, тус тусдаа).
4. «Avoid:» мөрийг negative талбартай бол тэнд, байхгүй бол prompt-ийн төгсгөлд хамт хуулна.
5. Хэмжээ: 1536×1024 (3:2) эсвэл илүү том. Тэнгэр, дэвсгэр, зураг 16:9. Эцсийн хэмжээ рүү баг хувиргана.
6. Нэгээс олон хувилбар гарвал sheet-тэй хамгийн ойрыг сонгоно.

## 2. Зургийн хүснэгт

### A. Phase 2 — дүрийн шинэ хөдөлгөөн (167 кадр)

Ах = `b-`, дүү (сүнс) = `s-`, амьд дүү (дурсамж) = `sa-`, хоёулаа нэг зурагт = `bs-`. Онцгой үзэмж: `b-write`, `sa-write` ардаас; `bs-tug`-д дүү зүүн тийш.

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `b-crouch` | Ах: бөхийх 1 + мөлхөх 4 | 5 кадр · PNG · 168 px | 1 | §0 §2 §4 §6 |
| `b-ledge` | Ах: хадны уруулд унжих 1 + дээш гарах 3 | 4 кадр · PNG · 168 px | 1 | §2 §4 §6 |
| `b-rope` | Ах: олсонд унжих 1, авирах 2, савлах 2, нэг гараар хөшүүрэг барих 1 | 6 кадр · PNG · 168 px | 1 | §0 §2 §4 §6 |
| `b-traverse` | Ах: хэвтээ олсонд гараараа дамжих 4 | 4 кадр · PNG · 168 px | 1 | §2 §4 |
| `b-pick` | Ах: бөхийж авах/тавих, босох, барьж зогсох | 3 кадр · PNG · 168 px | 1 | §1 §3 §4 §6 |
| `b-carry` | Ах: барьж алхах 6 (морь, чулуу) | 6 кадр · PNG · 168 px | 1 | §0 §3 |
| `b-throw` | Ах: шидэх 3 (чулуу, олс) | 3 кадр · PNG · 168 px | 1 | §2 §3 |
| `b-pull` | Ах: олс татах 2 (чарга, дамар, хэлтэрхий) | 2 кадр · PNG · 168 px | 1 | §0 Д2 §3 §4 |
| `b-sled` | Ах: чулуун дээр суух 1, чарган дээр 3, чарган дээрээс гар сунгах 1 | 5 кадр · PNG · 168 px | 1 | §0 §2 §5 |
| `b-lamp` | Ах: дэнлүү барьж зогсох 1, дэгээнд өлгөх 1 | 2 кадр · PNG · 168 px | 1 | §4 Д2 |
| `b-lampwalk` | Ах: дэнлүүтэй алхах 6 | 6 кадр · PNG · 168 px | 1 | §4 Д2 |
| `b-tow` | Ах: чарга оосроор чирэх 6 | 6 кадр · PNG · 168 px | 1 | §0 §1 |
| `b-kneel` | Ах: алгаа цасанд 1, хоёр гараар дарах 1, ухах 2 | 4 кадр · PNG · 168 px | 1 | §0 §1 Д3 §7 |
| `b-tie` | Ах: гадсанд уях 1, хаалганд уях 1 | 2 кадр · PNG · 168 px | 1 | §2 §4 Д1 Д2 |
| `b-write` | Ах: цасан ханан дээр саваагаар бичих 2 (ардаас) | 2 кадр · PNG · 168 px | 1 | Д1 |
| `b-carve` | Ах: сандал дээр толгой доош сийлэх 3 (давталт) | 3 кадр · PNG · 168 px | 1 | Д3 |
| `b-misc` | Ах: хаалга барих 1, цасанд хэвтэх 1 | 2 кадр · PNG · 168 px | 1 | Д2 §0 §5 |
| `b-ritual` | Ах: овоонд чулуу нэмэх 1, хадаг уях 1, хоосон бүсээ тэмтрэх 1 | 3 кадр · PNG · 168 px | 1 | §7 §5 |
| `b-wind` | Ах: салхины эсрэг алхах 2 + салхинд түлхэгдэх 2 | 4 кадр · PNG · 168 px | 2 | §2 |
| `s-crouch` | Дүү: бөхийх 1 + мөлхөх 4 | 5 кадр · PNG · 132 px | 1 | §2 §4 §6 |
| `s-pick` | Дүү: жижиг юм авах, барьж зогсох | 2 кадр · PNG · 132 px | 1 | §4 |
| `s-carry` | Дүү: цог барьж алхах 6 | 6 кадр · PNG · 132 px | 1 | §4 |
| `s-bell` | Дүү: хонх өргөх 1, дуугаргах 2 (s4-өөс ◎) | 3 кадр · PNG · 132 px | 1 | §4 §7 |
| `s-float` | Дүү: салхинд хөвөх 3 (өргөх багана) | 3 кадр · PNG · 132 px | 1 | §2 |
| `s-sit` | Дүү: өвдгөө тэвэрч суух 1, хөлөө жийж суух 1 | 2 кадр · PNG · 132 px | 1 | §0 §6 §4 |
| `s-sled` | Дүү: сүүдэр чарган дээр 3 (суух, хойш, бөхийх) | 3 кадр · PNG · 132 px | 1 | §5 |
| `s-limp` | Дүү: ганц гуталтай чичрэх 1, доголох 4, баярлаж дэвхцэх 1 | 6 кадр · PNG · 132 px | 1 | §0 §1 |
| `s-cold` | Дүү: хүйтэнд өөрийгөө тэврэх 1, удаан алхах 2 | 3 кадр · PNG · 132 px | 1 | §4 |
| `s-gesture` | Дүү: сөхрөх 1, хөлийн үзүүр дээр алга өргөх 1, алга таших 1, цасанд хэвтэх 1 | 4 кадр · PNG · 132 px | 1 | §0 §3 §5 §7 |
| `s-lighthorse` | Дүү гэрэл моринд: морь ганцаараа 1, суух 1, давхих 4, үсрэх 1 | 7 кадр · PNG · 132 px | 1 | §7 |
| `sa-base` | Амьд дүү: одоогийн 11 кадрын өнгө засвар (idle, walk 1-6, jump, look, reach, call) | 11 засвар · PNG · 132 px | 1 | §0 Д1 Д2 Д3 |
| `sa-play` | Амьд дүү (§0): цасан бөмбөг 2, гүн цасанд шигдэх 1, өшиглөх 1, олс чирэх 1, чичрэх 1, хэвтэх 1, агаарт гар сунгах 1 | 8 кадр · PNG · 132 px | 1 | §0 |
| `sa-write` | Амьд дүү: цасан ханан дээр хуруугаар бичих 2 (ардаас) | 2 кадр · PNG · 132 px | 1 | Д1 |
| `sa-mem` | Амьд дүү: хонх уях 1, хэсэг нийлүүлэх 1, сандал дээр будах 1 | 3 кадр · PNG · 132 px | 1 | Д2 Д3 |
| `sa-kid` | Амьд дүү шинэ төрсөн ишиг тэвэрсэн: зогсох 1, алхах 4 | 5 кадр · PNG · 132 px | 1 | Д2 |
| `sa-window` | Амьд дүү: цонхонд хөлийн үзүүр дээр 1, шилэн дээр зурах 1, ах руу эргэж харах 1 | 3 кадр · PNG · 132 px | 1 | Д3 |
| `sa-ride` | Амьд дүү модон морин дээр найгах 2 | 2 кадр · PNG · 132 px | 2 | Д3 |
| `bs-shoulder` | Ах дүүгээ мөрөн дээрээ: зогсох 1, алхах 6, мөчир сэгсрэх 1 | 8 кадр · PNG · ахын масштаб | 1 | §0 |
| `bs-sled` | Хоёулаа нэг чарган дээр (ах урд, дүү ард): гулгах 1, дүү бөхийх 1, дүү ардаас тэврэх 1 | 3 кадр · PNG · ахын масштаб | 1 | §0 |
| `bs-tug` | ТЭР ШӨНӨ: дүү ахын ханцуй татах 3 (чимхэх, татах 1, хойш тонгойж татах 2) | 3 кадр · PNG · ахын масштаб | 1 | Д3 |
| `bs-play` | Дүү ахын нуруун дээр үсрэх 1 | 1 кадр · PNG · ахын масштаб | 2 | §0 |
| `bs-cap` | Ах малгайгаа дүүд өмсгөх 2 (Шийдэх: малгай уу, бээлий үү) | 2 кадр · PNG · ахын масштаб | 2 | §0 |

Бэлэн (хэрэглэнэ): зогсох, алхах, үсрэх, түлхэх, нуугдах, дуудах, гар сунгах, харах — хоёуланд. Нуруун дээрх морь, чарга, гарт барих юмыг код зурна (§4).

### B. Phase 3 — орчны давхарга (73)

Дүрэм: тэнгэр ба газар = P1, ойр ба алс = P2, урд тал = P3. E0-д алс, ойр ч P1. Хуваалцдаг давхарга (алс, урд тал) w-гүй.

**E0 · Дурсамж: гэрийн ард толгод (нарлаг өдөр → алтлаг → шуурга) · §0 Д1**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e0-sky` | Тэнгэр, нарлаг өдөр | 1536×864 JPG · өнгөт | 1 | §0 Д1 |
| `e0-sky-gold` | Тэнгэр, алтлаг үдээс хойш (З7) | 1536×864 JPG · өнгөт | 2 | §0 Д1 |
| `e0-sky-storm` | Тэнгэр, үдшийн шуурга (З8–З9) | 1536×864 JPG · өнгөт | 1 | §0 Д1 |
| `e0-far` | Алс | 1152×768 JPG · multiply · мөр 640 | 1 | §0 Д1 |
| `e0-near` | Ойр | 1152×768 JPG · multiply · мөр 598 | 1 | §0 Д1 |
| `e0-ground` | Газар (налуутай) | 1152×443 JPG · multiply · мөр 130 | 1 | §0 Д1 |
| `e0-fgL` | Урд тал, зүүн | 512×768 JPG · multiply | 3 | §0 Д1 |
| `e0-fgR` | Урд тал, баруун | 384×768 JPG · multiply | 3 | §0 Д1 |

**E1 · Шуурганы дараах тал (үүр) · §0 §1**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e1-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §0 §1 |
| `e1-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §0 §1 |
| `e1-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §0 §1 |
| `e1-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §0 §1 |
| `e1-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §0 §1 |
| `e1-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §0 §1 |
| `e1-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §0 §1 |
| `e1-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §0 §1 |
| `e1-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §0 §1 |

**E2 · Өгсүүр (бүрхэг өглөө, салхи) · §2**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e2-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §2 |
| `e2-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §2 |
| `e2-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §2 |
| `e2-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §2 |
| `e2-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §2 |
| `e2-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §2 |
| `e2-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §2 |
| `e2-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §2 |
| `e2-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §2 |

**E3 · Хөлдсөн гол (үд) · §3**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e3-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §3 |
| `e3-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §3 |
| `e3-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §3 |
| `e3-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §3 |
| `e3-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §3 |
| `e3-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §3 |
| `e3-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §3 |
| `e3-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §3 |
| `e3-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §3 |

**E4 · Харанхуй хавцал (бүрий) · §4**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e4-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §4 |
| `e4-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §4 |
| `e4-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §4 |
| `e4-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §4 |
| `e4-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §4 |
| `e4-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §4 |
| `e4-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §4 |
| `e4-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §4 |
| `e4-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §4 |

**E5 · Нуруу, чаргын зам, хуучин өвөлжөө (нар жаргах) · §5 §6**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e5-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §5 §6 |
| `e5-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §5 §6 |
| `e5-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §5 §6 |
| `e5-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §5 §6 |
| `e5-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §5 §6 |
| `e5-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §5 §6 |
| `e5-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §5 §6 |
| `e5-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §5 §6 |
| `e5-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §5 §6 |

**E5b · Хуучин өвөлжөө: бүрэнхий (E5-ийн давхаргатай) · §6**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e5b-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 2 | §6 |
| `e5b-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 2 | §6 |

**E6 · Даваа ба овоо (шөнө) · §7**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e6-sky-w0` | Тэнгэр, амьд | 1536×864 JPG · өнгөт | 1 | §7 |
| `e6-sky-w1` | Тэнгэр, үхэгсэд | 1536×864 JPG · өнгөт | 1 | §7 |
| `e6-far` | Алс (2 ертөнц) | 1152×768 JPG · multiply · мөр 640 | 2 | §7 |
| `e6-near-w0` | Ойр, амьд | 1152×768 JPG · multiply · мөр 598 | 2 | §7 |
| `e6-near-w1` | Ойр, үхэгсэд | 1152×768 JPG · multiply · мөр 598 | 2 | §7 |
| `e6-ground-w0` | Газар, амьд | 1152×443 JPG · multiply · мөр 130 | 1 | §7 |
| `e6-ground-w1` | Газар, үхэгсэд | 1152×443 JPG · multiply · мөр 130 | 1 | §7 |
| `e6-fgL` | Урд тал, зүүн (2 ертөнц) | 512×768 JPG · multiply | 3 | §7 |
| `e6-fgR` | Урд тал, баруун (2 ертөнц) | 384×768 JPG · multiply | 3 | §7 |

**Дурсамжийн дэвсгэр (нэг дэлгэц, гулсана)**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `e8-shelter` | Гэрийн гадна ба хот саравч, өвлийн эхний хүйтэн цастай шөнө | 1536×864 JPG · өнгөт · газар 87% | 1 | Д2 |
| `e7-room` | Гэрийн дотор, орой/шөнө: зуух, сандал, цантсан цонх | 1536×864 JPG · өнгөт · шал 87% | 1 | Д2 Д3 |
| `e7b-room` | Мөн өрөө ТЭР ШӨНӨ: цонхоор шуурга ба ишиг | 1536×864 JPG · өнгөт · шал 87% | 1 | Д3 сүүл |

**Хавтан (tile)**

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `t-rock-w0` | Хадны хана, амьд | 512×512 JPG · multiply · 4 тал залгаа | 1 | §2 §4 §6 |
| `t-rock-w1` | Хадны хана, үхэгсэд | 512×512 JPG · multiply · 4 тал залгаа | 2 | §2 §4 §6 |
| `t-lip-w0` | Бараан хадны уруул (барьж болно) | 512×64 PNG · өнгөт · хэвтээ залгаа | 1 | §2 §4 §6 |
| `t-snowcap-w0` | Цасан малгайтай ирмэг (барихгүй) | 512×64 PNG · өнгөт · хэвтээ залгаа | 1 | §0 §2 §6 |
| `t-ice-w0` | Голын мөс (хажуугаас) | 1024×128 JPG · multiply · хэвтээ залгаа | 1 | §3 |
| `t-water-w1` | Хар урсгал ус (хажуугаас) | 1024×128 JPG · өнгөт (multiply биш) · хэвтээ залгаа | 1 | §3 |

### C. Phase 3 — эд зүйл, prop, FX, UI (141)

Нэг хуудас = нэг удаа үүсгэх. `-w1` = үхэгсдийн ертөнцийнх. Хоёр ертөнцөд ижил x-тэй юм (тэмдэг, зэгс, хуурай мод, чулуу) нэг зураг, w1-ийг код хүйтэн өнгөөр будна.

**Эд зүйл**

| id | Юу | Тоо | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|---|
| `it-lantern` | Дэнлүү: унтраалттай, асаалттай | 2 | PNG · ≈11 u (44 px) | 1 | §4 Д2 (+A-д лавлагаа) |
| `it-sled` | Чарга (богино оосортой) | 1 | PNG · ≈34×9 u | 1 | §0 §1 §2 §5 (+A-д лавлагаа) |
| `it-bell` | Ишигний зэс хонх (туузан утастай) | 1 | PNG · ≈5 u (20 px) | 1 | Д2 §4 §7 (+A-д лавлагаа) |
| `it-horse` | Модон морь (будсан): бүтэн, толгой, бие, савлуур | 4 | PNG · бүтэн ≈14 u (56 px) | 1 | §0 §5 §6 §7 Д3 |
| `it-horse-raw` | Модон морь (будаагүй, Д3-т сийлэх үед): бүтэн, толгой, бие, савлуур | 4 | PNG · ≈14 u | 2 | Д3 |
| `it-rope` | Хашааны хялгасан олс: сэмэрсэн үзүүртэй боодол, шулуун хэсэг, сэмэрсэн үзүүр | 3 | PNG · боодол ≈10 u; шулуун 256×24 px | 1 | §0 Д1 Д2 §2 §4 §6 |
| `it-boot` | Эсгий гутал: босоо, цасанд хагас булагдсан | 2 | PNG · ≈8 u (32 px) | 1 | §1 |
| `it-goat` | Цагаан ишиг: зогсох, алхах 4, үсрэх, шинэ төрсөн хэвтэх, ганхаж босох, эсгийд ороосон, хаалганы доогуур шургалах | 10 | 2 мөр · PNG · ≈22 u | 1 | §0 Д1 Д2 |
| `it-small` | Жижиг эд: чулуу 3, саваа, гэрэлтэй цог | 5 | PNG · чулуу ≈4 u, саваа ≈20 u, цог ≈5 u | 2 | §3 Д1 §4 |
| `it-anchors` | Бэхэлгээ: гадас, хадан цагираг, хадан дэгээ, дамар | 4 | PNG · ≈8–12 u | 2 | §2 §4 §6 Д2 |
| `it-secret` | Нууц хэсгийн эд: шагай, хадагны өөдөс, чихэр, мөсөнд хөлдсөн бээлий, хос бээлий, модон аяга, урагдсан зургийн хагас | 7 | PNG · ≈6–10 u | 2 | §1 §2 §3 §4 §6 (Н1–Н5) |

**Prop**

| id | Юу | Тоо | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|---|
| `pr-ger` | Гэр: хаалга онгорхой гэрэлтэй / хаалттай харанхуй | 2 | PNG · ≈150×80 u | 1 | §0 Д1 §1 (алсад) |
| `pr-ghostger-w1` | Гэрэлтэй гэр (үхэгсэд, мөнгөн гэрэл, хаалга хаалттай) | 1 | PNG · ≈150×80 u | 1 | §6 |
| `pr-pen` | Ямааны хашаа ба хаалга: эвдэрхий түгжээтэй хаалттай, онгорхой, олсоор сул уясан | 3 | PNG · хашаа ≈80×30 u | 1 | §1 Д1 Д2 |
| `pr-wood` | Хашааны шон (олс ороосон / олс унжсан), цастай мөчир, нам мод | 4 | PNG · шон ≈40 u, мөчир ≈60 u | 2 | §0 §2 |
| `pr-snow` | Цас: цасан хана, сул цасан хана, сул хунгар, бичих цасан хана (Д1), гүн цасны овоо | 5 | PNG · хана ≈60×72 u, Д1 хана ≈180×50 u | 2 | §0 Д1 §4 §5 |
| `pr-stones` | Чулуу: хамгаалах хад, харах хад, өндөр хад, усан дахь хар хад, суудлын чулуу, хавтгай чулуу B 84×30, чулууны овоо | 7 | PNG · 20–84 u | 2 | §2 §3 §4 §5 §6 |
| `pr-bush` | Үхсэн бут: энгийн, улаан утас торсон (w1), хонх мөсөнд хөлдсөн (w0), хонх унжсан (w1) | 4 | PNG · ≈30 u | 2 | §1 §4 |
| `pr-marks` | Гарцын 5 тэмдэг: хайлаас, морины гавал, уяа (хугархай), овоолсон чулуу, тэрэгний дугуй | 5 | PNG · 14–90 u | 1 | §1 |
| `pr-river` | Гол: мөсөн дээрх зэгс, мөсөн тавиур, мөсөн хэлтэрхий 40×18 | 3 | PNG · зэгс ≈20×30 u, хэлтэрхий 40×18 u | 2 | §3 |
| `pr-icework` | Мөс: мөсөн хөшиг (бүтэн, нурсан), мөсөн хаалга (хаалттай, нээлттэй), мөсөн хүрхрээ | 5 | PNG · 20–160 u | 2 | §4 §6 |
| `pr-old` | Хуучин юм: эмээл, эвдэрсэн гүүр, хуучин авдар 40×40 | 3 | PNG · 24–80 u | 2 | §4 §5 §6 |
| `pr-overhang` | Хадан саравч (нурангиас нуугдах) | 1 | PNG · ≈120×100 u | 2 | §5 |
| `pr-ruinwall` | Нурсан чулуун хашаа (хуучин өвөлжөө) | 1 | PNG · ≈240×30 u | 1 | §6 |
| `pr-deadtree` | Хуурай мод (тэмдэг), бургасны хожуул | 2 | PNG · мод ≈60 u, хожуул ≈12 u | 2 | §6 §3 |
| `pr-windwheel` | Салхин хүрд: дугуй (4 далбаа, 4 тэмдэг), шон | 2 | PNG · ≈40 u | 2 | §6 |
| `pr-sockets` | 7A-ийн 5 тавиур: дугуй, хавтгай, ан цавтай, шовх, нүхтэй | 5 | PNG · ≈30×24 u | 2 | §7 |
| `pr-flag` | Туг (хийморь) 2 кадр, цохилтын тэмдэгт чулуу | 3 | PNG · туг ≈80 u | 2 | §7 |
| `pr-goat-adult` | Эх ямаа: хэвтээ, зогсоо | 2 | PNG · ≈40×30 u | 1 | Д2 §0 |
| `pr-ovoo-w0` | Овоо, амьд (хөх хадагтай) | 1 | PNG · ≈90 u (360 px) | 1 | §7 (+§0 алсад жижиг) |
| `pr-ovoo-w1` | Овоо, үхэгсэд (цагаан чулуу) | 1 | PNG · ≈90 u (360 px) | 1 | §7 |
| `pr-bones-w1` | Яс (үхэгсэд): нурдаг ясан тавцан, ясан багана, ясан ам (шат), далд ясан чулуу | 4 | PNG · 16–60 u | 2 | §2 §4 §6 |
| `pr-w1-a` | Үхэгсэд: хар мөсөн соёо, хар мөсөн нум, хаалттай замын хар хана, нам хонгил | 4 | PNG · 16–120 u | 2 | §2 §4 §5 §6 |
| `pr-w1-b` | Үхэгсэд: хүрдэн чулуу (сийлсэн цагирагтай), одот хавтгай, багана P, хөвөгч чулуу | 4 | PNG · 20–90 u | 2 | §4 §5 §6 §7 |

**FX**

| id | Юу | Тоо | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|---|
| `fx-seam` | Хуваагдах заадас (алтан гэрлийн босоо шугам) | 1 | 256×1024 JPG · хар дэвсгэр · lighter blend | 1 | §0 |
| `fx-windhorse` | Салхины цагаан морь: том морь, унага (2A, 6A анхааруулга) | 2 | PNG · ≈60 / 40 u | 1 | §2 §6 |
| `fx-decals` | Ул мөр: хүүхдийн гутлын мөр, ишигний туурай, чонын савар, одон хагарал, мөсний нүх, дүүгийн нарны тэмдэг | 6 | PNG · 4–16 u | 2 | §1 §3 §4 Д1 (+нууц @) |
| `fx-signs` | 4 тэмдэг: нар, сар, гал, ус (салхин хүрд, багана P) | 4 | PNG · ≈12 u | 2 | §6 |
| `fx-avalanche` | Нурангийн цасан үүл | 1 | PNG 1024×512 | 1 | §5 |
| `fx-memframe` | Дурсамжийн зөөлөн хүрээ | 1 | 1536×864 JPG · multiply | 2 | §0 Д1 Д2 Д3 |
| `fx-frost` | Хүйтний хярууны хээ (дэлгэцийн ирмэг) | 1 | 1536×864 JPG · хар дэвсгэр · screen blend | 2 | §4 |
| `fx-tear` | Урагдсан цаасан ирмэгийн маск | 1 | PNG 1024×1024 · хар/цагаан | 3 | Н1–Н5 |

**UI**

| id | Юу | Тоо | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|---|
| `ui-icons` | Бичиггүй тэмдэг: гар, олс, чулуу, дэнлүү, суудал, хадаг (ахын ертөнц), тууз (дүүгийн ертөнц), од, ◎ | 9 | PNG · тус бүр 128×128 | 2 | бүх хэсэг (HUD, Үйлдэл товч, 4A) |

Вектороор үлдэх (одоохондоо): хавтан P, хөшүүрэг L, пүрштэй хөшүүрэг S, босоо гүүр B, сүнсний гүүр GB, олсны гэрлийн шугам, дэнлүүний тойрог, хамт гэрэлтэх хил.

### D. Phase 9 — бүлгийн карт ба нууц дурсамжийн зураг (6)

Нууц хэсэг бүрийг 2 хувааж, нэгийг ах, нөгөөг дүү өөрийн ертөнцөөс олно. Тоглолтыг хэзээ ч хаахгүй. Сэдэв, улирал: story-bible §5, sections §5 #10.

| id | Юу | Хэмжээ / формат | P | Хэсэг |
|---|---|---|---|---|
| `card-ch1` | Бүлгийн төгсгөлийн бичиггүй карт | 1672×941 JPG | 1 | §7 төгсгөл |
| `mem1` | Н1 «Шагай» (намар); голд: the scattered ankle bones on the felt mat | 1672×941 JPG → 2 хэсэг PNG | 2 | §1 (нууц) |
| `mem2` | Н2 «Цагаан сар» (өвлийн сүүл); голд: their joined arms in the greeting | 1672×941 JPG → 2 хэсэг PNG | 2 | §2 (нууц) |
| `mem3` | Н3 «Мөсөн дээр» (өвөл); голд: their joined hands | 1672×941 JPG → 2 хэсэг PNG | 2 | §3 (нууц) |
| `mem4` | Н4 «Долоон бурхан» (зун, ногоон); голд: his pointing arm and the seven stars above it | 1672×941 JPG → 2 хэсэг PNG | 2 | §4 (нууц) |
| `mem5` | Н5 «Халуурсан шөнө» (хавар); голд: the wooden bowl in his hands | 1672×941 JPG → 2 хэсэг PNG | 2 | §6 (нууц) |

## 3. Prompt-ууд (хуулахад бэлэн)

Блок бүр: дээр нь id ба хавсаргах зураг, доор нь англи prompt + «Avoid:» мөр.

### A. Дүр

**`b-crouch`** — Ах: бөхийх 1 + мөлхөх 4 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 5 poses, left to right: 1) crouching low, knees deeply bent, mittens on his knees, eyes forward; 2) crawling on hands and knees, back low and level, near hand reaching forward, far knee forward; 3) crawl passing pose, hands under the shoulders; 4) crawl, far hand forward, near knee forward; 5) crawl passing pose. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-ledge`** — Ах: хадны уруулд унжих 1 + дээш гарах 3 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 4 poses, left to right. In every pose the same plain grey block sits at the same height near the top of the image (it will be erased): 1) hanging from the top edge of the block, both arms straight up, mittens gripping the edge, body and legs hanging straight down; 2) pulling up, elbows bent, chest level with the edge; 3) one knee up on top of the block, leaning forward; 4) standing up on top of the block, the back foot still lifting. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, the grey block identical and at the same height in all poses, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-rope`** — Ах: олсонд унжих 1, авирах 2, савлах 2, нэг гараар хөшүүрэг барих 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 6 poses on a thin vertical brown rope that runs straight up and down through each pose (it will be erased): 1) hanging still, both mittens gripping the rope above his head, legs together and slightly bent; 2) climbing, near hand higher, far knee raised, boots pinching the rope; 3) climbing, far hand higher, near knee raised; 4) swing forward: hands on the rope above his head, body tilted, both legs kicked forward together; 5) swing back: body tilted the other way, legs trailing behind; 6) hanging from the rope by the far hand only, the near arm stretched out sideways gripping a lever handle (no lever drawn). The rope stays vertical in all poses (the game rotates the sprite when swinging). Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, the rope at the same place in every pose, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-traverse`** — Ах: хэвтээ олсонд гараараа дамжих 4 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 4 poses hanging under a thin horizontal brown rope at the same height in every pose (it will be erased), knees pulled up, moving hand over hand to the right: 1) both hands together on the rope; 2) near hand reaching forward; 3) hands wide apart; 4) far hand catching up. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, the rope at the same height in every pose, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-pick`** — Ах: бөхийж авах/тавих, босох, барьж зогсох · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 3 poses: 1) bending at the hips and knees, near hand reaching down to the ground; 2) straightening up, holding a small dark round stone in both hands at chest height; 3) standing still, holding the small stone at his chest with both hands. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-carry`** — Ах: барьж алхах 6 (морь, чулуу) · Хавсаргах: `00-887f95a4.png` + `ref-walk-b.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 6 poses: a walk cycle while carrying. Both mittens hold a small dark round stone at chest height and stay still; the legs copy the second attached walk strip: 1) contact, near leg forward; 2) down; 3) passing; 4) contact, far leg forward; 5) down; 6) passing. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-throw`** — Ах: шидэх 3 (чулуу, олс) · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 3 poses: 1) wind-up, weight on the back foot, near arm drawn back behind his head holding a small stone; 2) release, stepping forward, arm stretched forward at shoulder height, hand opening; 3) follow-through, arm swung down across his body, leaning forward. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-pull`** — Ах: олс татах 2 (чарга, дамар, хэлтэрхий) · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 2 poses: 1) standing, leaning back, pulling a rope hand over hand, both mittens on a rope that runs up and forward out of the frame; 2) the same, one step back, leaning back more, straining. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-sled`** — Ах: чулуун дээр суух 1, чарган дээр 3, чарган дээрээс гар сунгах 1 · Хавсаргах: `it-sled` + `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 5 poses: 1) sitting on a low flat stone, legs down, hands on his knees; 2) sitting upright on the first attached small wooden sled, knees up, holding its front strap; 3) on the sled, leaning back, boots pushed forward to brake; 4) on the sled, ducking low and forward, chin over his knees; 5) on the sled, stretching one arm up and back as high as he can, reaching for a hand above him, face turned up. The sled is identical in poses 2-5. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-lamp`** — Ах: дэнлүү барьж зогсох 1, дэгээнд өлгөх 1 · Хавсаргах: `it-lantern` (асаалттай) + `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 2 poses: 1) standing, holding the first attached lit kerosene lantern forward at waist height by its top handle, near arm bent; 2) stretching up on his toes, lifting the lantern high above his head as if hanging it on a hook (no hook drawn). The lantern is identical in both, with a small flame and no glow halo. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-lampwalk`** — Ах: дэнлүүтэй алхах 6 · Хавсаргах: `it-lantern` + `00-887f95a4.png` + `ref-walk-b.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 6 poses: a walk cycle holding the first attached lit lantern forward at waist height by its handle; the lantern arm stays steady, the other arm swings lightly; the legs copy the third attached walk strip: 1) contact, near leg forward; 2) down; 3) passing; 4) contact, far leg forward; 5) down; 6) passing. Small flame, no glow halo. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-tow`** — Ах: чарга оосроор чирэх 6 · Хавсаргах: `00-887f95a4.png` + `ref-walk-b.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 6 poses: walking forward while pulling a sled behind him: body leaning forward about 15 degrees, both mittens holding a strap over his near shoulder; the strap runs back behind him and ends just behind his heels (no sled drawn); the legs copy the second attached walk strip: 1) contact, near leg forward; 2) down; 3) passing; 4) contact, far leg forward; 5) down; 6) passing. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-kneel`** — Ах: алгаа цасанд 1, хоёр гараар дарах 1, ухах 2 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 4 poses: 1) kneeling on one knee, near palm pressed flat on the snow, head bowed; 2) kneeling on both knees, both hands pressing down firmly on something on the ground (nothing drawn); 3) kneeling, digging in the snow with both hands, scooping; 4) digging, throwing snow back over his shoulder. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-tie`** — Ах: гадсанд уях 1, хаалганд уях 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 2 poses: 1) kneeling at a low wooden stake (draw the stake), tying a rope knot around it with both hands; 2) standing, tying a rope around a gate post at waist height with both hands (no post drawn). Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-write`** — Ах: цасан ханан дээр саваагаар бичих 2 (ардаас) · Хавсаргах: `00-887f95a4.png` (ардаас харсан кадр)
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, seen from behind (back view, like the back-view drawings in the top row of the sheet). 2 poses: standing in front of a wall (not drawn), writing on it with a short stick raised to the height of his head: 1) stick up and to the left; 2) stick moved down and to the right. Back view, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front view, side view, changed outfit or hair, extra fingers, realistic, 3D render, glow, scenery, text.
```

**`b-carve`** — Ах: сандал дээр толгой доош сийлэх 3 (давталт) · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 3 poses: sitting on a low wooden stool (draw the stool), facing right, head bowed low, carving a small piece of wood with a small knife held in his far hand: 1) knife at the start of a stroke; 2) mid-stroke, a curl of wood shaving; 3) end of the stroke. His head stays down in all poses. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-misc`** — Ах: хаалга барих 1, цасанд хэвтэх 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 2 poses: 1) standing, holding a door open with his near arm stretched out to the side (no door drawn), looking back; 2) lying on his back in the snow, arms spread, looking up, smiling. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-ritual`** — Ах: овоонд чулуу нэмэх 1, хадаг уях 1, хоосон бүсээ тэмтрэх 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 3 poses: 1) reaching up to place a small stone on top of a cairn (no cairn drawn), the stone in his near hand; 2) arms raised, tying a blue khadag scarf onto a pole above his head; 3) standing, one hand feeling the empty belt at his back, looking down over his shoulder. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`b-wind`** — Ах: салхины эсрэг алхах 2 + салхинд түлхэгдэх 2 · Хавсаргах: `00-887f95a4.png` + `ref-walk-b.png`
```text
Game sprite strip of the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens. 4 poses: 1-2) walking into a strong headwind, leaning far forward, near hand holding his cap down; 3-4) knocked back by a gust, stumbling backward, arms out for balance. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat off-white #F2EFEA background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark.
```

**`s-crouch`** — Дүү: бөхийх 1 + мөлхөх 4 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 5 poses: 1) crouching small, knees bent, hands on her knees; 2) crawling on hands and knees through a low gap, head low, ribbon tails trailing behind, near hand forward, far knee forward; 3) crawl passing pose; 4) crawl, far hand forward, near knee forward; 5) crawl passing pose. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-pick`** — Дүү: жижиг юм авах, барьж зогсох · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 2 poses: 1) bending down, both hands cupped near the ground, picking up a tiny pale-white pebble; 2) standing, both hands cupped together at chest height holding the tiny pebble, looking at it. No glow (the game adds it). Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-carry`** — Дүү: цог барьж алхах 6 · Хавсаргах: `00-887f95a4.png` + `ref-walk-s.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 6 poses: a careful, small-step walk cycle holding cupped hands together at chest height with a tiny pale-white pebble inside, ribbon tails swaying; the legs copy the second attached walk strip: 1) contact, near leg forward; 2) down; 3) passing; 4) contact, far leg forward; 5) down; 6) passing. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-bell`** — Дүү: хонх өргөх 1, дуугаргах 2 (s4-өөс ◎) · Хавсаргах: `it-bell` + `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 3 poses: 1) holding the first attached small copper bell up in front of her face by its red cord, near arm raised; 2) shaking it, the bell swung forward; 3) the bell swung back, eyes closed, listening. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-float`** — Дүү: салхинд хөвөх 3 (өргөх багана) · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 3 poses: 1) rising onto her tiptoes, arms opening, dress, hair and ribbon tails starting to lift; 2) floating with her feet a quarter of her height above the baseline, arms spread softly, dress hem, hair and ribbon tails drifting upward; 3) floating drift at the same height, leaning forward a little, one leg bent back. No glow. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, pose 1 standing on one straight invisible baseline and poses 2-3 floating above it, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-sit`** — Дүү: өвдгөө тэвэрч суух 1, хөлөө жийж суух 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 2 poses: 1) sitting on the ground hugging her knees, chin resting on them, looking ahead; 2) sitting with her legs stretched forward, hands in her lap, looking up. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-sled`** — Дүү: сүүдэр чарган дээр 3 (суух, хойш, бөхийх) · Хавсаргах: `it-sled` + `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 3 poses on a sled shaped like the first attached sled but painted as a solid flat black shadow: 1) sitting on it holding its front strap, hair and ribbon tails blown back; 2) leaning back, eyes wide; 3) ducking low and flat on the sled. The black sled is identical in all poses. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-limp`** — Дүү: ганц гуталтай чичрэх 1, доголох 4, баярлаж дэвхцэх 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 6 poses: 1) standing on one foot, the other foot (only a white sock, no shoe) lifted off the snow, shivering, arms held close; 2-5) a limping walk cycle, favouring the sock foot, short uneven steps; 6) a happy little hop with both feet off the ground, now wearing both shoes. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-cold`** — Дүү: хүйтэнд өөрийгөө тэврэх 1, удаан алхах 2 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 3 poses: 1) standing, hugging herself tightly, shoulders up, shivering; 2-3) a slow shuffling walk while hugging herself. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-gesture`** — Дүү: сөхрөх 1, хөлийн үзүүр дээр алга өргөх 1, алга таших 1, цасанд хэвтэх 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip of the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 4 poses: 1) kneeling on both knees, hands on the ground; 2) standing on tiptoe, one palm raised flat above her head as if pressing against glass; 3) clapping her hands, delighted; 4) lying on her back in the snow, arms spread, laughing. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair.
```

**`s-lighthorse`** — Дүү гэрэл моринд: морь ганцаараа 1, суух 1, давхих 4, үсрэх 1 · Хавсаргах: `00-887f95a4.png`
```text
Game sprite strip: a small foal made of soft silver-white light (a gentle young horse, pale and slightly translucent, painted, no halo) and the exact same little girl as the small figures in the attached sprite sheet (lower rows; ignore the large drawing on the left): about 7 years old, chibi proportions with a big head, a chin-length white-silver bob with bangs, a big red bow at the back of her head with two long red ribbon tails, a plain cream-white long-sleeved felt dress to the knees, white knee socks, white shoes. 7 poses: 1) the light foal standing alone; 2) the girl sitting bareback on the foal, holding its mane, standing still; 3-6) the foal galloping with the girl on its back (gallop cycle), her hair and ribbon tails streaming back; 7) the foal leaping with her on its back. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, the foal's hooves on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat dark grey #3A3D42 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, dark hair, brown horse, saddle, warm colours.
```

**`sa-base`** — Амьд дүү: одоогийн 11 кадрын өнгө засвар (idle, walk 1-6, jump, look, reach, call) · Хавсаргах: `sa-src-01…11.png` (нэг удаад нэг) + `01-982f6dd4.png`
Засварын хэрэгсэл (image edit)-ээр кадр бүрд нэг удаа (11 удаа), ижил текстээр:
```text
Edit this sprite only. Recolour her hair to dark brown-black like the second picture, keeping the exact hair shape, bangs and outline. Change the white knee socks and white shoes into grey-beige knee-high felt boots with the same outline. Add a light rosy tone to her cheeks. Keep everything else exactly the same: pose, size, face, cream dress, red bow and ribbon tails, line work, plain background.
Avoid: changing the pose, face, size or dress, new objects, glow, white hair.
```

**`sa-play`** — Амьд дүү (§0): цасан бөмбөг 2, гүн цасанд шигдэх 1, өшиглөх 1, олс чирэх 1, чичрэх 1, хэвтэх 1, агаарт гар сунгах 1 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. 8 poses: 1) winding up to throw a snowball, near arm back holding a small snowball; 2) throwing, arm forward; 3) stuck in deep snow, her legs sunk to the knees (cut off by a flat line of snow), arms raised, struggling; 4) kicking forward hard with one leg; 5) leaning back pulling a rope held in both hands, the rope end trailing out of the frame; 6) shivering, hugging herself; 7) lying on her back in the snow, arms spread, laughing; 8) flying through the air, blown forward and up, body stretched, one arm reaching back behind her. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, poses 1-6 resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`sa-write`** — Амьд дүү: цасан ханан дээр хуруугаар бичих 2 (ардаас) · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots, seen from behind (back view; the back of her head and bow like the head drawings at the bottom left of the sheet). 2 poses: standing on tiptoe in front of a wall (not drawn), writing on it with one finger at the height of her head: 1) finger up and to the left; 2) finger moved down and to the right. Back view, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front view, side view, changed outfit, white hair, extra fingers, realistic, 3D render, glow, scenery, text.
```

**`sa-mem`** — Амьд дүү: хонх уях 1, хэсэг нийлүүлэх 1, сандал дээр будах 1 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. 3 poses: 1) kneeling, holding a short red ribbon cord with a tiny copper bell in both hands at chest height, tying a knot; 2) kneeling, both hands pressing two small wooden pieces together in her lap; 3) sitting on a low wooden stool (draw the stool), painting a small wooden toy on her lap with a thin brush. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`sa-kid`** — Амьд дүү шинэ төрсөн ишиг тэвэрсэн: зогсох 1, алхах 4 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png` + `02-82543769.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. She carries a newborn white goat kid (like the third attached picture, but newborn: no horns, no neckerchief) hugged against her chest with both arms, its head over her shoulder. 5 poses: 1) standing; 2-5) a careful walk cycle. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`sa-window`** — Амьд дүү: цонхонд хөлийн үзүүр дээр 1, шилэн дээр зурах 1, ах руу эргэж харах 1 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. 3 poses: 1) standing on tiptoe facing right, both palms flat against an invisible window pane in front of her face (no window drawn); 2) on tiptoe, drawing on the invisible glass with one finger; 3) standing, turning her head to look back over her shoulder (to the left), her body still facing right. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`sa-ride`** — Амьд дүү модон морин дээр найгах 2 · Хавсаргах: `it-horse` + `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip of the same little girl as the small figures in the attached sprite sheet, but alive and warm like the third attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. She sits astride the small wooden rocking horse from the first attached image, holding its ears, laughing. 2 poses: 1) rocked forward; 2) rocked back. The horse is identical in both. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, the rockers on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`bs-shoulder`** — Ах дүүгээ мөрөн дээрээ: зогсох 1, алхах 6, мөчир сэгсрэх 1 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png` + `ref-walk-b.png`
```text
Game sprite strip: the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, carrying his little sister on his shoulders; she is the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. She sits astride the back of his neck, her hands resting on his cap, her legs hanging down over his chest; he holds her ankles with both mittens. Both are happy. 8 poses: 1) standing still; 2-7) a walk cycle with his legs copying the third attached walk strip, she bounces slightly, ribbon tails flying back; 8) standing still, she reaches up with both hands, shaking a branch above them (no branch drawn). Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`bs-sled`** — Хоёулаа нэг чарган дээр (ах урд, дүү ард): гулгах 1, дүү бөхийх 1, дүү ардаас тэврэх 1 · Хавсаргах: `it-sled` + `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip: the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, and his little sister, the same little girl as the small figures in the attached sprite sheet, but alive and warm like the third attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots, riding the first attached wooden sled together: he sits in front steering with the front strap, she sits behind him. 3 poses: 1) gliding fast, both laughing, her hands on his shoulders; 2) she ducks low behind him, he stays upright; 3) she hugs him tightly from behind, her face pressed against his back, eyes closed, her hair and ribbon tails blown back. The sled is identical in all poses. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`bs-tug`** — ТЭР ШӨНӨ: дүү ахын ханцуй татах 3 (чимхэх, татах 1, хойш тонгойж татах 2) · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip: the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, and his little sister, the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. In every pose the boy sits on a low wooden stool (draw the stool) on the left, facing right, head bowed low, carving a small piece of wood with a knife in his far hand; the girl stands on the right facing LEFT toward him (only here does she face left). 3 poses: 1) she pinches his near sleeve between thumb and forefinger; 2) she pulls it down a little, his arm sways, he keeps carving; 3) she pulls with both hands, leaning far back with her whole body, his sleeve stretched and his shoulder dipping, his head still bowed. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`bs-play`** — Дүү ахын нуруун дээр үсрэх 1 · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite: the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, and his little sister, the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. 1 pose: she has just jumped onto his back from behind, clinging to his neck with her legs around his waist; he stumbles forward, laughing. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

**`bs-cap`** — Ах малгайгаа дүүд өмсгөх 2 (Шийдэх: малгай уу, бээлий үү) · Хавсаргах: `00-887f95a4.png` + `01-982f6dd4.png`
```text
Game sprite strip: the exact same boy as in the attached sprite sheet (top rows): about 12 years old, chibi proportions with a big head (about one third of his height), black hair, a dark grey-brown newsboy cap with a short peak, a knee-length padded grey-brown winter deel with a stand collar, a dark red sash belt knotted at the front, dark brown trousers, dark brown felt boots, dark mittens, and his little sister, the same little girl as the small figures in the attached sprite sheet, but alive and warm like the second attached picture: a dark brown-black chin-length bob with bangs, rosy cheeks, the same big red bow with two long tails, the same cream felt dress, grey-beige knee-high felt boots. 2 poses: 1) the boy takes off his newsboy cap and puts it on his shivering sister's head; 2) the girl wearing his big cap, slipping over her eyes, smiling; the boy bareheaded beside her. Strict side view facing right, full body, no perspective. All poses in one row (or two rows if many), evenly spaced with wide gaps, the same scale in every pose, all resting on one straight invisible baseline, nothing touching the image edges. Hand-painted storybook game sprite matching the sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft even light from the front-left. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: front or three-quarter view, facing left, changed face, outfit or hair, extra fingers or limbs, scarf, hood, backpack, realistic, 3D render, anime cel shading, thick black outline, glow, red haze, scenery, floor shadow, cropped feet, text, watermark, white hair.
```

### B. Орчин

#### E0 · Дурсамж: гэрийн ард толгод (нарлаг өдөр → алтлаг → шуурга)

**`e0-sky`** — Тэнгэр, нарлаг өдөр · Хавсаргах: `bg0-sky.jpg` (бүтэц)
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. A bright, calm winter day: a soft muted blue sky with thin warm cream clouds, a small pale sun with a gentle halo, a warm cream glow along the horizon. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #8FA9C2, #F3E6CA, #FFE7B0.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e0-sky-gold`** — Тэнгэр, алтлаг үдээс хойш (З7) · Хавсаргах: `e0-sky`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. A late winter afternoon: a low golden sun on the right, a warm gold and peach glow along the horizon, soft blue fading above. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #9AA6B8, #F2CF8E, #FFD98A.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e0-sky-storm`** — Тэнгэр, үдшийн шуурга (З8–З9) · Хавсаргах: `e0-sky`, `07-504a72d4.png` (шуурга)
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. The same sky as a snowstorm rolls in: heavy grey clouds coming from the right, the sun swallowed, long streaks of blowing snow, the warm colour draining away. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #4A4C56, #A9A39A, #E8C890.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e0-far`** — Алс · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. Gentle rolling snowy hills with a few tiny bare trees and a faint line of distant fence posts. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e0-near`** — Ойр · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Soft snow drifts, a few low snow-capped caragana bushes, small dry grass clumps poking out of the snow, two or three leaning wooden fence posts. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e0-ground`** — Газар (налуутай) · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only a few dry grass tips and small snow lumps rising from it. Below the line: deep soft snow in very light greys with gentle blue-grey shadow ripples, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e0-fgL`** — Урд тал, зүүн · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A big clump of dry steppe grass with snow caps on its blades, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e0-fgR`** — Урд тал, баруун · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A leaning wooden fence post with a tuft of dry grass and a little snow on top, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E1 · Шуурганы дараах тал (үүр)

**`e1-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `10-b550014b.png`, `11-3c7ad1a4.png`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. The morning after a snowstorm: low grey-violet clouds breaking apart, a pale amber dawn glow along the horizon, a soft low sun just above the horizon on the right. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #3E3C47, #E2B47E, #F4CF96.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e1-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A still, cold night: a deep blue-black sky, a small pale moon low on the left, a faint grey-blue band along the horizon, a few sparse tiny stars. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #12151B, #6C7684, #E6EAF0.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e1-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. A wide open steppe with low, smooth rolling hills under fresh snow, wind-blown snow haze low along the ground, a tiny line of distant fence posts. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e1-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Wind-swept snow drifts, clumps of tall dry steppe grass bent by the storm with snow on them, a few broken leaning wooden fence posts, dark rocks half-buried in snow. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e1-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e1-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the grass is black and frozen still, the fence posts are bare and darker, grey frost instead of snow, a few half-buried animal skulls and pale stones among the grass; quieter and emptier. Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e1-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small dry grass tips and snow lumps rising from it. Below the line: a snow crust with wind ripples and a few dark stones, in light greys, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e1-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e1-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only thin black dead grass tips rising from it. Below the line: hard frozen grey earth with frost cracks and a few small pale bones, in mid greys, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e1-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A big snow-covered clump of dry steppe grass bent by the wind, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e1-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A broken wooden fence post leaning over, with a frayed rope end and dry grass, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E2 · Өгсүүр (бүрхэг өглөө, салхи)

**`e2-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `07-504a72d4.png`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. An overcast cold morning in the mountains: a flat pale grey sky, a weak white sun disc behind thin cloud, long streaks of blowing snow across the sky. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #4C4D55, #CDBDA2, #ECDDBE.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e2-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A dark slate-blue sky crossed by long thin pale wind streaks, a few faint stars, no moon. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #151920, #77818F, #C9D3E0.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e2-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. A range of steep snowy mountain slopes and rocky crags whose outline rises and falls evenly so it can tile, mist pooling in the valleys below. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e2-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Big snow-covered boulders, rocky outcrops and a few bare larch trees bent by the wind on a mountainside, snow blowing off the rock edges. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e2-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e2-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the boulders are black and bare, the larches are dead with broken tops and twisted branches, thin pale mist low between the rocks, no snow. Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e2-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small rocks and snow lumps rising from it. Below the line: snowy scree and rough rock in light-to-mid greys, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e2-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e2-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small sharp black stones rising from it. Below the line: cold grey scree with frost, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e2-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A jagged rock edge with snow blowing off it, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e2-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. Dry mountain grass and a twisted juniper branch bent hard by the wind, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E3 · Хөлдсөн гол (үд)

**`e3-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `10-b550014b.png`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. A flat, colourless midday winter sky, a pale white sun hidden in haze, very calm and cold. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #5C6169, #CFCBC2, #F0EADD.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e3-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A black-blue night sky with slow drifting bands of mist, a few faint stars, a faint cold glow low on the horizon. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #11151B, #5D6977, #A9BBCD.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e3-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. A wide, flat river valley with low banks, distant rows of bare willow bushes, flat snow fields and a thin mist over the river. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e3-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Snow-covered river banks, clumps of frozen reeds and bare willow bushes with ice on their twigs, a few icicles. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e3-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e3-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the same reeds and willows are black and still, wisps of pale mist rise from the water, no snow. Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e3-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only frozen reed stubs and snow lumps rising from it. Below the line: a frozen river bank of sand and pebbles under thin snow, in light greys; put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e3-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e3-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only black reed stubs rising from it. Below the line: dark wet stones and black mud of a river bank with thin pale frost lines, in dark greys; put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e3-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A thick clump of frozen reeds with icicles, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e3-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A bare willow bush with drooping twigs and icicles, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E4 · Харанхуй хавцал (бүрий)

**`e4-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. Dim late-afternoon light seen from deep inside a narrow ravine: a dark brown-grey sky with one thin band of dull amber light low down, and toward the right edge a warmer glow of sunset (the way out of the ravine). Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #2F2924, #7E6A52, #E68D4B.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e4-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. An almost black sky with a thin blue-grey band low down and three or four tiny stars. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #0A0C10, #2B323C.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e4-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. The far walls of a narrow rocky ravine in overlapping layers with slightly darker gaps between them and a thin bright opening at the top. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e4-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Tall rock walls of a narrow ravine with frozen waterfall streaks, hanging icicles and dangling dry roots, painted in mid greys with clear texture, not black (the game adds the darkness). Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e4-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e4-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the same walls with faint pale mineral veins and frost patterns, no icicles, still in mid greys and not black (the game adds the darkness). Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e4-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small fallen stones and ice lumps rising from it. Below the line: a rocky ravine floor with ice patches and gravel, in mid greys, not black; put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e4-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e4-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small sharp stones rising from it. Below the line: a smooth stone floor with thin pale cracks, in mid-dark greys, not black; put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e4-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A jagged rock edge with hanging roots, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e4-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A broken rock spur with long icicles, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E5 · Нуруу, чаргын зам, хуучин өвөлжөө (нар жаргах)

**`e5-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `11-3c7ad1a4.png`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. A winter sunset over the mountains: a long, low band of soft orange light along the horizon, violet-grey clouds above, the sun just touching the horizon on the right. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #3E3444, #E68D4B, #F7B66A.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e5-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A deep indigo night sky with a low cold blue horizon band and a few more stars than usual (still sparse), calm. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #121520, #4B5571, #D9DFEA.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e5-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. A long mountain ridge with snow plumes blowing off its crest and a wide valley far below. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e5-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. A snowy mountainside with scattered snow-laden larch trees and bushes, long soft shadows. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e5-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e5-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the same trees are dead and black with no snow on them, grey frost on the ground. Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e5-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small snow lumps rising from it. Below the line: smooth packed snow in light greys with soft shading, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e5-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e5-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only tiny frost spikes rising from it. Below the line: a grey frozen snow crust with frost, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e5-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A young larch heavy with snow, its branches drooping, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e5-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A bush buried in snow with a spray of powder snow, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### E5b · Хуучин өвөлжөө: бүрэнхий (E5-ийн давхаргатай)

**`e5b-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `e5-sky-w0`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. Blue hour after sunset in winter mountains: a deep blue-violet sky, the last thin dusky rose line on the horizon, the first few stars. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #262836, #8E6E66, #E9B36A.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e5b-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A deep blue night sky, a low grey-blue horizon, sparse stars, a soft silver haze. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #0F121A, #434C64, #D3DBE8.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

#### E6 · Даваа ба овоо (шөнө)

**`e6-sky-w0`** — Тэнгэр, амьд · Хавсаргах: `bg0-sky.jpg`, `03-c03ae68b.png`
```text
Painted storybook sky for a side-scrolling game background, side view, 16:9. A clear winter night over a high mountain pass: a deep blue sky with many small stars and a bright moon behind thin clouds on the left. Only sky: no ground, hills, trees or people; the lowest quarter fades into a soft hazy horizon glow. The sun or moon sits between 30% and 65% of the height; nothing important in the top 10%. Soft gouache with charcoal texture and paper grain, very soft and painterly. Muted palette: #0F1322, #2D3452, #E8E6DC.
Avoid: ground, mountains, trees, buildings, people, birds, text, frame, vignette, lens flare, photo, 3D, saturated colours.
```

**`e6-sky-w1`** — Тэнгэр, үхэгсэд · Хавсаргах: `12-6e9ba737.png` (баруун тал), `hoyor-yertonts-v03.jpg` (баруун доод)
```text
Painted storybook night sky for the world of the dead in a side-scrolling game, side view, 16:9. A very deep, still night with sparse stars and a soft silver-white glow low on the horizon. Only cold greys and blue-greys, no warm colour. Only sky; the lowest quarter is a pale cold haze. A moon, if any, between 30% and 65% of the height; nothing important in the top 10%. Sparse tiny stars. Soft gouache with charcoal texture and paper grain. Palette: #0C0E16, #2C3348, #F2F4F8.
Avoid: warm colours, ground, mountains, trees, people, text, frame, vignette, lens flare, many stars, galaxy, photo, 3D.
```

**`e6-far`** — Алс (2 ертөнц) · Хавсаргах: `bg0-far.jpg` (давхаргын жишээ)
```text
Greyscale ink-wash parallax background layer on pure white paper for a side-scrolling game, side view, wide 3:2. A high mountain pass: a snowy saddle between jagged peaks, the outline rising and falling evenly so it can tile. Paint everything in very light, hazy greys (nothing darker than 45% grey), as if far away in mist; all empty areas stay pure white: no sky tone, no gradient, no clouds. A flat, level ground line at 83% of the height. Seamless: the left and right edges must join perfectly when tiled. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky gradient, sun, clouds, people, animals, buildings, text, border, vignette, tilted horizon, black areas.
```

**`e6-near-w0`** — Ойр, амьд · Хавсаргах: `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. Wind-carved rocks, small piles of stones and snow at a high mountain pass, dry grass sticking out of the snow. Mid to dark greys with soft painted detail and a few lighter highlights, the darkest accents near black; everything behind the shapes stays pure white: no sky tone, no gradient. A flat, level ground line at 78% of the height; the shapes stand on it. Seamless left and right edges. Soft gouache and charcoal texture, paper grain. No single landmark.
Avoid: colour, sky tone, sun, clouds, people, buildings, text, border, vignette, tilted ground, perspective road.
```

**`e6-near-w1`** — Ойр, үхэгсэд · Хавсаргах: `e6-near-w0` + `bg0-near.jpg`
```text
Greyscale ink-wash parallax layer on pure white paper for a side-scrolling game, side view, wide 3:2. The same place as the attached image: keep the same composition, the same shapes in the same positions and the same ground line at 78% of the height, but in the world of the dead: the same rocks are black, with scattered pale white stones among them, no snow, very still. Mid to dark greys, the darkest accents near black; everything behind the shapes stays pure white. Seamless left and right edges. Soft gouache and charcoal texture, paper grain.
Avoid: colour, sky tone, gradient, sun, clouds, people, blood, gore, text, border, vignette, a different layout.
```

**`e6-ground-w0`** — Газар, амьд · Хавсаргах: `bg0-ground.jpg`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small stones and snow lumps rising from it. Below the line: packed snow with the scattered stones of a high pass, in light greys, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e6-ground-w1`** — Газар, үхэгсэд · Хавсаргах: `e6-ground-w0`
```text
Horizontal ground strip for a side-scrolling game, greyscale ink-wash on pure white paper, side view with no perspective, wide 3:2. The same ground as the attached image (the same surface line), but in the world of the dead. A straight, level ground surface line at 40% of the height. Above the line: pure white, with only small white pebbles rising from it. Below the line: dark grey ground scattered with small white pebbles and frost, an even texture with no horizontal stripes (it will be bent along slopes); put the detail in the band just under the line, the lowest part can be plain and dark. Seamless left and right edges. Soft gouache and charcoal texture.
Avoid: colour, sky, horizon, perspective, footprints, people, text, border, tilted ground, long horizontal stripes.
```

**`e6-fgL`** — Урд тал, зүүн (2 ертөнц) · Хавсаргах: `bg0-fgL.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A dark weathered boulder with dry grass, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

**`e6-fgR`** — Урд тал, баруун (2 ертөнц) · Хавсаргах: `bg0-fgR.jpg`
```text
Foreground silhouette for a side-scrolling game, greyscale ink-wash on pure white paper, side view, tall 2:3. A tall narrow standing stone with a dry wooden stick leaning on it, rising from the bottom edge, very close to the camera: near-black, softly out of focus, edges fading to white toward the left, right and top. Nothing else; pure white around it.
Avoid: colour, background, sky, ground line, people, text, frame.
```

#### Дурсамжийн дэвсгэр (нэг дэлгэц, гулсана)

**`e8-shelter`** — Гэрийн гадна ба хот саравч, өвлийн эхний хүйтэн цастай шөнө · Хавсаргах: `03-c03ae68b.png`, `06-09ec07b9.png`
```text
Wide game backdrop, side view, 16:9, painted storybook style like the attached film frames (soft gouache, charcoal texture, paper grain): the first bitterly cold, snowy night of early winter outside a Mongolian ger. On the left, the felt wall of the ger with its painted wooden door, warm light leaking from the door gap; on the right half, a low wooden goat shelter with plank walls with gaps, a roof beam, straw on the floor and snow on the roof. Falling snow, cold blue moonlight, deep snow on the ground, frosty air. A flat ground line at 87% of the height; the middle and the shelter floor kept simple and empty for the characters. No people, no animals and no lantern (added separately).
Avoid: spring, green grass, people, animals, text, perspective floor, modern objects, vignette.
```

**`e7-room`** — Гэрийн дотор, орой/шөнө: зуух, сандал, цантсан цонх · Хавсаргах: `04-43c3593e.png`, `09-ff79af48.png`
```text
Single-screen game backdrop, side view, 16:9, painted storybook style like the attached film frames (soft gouache, charcoal texture, warm light, paper grain): inside a Mongolian ger in the evening. Left third: a small iron stove with a warm glow and a kettle; middle: open floor with felt rugs and room for a low stool; right third: the painted wooden door with a small frosted window (frost patterns, dark blue night outside). The lattice wall, roof poles and painted chests behind. Warm lantern light. A flat floor line at 87% of the height; the middle kept simple for the characters. No people, no animals.
Avoid: people, animals, text, perspective floor, modern objects, Chinese or Japanese elements, vignette.
```

**`e7b-room`** — Мөн өрөө ТЭР ШӨНӨ: цонхоор шуурга ба ишиг · Хавсаргах: `e7-room` (засвар), `05-177e78d4.png`
```text
Edit the attached image only: the same ger interior with exactly the same layout, on the night of the snowstorm. The small window in the door shows a blizzard outside and a white goat kid with a small red neckerchief standing in the snow, looking in. The room light is dimmer, the stove glow lower, cold blue light falls from the window. Keep everything else exactly the same.
Avoid: changing the layout, people, text, extra objects.
```

#### Хавтан (tile)

**`t-rock-w0`** — Хадны хана, амьд · Хавсаргах: `bg0-near.jpg` (хэв маяг)
```text
Seamless square texture tile that repeats in all four directions, greyscale ink-wash on pure white paper: the vertical face of rough mountain rock seen straight on, cracks and small ledges, snow in the cracks, mid greys. Soft gouache and charcoal texture, side view of a cliff face, no perspective.
Avoid: colour, perspective, sky, ground, edges that do not match, text.
```

**`t-rock-w1`** — Хадны хана, үхэгсэд · Хавсаргах: `t-rock-w0`
```text
Seamless square texture tile that repeats in all four directions, greyscale ink-wash on pure white paper: the same kind of rock face as the attached image but in the world of the dead: bare black-grey rock with thin pale frost lines, no snow, dark greys. Soft gouache and charcoal texture, no perspective.
Avoid: colour, snow, perspective, sky, edges that do not match, text.
```

**`t-lip-w0`** — Бараан хадны уруул (барьж болно) · Хавсаргах: `t-rock-w0`
```text
Seamless horizontal strip that repeats from left to right, painted storybook style (soft gouache, charcoal texture, muted colours), wide: the top edge of a rock ledge seen from the side, a bare, dark, slightly overhanging rock lip with a clear edge a child could grab, no snow on the edge itself, a little snow dust further back, the rock below fading out. Plain flat pale blue-grey #AEB7C4 background.
Avoid: snow on the edge, rounded soft edge, perspective, plants, text.
```

**`t-snowcap-w0`** — Цасан малгайтай ирмэг (барихгүй) · Хавсаргах: `t-rock-w0`
```text
Seamless horizontal strip that repeats from left to right, painted storybook style (soft gouache, charcoal texture), wide: the top edge of a ledge covered by a thick, soft, rounded cap of snow that bulges over the edge (clearly not something to grab), white with soft blue-grey shading. Plain flat dark grey #3A3D42 background.
Avoid: bare rock edge, sharp lip, perspective, plants, text.
```

**`t-ice-w0`** — Голын мөс (хажуугаас) · Хавсаргах: `bg0-ground.jpg` (хэв маяг)
```text
Seamless horizontal strip that repeats from left to right, greyscale ink-wash on pure white paper, wide image: thick river ice seen from the side, a light top surface with snow dust, then cracks and trapped bubbles getting darker with depth. Every part looks the same (thin ice must not be visible). Side view, no perspective. Soft gouache texture.
Avoid: colour, sky, banks, people, perspective, visible weak spots, text.
```

**`t-water-w1`** — Хар урсгал ус (хажуугаас) · Хавсаргах: `hoyor-yertonts-v03.jpg` (өнгө)
```text
Seamless horizontal strip that repeats from left to right, painted storybook style, wide image: black flowing water seen from the side, a thin pale blue-grey surface line with small ripples and faint pale current streaks underneath, almost black (#0B0E12) with highlights #A9BBCD. Side view, no perspective. Soft gouache texture.
Avoid: warm colours, sky, banks, reflections of objects, people, text.
```

### C. Эд зүйл, prop, FX, UI

**`it-lantern`** — Дэнлүү: унтраалттай, асаалттай · Хавсаргах: `00-887f95a4.png`
```text
2 images side by side, the same scale: an old kerosene hurricane lantern like the one in the attached sheet, with a dark iron frame, a wire guard, a glass globe and a ring handle on top: 1) unlit, the glass dark and empty; 2) lit, a small warm flame inside the glass (only the flame, no glow halo around the lantern). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-sled`** — Чарга (богино оосортой) · Хавсаргах: `00-887f95a4.png`
```text
A small traditional Mongolian children's wooden sled, long and low: two long runners curving up at the front, a flat seat of wooden slats on short posts, a short rope strap tied to the front. Weathered grey-brown wood with a little snow. The front of the sled points to the right. Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-bell`** — Ишигний зэс хонх (туузан утастай) · Хавсаргах: `00-887f95a4.png`
```text
A small copper bell for a goat kid: cup-shaped, slightly dented, with a clapper, hanging from a short loop of red ribbon cord. Worn, muted copper (#A8683E). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-horse`** — Модон морь (будсан): бүтэн, толгой, бие, савлуур · Хавсаргах: `00-887f95a4.png`
```text
4 images in one row with wide gaps, the same scale: a small hand-carved wooden rocking horse of light natural wood (#C99A5B), like the one in the attached sheet, simple chunky shapes that read at a small size, big eyes painted with soot, a long carved mane, a small red sun painted under its belly, facing right: 1) the whole horse on its rocker; 2) the head piece alone (head and neck, a clean flat cut and a wooden peg at the bottom of the neck); 3) the body piece alone (body with four legs, a round hole where the neck fits); 4) the rocker piece alone (the curved rocker base with four small holes for the legs). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark, bright paint.
```

**`it-horse-raw`** — Модон морь (будаагүй, Д3-т сийлэх үед): бүтэн, толгой, бие, савлуур · Хавсаргах: `it-horse`
```text
The same wooden rocking horse as the attached image (the same shapes and size) but freshly carved and unpainted: no soot eyes, no red sun, pale raw wood with knife marks. 4 images in one row with wide gaps: 1) the whole horse; 2) the head piece; 3) the body piece; 4) the rocker piece. Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark, paint.
```

**`it-rope`** — Хашааны хялгасан олс: сэмэрсэн үзүүртэй боодол, шулуун хэсэг, сэмэрсэн үзүүр · Хавсаргах: `00-887f95a4.png`
```text
3 images: 1) a loose round coil of thick twisted rope made of brown horse hair, seen from the side, with one end visibly frayed and unravelled; 2) a straight piece of the same rope, perfectly horizontal, running across the full width from the left edge to the right edge so it can tile seamlessly; 3) a short end of the same rope with a frayed, unravelled tip, horizontal, the clean cut end touching the left edge. Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-boot`** — Эсгий гутал: босоо, цасанд хагас булагдсан · Хавсаргах: `10-b550014b.png` + `00-887f95a4.png`
```text
2 images side by side, the same scale: a small child's Mongolian felt boot like the one in the first attached picture, made of cream-white felt with two thin dark red bands near the top, a soft rounded toe, worn: 1) standing upright, toe to the right; 2) lying on its side, half buried in a small mound of snow. Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat pale blue-grey #AEB7C4 background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-goat`** — Цагаан ишиг: зогсох, алхах 4, үсрэх, шинэ төрсөн хэвтэх, ганхаж босох, эсгийд ороосон, хаалганы доогуур шургалах · Хавсаргах: `02-82543769.png` + `00-887f95a4.png`
```text
Game sprite strip of the exact same white goat kid as in the first attached picture: fluffy white coat, small dark horns, big dark eyes, pink nose. Facing right (mirror the attached picture). 10 poses in two rows of five: 1) standing, wearing a small red ribbon tied as a neckerchief with a tiny copper bell; 2-5) a walk cycle, with the same neckerchief and bell; 6) a playful jump, all four hooves off the baseline; 7) newborn: lying curled up, damp and fluffy, legs folded, no horns, no neckerchief; 8) newborn standing up for the first time on wobbly, splayed legs, no horns, no neckerchief; 9) newborn wrapped in a small grey felt cloth, only the head showing; 10) crouching low to squeeze under a gate, with the neckerchief and bell. Strict side view, no perspective, the same scale, each row on one straight invisible baseline, wide gaps. Hand-painted storybook style matching the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours. Plain flat pale blue-grey #AEB7C4 background (or transparent). No floor, no shadow, no glow, no text.
Avoid: facing left, front view, a different goat, extra legs, realistic, 3D render, scenery, text.
```

**`it-small`** — Жижиг эд: чулуу 3, саваа, гэрэлтэй цог · Хавсаргах: `00-887f95a4.png`
```text
5 small objects in a row with wide gaps, the same scale: 1-3) three small throwable stones (round, flat, oval), grey-brown with a dusting of snow; 4) a straight wooden stick about as long as a child's arm; 5) a small ember from the world of the dead: a lump of coal with pale silver-white light inside its cracks (painted light, no halo). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-anchors`** — Бэхэлгээ: гадас, хадан цагираг, хадан дэгээ, дамар · Хавсаргах: `00-887f95a4.png`
```text
4 small iron and wood fixtures in a row with wide gaps, the same scale: 1) a wooden stake driven into a crack in a small rock, with a groove for a rope; 2) a hand-forged iron ring set into a small piece of rock; 3) a hand-forged iron hook set into a small piece of rock; 4) a small wooden pulley wheel hanging from an iron ring (for lifting a lantern by rope). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark.
```

**`it-secret`** — Нууц хэсгийн эд: шагай, хадагны өөдөс, чихэр, мөсөнд хөлдсөн бээлий, хос бээлий, модон аяга, урагдсан зургийн хагас · Хавсаргах: `00-887f95a4.png`
```text
7 small keepsakes in two rows with wide gaps, the same scale: 1) a sheep ankle bone (shagai), cream with brown stains; 2) a torn scrap of a faded blue khadag silk scarf; 3) a wrapped candy in faded, muted red paper twisted at both ends; 4) a child's small felt mitten frozen inside a clear block of ice; 5) a pair of small child's felt mittens tied together with a string; 6) a small worn wooden bowl for milk tea; 7) a torn half of a small painted picture with a ragged torn-paper edge (soft warm colours, no clear image). Single game object in the hand-painted storybook style of the attached sheet: soft gouache, fine charcoal texture, thin dark-brown outline, muted colours, soft front light. Strict side view, no perspective, the whole object visible with a margin, centered. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow, no text.
Avoid: perspective or three-quarter view, hands, people, extra objects, glow, cast shadow, realistic photo, 3D render, text, watermark, bright red.
```

**`pr-ger`** — Гэр: хаалга онгорхой гэрэлтэй / хаалттай харанхуй · Хавсаргах: `03-c03ae68b.png`
```text
2 images side by side, the same scale: a Mongolian ger (yurt) in winter, strict side view: round white felt walls tied with ropes, a muted orange-brown painted wooden door with ornaments, a thin stove pipe on the roof, snow on the roof edge, a flat base at the bottom: 1) the door slightly open with warm light inside (light painted in the door gap only, no halo); 2) the door closed, dark, no light, no smoke, lonely. Painted storybook style like the attached film frame: soft gouache, charcoal texture, muted colours. Plain flat off-white #F2EFEA background (or transparent). No people, no shadow, no text.
Avoid: perspective, fence, animals, people, smoke (the game adds it), glow halo, 3D, text.
```

**`pr-ghostger-w1`** — Гэрэлтэй гэр (үхэгсэд, мөнгөн гэрэл, хаалга хаалттай) · Хавсаргах: `pr-ger` + `12-6e9ba737.png`
```text
The same Mongolian ger as the first attached image, the same shape and size, in the world of the dead: whole and intact, the felt walls pale grey, the small window and the door gap glowing with soft silver-white light (painted, no halo), the door firmly shut, a thin line of pale smoke from the pipe, no snow, only cold greys, blue-greys and silver. Strict side view, flat base. Painted storybook style, soft gouache, charcoal texture. Plain flat dark grey #3A3D42 background (or transparent). No people, no text.
Avoid: warm light, orange, open door, people, glow halo, 3D, text.
```

**`pr-pen`** — Ямааны хашаа ба хаалга: эвдэрхий түгжээтэй хаалттай, онгорхой, олсоор сул уясан · Хавсаргах: `03-c03ae68b.png`, `06-09ec07b9.png`
```text
3 images in a row, the same scale: a section of an old Mongolian wooden goat pen fence (rough poles and rails, about as tall as a child's chest) with a small wooden gate, snow on the rails: 1) the gate closed, its wooden latch broken and hanging; 2) the gate swung open; 3) the gate closed and tied shut with one loose loop of horsehair rope, the rope end hanging down. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-wood`** — Хашааны шон (олс ороосон / олс унжсан), цастай мөчир, нам мод · Хавсаргах: `00-887f95a4.png`
```text
4 images in a row, the same scale: 1) a weathered wooden fence post with a coil of horsehair rope wound around its top; 2) the same post with the rope tied at the top and hanging straight down to the ground; 3) a long snowy branch growing sideways from the short stump of a small tree trunk, reaching to the right, heavy with snow; 4) a low, wind-bent larch whose trunk bends almost horizontally about knee-height above the ground (a child could crawl under it), snow on top. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-snow`** — Цас: цасан хана, сул цасан хана, сул хунгар, бичих цасан хана (Д1), гүн цасны овоо · Хавсаргах: `10-b550014b.png` (цасны хэв маяг)
```text
5 shapes of snow in two rows, the same scale: 1) a solid wall of packed snow with a flat top, about twice a child's height, straight sides with wind-carved texture; 2) a narrow, tall pile of loose snow with cracks, about to collapse; 3) a low loose snowdrift with a cracked crust; 4) a long, low snow bank with a smooth flat face, wide like a wall to write on; 5) a soft, wide, low mound of deep powder snow. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat dark grey #3A3D42 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-stones`** — Чулуу: хамгаалах хад, харах хад, өндөр хад, усан дахь хар хад, суудлын чулуу, хавтгай чулуу B 84×30, чулууны овоо · Хавсаргах: `00-887f95a4.png`
```text
7 rocks and stones in two rows, the same scale, grey-brown rock with a little snow on top: 1) a small rounded boulder; 2) a flat-topped rock block, wider than tall; 3) a tall narrow rock with a flat top; 4) a low dark rock with a flat top; 5) a flat bench stone a child could sit on; 6) a flat stone slab about three times as wide as it is thick, with a thick snow cap on top; 7) a small heap of fist-sized stones. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-bush`** — Үхсэн бут: энгийн, улаан утас торсон (w1), хонх мөсөнд хөлдсөн (w0), хонх унжсан (w1) · Хавсаргах: `it-bell` + `00-887f95a4.png`
```text
4 images in a row, the same scale: a small dead, leafless steppe bush (caragana) with thin twisted twigs: 1) the bare bush, grey-brown with a little snow; 2) the same bush in the world of the dead (black twigs) with a thin red thread caught and fluttering on one twig; 3) the bush grey-brown with snow, and the attached small copper bell frozen inside a lump of ice on a low twig; 4) the bush in the world of the dead (black twigs) with the bell, pale silver-grey, hanging free from a twig on a red cord. Only the thread and cord are red. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat pale blue-grey #AEB7C4 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-marks`** — Гарцын 5 тэмдэг: хайлаас, морины гавал, уяа (хугархай), овоолсон чулуу, тэрэгний дугуй · Хавсаргах: `00-887f95a4.png`
```text
5 landmark objects in a row, the same scale, each on a flat base with a little snow: 1) a lone elm tree, bare and wind-shaped, about twice a child's height; 2) a horse skull lying on a small mound of snow; 3) an old wooden hitching post (two posts with a crossbar), one end broken; 4) a small cairn of piled stones; 5) an old wooden cart wheel leaning, half buried in snow. Each must be easy to tell apart and to name. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-river`** — Гол: мөсөн дээрх зэгс, мөсөн тавиур, мөсөн хэлтэрхий 40×18 · Хавсаргах: `00-887f95a4.png`
```text
3 objects in a row, the same scale: 1) a clump of frozen reeds standing up out of a flat sheet of ice, a little snow; 2) a river-bank ice shelf: a ledge of stacked broken ice slabs at the water's edge; 3) a small flat slab of broken river ice about twice as wide as it is thick, translucent pale blue-white with cracks, snow on top. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat dark grey #3A3D42 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-icework`** — Мөс: мөсөн хөшиг (бүтэн, нурсан), мөсөн хаалга (хаалттай, нээлттэй), мөсөн хүрхрээ · Хавсаргах: `00-887f95a4.png`
```text
5 ice objects in a row, the same scale: 1) a tall curtain of thick icicles hanging from a rock lip down to the ground, blocking a ravine mouth, about three times a child's height; 2) the same curtain collapsed into a heap of broken ice; 3) a narrow gate of solid blue-white ice between two rock posts, closed; 4) the same gate open, the ice shattered low; 5) a tall frozen waterfall, a column of rippled ice pouring over a rock edge, about four times a child's height. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat dark grey #3A3D42 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-old`** — Хуучин юм: эмээл, эвдэрсэн гүүр, хуучин авдар 40×40 · Хавсаргах: `00-887f95a4.png`
```text
3 old objects in a row, the same scale: 1) an old Mongolian wooden saddle lying on the ground facing up, worn leather and wood; 2) the end of a broken wooden plank bridge, splintered planks and a rope rail, snow on top; 3) an old square wooden chest with iron corners, a little snow on the lid. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-overhang`** — Хадан саравч (нурангиас нуугдах) · Хавсаргах: `00-887f95a4.png`
```text
A rock overhang shelter: a heavy slab of mountain rock jutting out over a hollow deep enough for two children to shelter in, snow piled on top, the hollow dark, a flat base. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-ruinwall`** — Нурсан чулуун хашаа (хуучин өвөлжөө) · Хавсаргах: `03-c03ae68b.png`
```text
A ruined stone livestock enclosure of an old abandoned winter camp: a long, low wall of piled flat stones, broken and collapsed in places, a gap where a gate once was, snow in the gaps, empty and lonely, a flat base, the wall reaching across the whole width. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-deadtree`** — Хуурай мод (тэмдэг), бургасны хожуул · Хавсаргах: `00-887f95a4.png`
```text
2 images in a row, the same scale: 1) a small dry dead tree, bare, about one and a half times a child's height, crooked branches; 2) a low willow stump with a few thin shoots, snow on top. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-windwheel`** — Салхин хүрд: дугуй (4 далбаа, 4 тэмдэг), шон · Хавсаргах: `fx-signs` + `00-887f95a4.png`
```text
2 images: 1) a wooden wind wheel seen face-on (the only face-on object): four wide wooden vanes in a cross around a hub, each vane carved with one of the four symbols in the first attached image (sun, moon, fire, water), weathered wood, frost; 2) the short wooden post it turns on, side view, flat base. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-sockets`** — 7A-ийн 5 тавиур: дугуй, хавтгай, ан цавтай, шовх, нүхтэй · Хавсаргах: `00-887f95a4.png`
```text
5 small stone plinths in a row, the same scale, each about knee-high, grey stone with frost, each with a different, clearly readable top shape: 1) a round dome top; 2) a flat top; 3) a top split by a deep crack; 4) a pointed top; 5) a top with a round hole through it. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-flag`** — Туг (хийморь) 2 кадр, цохилтын тэмдэгт чулуу · Хавсаргах: `00-887f95a4.png`
```text
3 images in a row, the same scale: 1) a tall wooden pole with a narrow Mongolian prayer banner (a khiimori flag with a simple horse figure printed on it, faded blue and white cloth) fluttering to the right; 2) the same banner fluttering the other way (second animation frame); 3) a small flat marker stone with a simple carved horse sign on top. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat off-white #F2EFEA background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark, colourful prayer flags.
```

**`pr-goat-adult`** — Эх ямаа: хэвтээ, зогсоо · Хавсаргах: `02-82543769.png` + `00-887f95a4.png`
```text
2 images in a row, the same scale: an adult Mongolian mother goat, white with grey patches, shaggy coat, small horns, facing right: 1) lying down resting, legs folded; 2) standing. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, muted winter colours, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat pale blue-grey #AEB7C4 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark, baby goat, red scarf.
```

**`pr-ovoo-w0`** — Овоо, амьд (хөх хадагтай) · Хавсаргах: `12-6e9ba737.png`, `03-c03ae68b.png`
```text
A Mongolian ovoo, a sacred stone cairn on a mountain pass at night: a cone of piled grey stones about twice as tall as a child, a bundle of dry wooden poles rising from the top with many faded blue khadag scarves (#467DCD) tied on and fluttering, a few white stones, snow on the stones, moonlit blue-grey light. Strict side view, the whole cairn visible with a margin, a flat base at the bottom. Painted storybook style like the attached film frames: soft gouache, charcoal texture, muted colours. Plain flat off-white #F2EFEA background (or transparent). No people, no shadow, no text.
Avoid: perspective, prayer flags in many colours, temple, people, glow halo, realistic photo, 3D, text.
```

**`pr-ovoo-w1`** — Овоо, үхэгсэд (цагаан чулуу) · Хавсаргах: `pr-ovoo-w0`
```text
The same ovoo as the attached image, with the same shape and size, in the world of the dead: pale white-grey stones, dry black poles without scarves, a faint silver-white light between the stones painted as pale tones (no glow halo), no snow, only greys and blue-greys. Strict side view, a flat base at the bottom. Painted storybook style, soft gouache, charcoal texture. Plain flat pale blue-grey #AEB7C4 background (or transparent). No text.
Avoid: warm colours, blue scarves, a different shape, people, glow halo, 3D, text.
```

**`pr-bones-w1`** — Яс (үхэгсэд): нурдаг ясан тавцан, ясан багана, ясан ам (шат), далд ясан чулуу · Хавсаргах: `00-887f95a4.png`
```text
4 objects made of pale old animal bones, the same scale, pale grey-white bone with dark cracks, no gore: 1) a narrow platform of lashed long bones about one child-width wide, cracked (it crumbles); 2) a pillar of stacked bones and skulls about twice a child's height with a flat top; 3) two big steps made of bones, like ribs and a jaw (a 'bone mouth'); 4) a small flat bone stepping stone. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, only black, cold greys, blue-greys and pale highlights (the world of the dead), no warm colour, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat dark grey #3A3D42 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark, blood.
```

**`pr-w1-a`** — Үхэгсэд: хар мөсөн соёо, хар мөсөн нум, хаалттай замын хар хана, нам хонгил · Хавсаргах: `00-887f95a4.png`
```text
4 objects in the world of the dead, the same scale: 1) a sharp fang of glossy black ice hanging down from above, about a child's height; 2) a low arch of black ice that a child must duck under; 3) a dead-end marker: a black wall rising from cracked, broken ground, jagged and clearly impassable; 4) a low tunnel of dark rock and bone, wide, with a ceiling just above a crouching child. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, only black, cold greys, blue-greys and pale highlights (the world of the dead), no warm colour, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat pale blue-grey #AEB7C4 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`pr-w1-b`** — Үхэгсэд: хүрдэн чулуу (сийлсэн цагирагтай), одот хавтгай, багана P, хөвөгч чулуу · Хавсаргах: `00-887f95a4.png`
```text
4 objects in the world of the dead, the same scale: 1) a flat round drum-like stone carved with concentric rings on its top and side; 2) a flat stone slab carved with a pattern of small star-shaped holes, tilted up toward the sky; 3) a tall stone pillar with a flat blank top, about twice a child's height; 4) a flat stone floating in the air with a few crumbs falling from it. Game props in the painted storybook style of the attached sheet and film frames: soft gouache, fine charcoal texture, only black, cold greys, blue-greys and pale highlights (the world of the dead), no warm colour, soft light. Strict side view, no perspective, each object whole with a margin, in a row (or two rows) with wide gaps, the same scale. Plain flat dark grey #3A3D42 background (or transparent). No shadow, no glow halo, no text, no people.
Avoid: perspective, three-quarter view, people, extra objects, glow halo, cast shadow, realistic photo, 3D render, text, watermark.
```

**`fx-seam`** — Хуваагдах заадас (алтан гэрлийн босоо шугам) · Хавсаргах: `12-6e9ba737.png`
```text
A vertical seam of light for a game effect, tall and narrow (1:4), like the glowing line in the middle of the attached film frame: a thin glowing crack of warm golden light running from the top edge to the bottom edge, a white-hot thin core, soft gold edges, tiny sparks, faint concentric ring arcs like sound waves on both sides, torn paper fibres along the crack. Pure black background (it is used with additive blending). Side view, flat.
Avoid: people, landscape, other colours, text, frame.
```

**`fx-windhorse`** — Салхины цагаан морь: том морь, унага (2A, 6A анхааруулга) · Хавсаргах: `07-504a72d4.png`
```text
2 images in a row, the same scale, strict side view facing right: horses made of blowing white snow and wind, translucent and painterly, their manes and tails dissolving into snow streaks, galloping: 1) a big full-grown horse, long and stretched; 2) a small young foal. Plain flat dark grey #3A3D42 background.
Avoid: solid body, brown horse, saddle, rider, glow halo, 3D, text.
```

**`fx-decals`** — Ул мөр: хүүхдийн гутлын мөр, ишигний туурай, чонын савар, одон хагарал, мөсний нүх, дүүгийн нарны тэмдэг · Хавсаргах: `00-887f95a4.png`
```text
6 small marks in a row with wide gaps, ink-wash style, flattened as if seen from slightly above on a snow or ice surface: 1) a short trail of small child's boot prints; 2) a short trail of tiny goat-kid hoof prints; 3) a short trail of big wolf paw prints; 4) a white star-shaped crack in ice; 5) the jagged edge of an open hole in ice with dark water; 6) a small child's drawing of a sun with a little ribbon bow, as if drawn in snow with a finger. Plain flat mid-grey #8A8A8A background.
Avoid: colour, feet, animals, people, perspective scene, text.
```

**`fx-signs`** — 4 тэмдэг: нар, сар, гал, ус (салхин хүрд, багана P) · Хавсаргах: `00-887f95a4.png`
```text
4 simple symbols carved into grey stone in a row, each in a round carved frame, bold and readable at a small size: 1) sun; 2) crescent moon; 3) fire (a flame); 4) water (three wavy lines). Front view of the carved faces. Plain flat pale blue-grey #AEB7C4 background.
Avoid: letters, numbers, colour, perspective, text.
```

**`fx-avalanche`** — Нурангийн цасан үүл · Хавсаргах: `07-504a72d4.png`
```text
A rolling avalanche cloud for a side-scrolling game, strict side view: a huge billowing wall of powder snow moving to the right, white and pale blue-grey, chunks of snow and ice at the front edge, soft gouache texture in a painted storybook style. Plain flat dark grey #3A3D42 background.
Avoid: mountains, trees, people, sky, perspective, text.
```

**`fx-memframe`** — Дурсамжийн зөөлөн хүрээ · Хавсаргах: `04-43c3593e.png` (дулаан өнгө)
```text
A soft memory frame overlay, 16:9: warm cream paper edges with a gentle torn-paper border and soft warm light leaks in the corners; the whole centre (about 80% of the image) is pure white (it is used with multiply). Painted texture, paper grain, flat, no perspective.
Avoid: people, objects, text, dark heavy edges, black.
```

**`fx-frost`** — Хүйтний хярууны хээ (дэлгэцийн ирмэг) · Хавсаргах: —
```text
A frost border overlay, 16:9: delicate white frost crystals growing in from all four edges and corners, the whole centre (about 70%) empty and pure black (it is used with screen blending). Flat, painterly.
Avoid: colour, objects, text.
```

**`fx-tear`** — Урагдсан цаасан ирмэгийн маск · Хавсаргах: —
```text
A mask image: the left half pure black, the right half pure white, divided by an irregular vertical torn-paper edge with small fibres. Square, flat, no perspective.
Avoid: grey areas, texture inside the halves, text.
```

**`ui-icons`** — Бичиггүй тэмдэг: гар, олс, чулуу, дэнлүү, суудал, хадаг (ахын ертөнц), тууз (дүүгийн ертөнц), од, ◎ · Хавсаргах: `00-887f95a4.png`
```text
9 simple game icons in a 3×3 grid, painted storybook style (soft gouache, fine charcoal outline), each a single object, readable at 48 px, muted colours: 1) an open child's mitten hand; 2) a coil of rope; 3) a small stone; 4) a kerosene lantern; 5) a low seat stone; 6) a folded, flowing blue khadag scarf; 7) a red ribbon bow; 8) a five-pointed star outline; 9) a sound-wave symbol of concentric rings. Plain flat off-white #F2EFEA background.
Avoid: text, letters, numbers, frames, perspective, 3D.
```

### D. Бүлгийн карт ба нууц дурсамжийн зураг

**`card-ch1`** — Бүлгийн төгсгөлийн бичиггүй карт · Хавсаргах: `11-3c7ad1a4.png`, `12-6e9ba737.png`, `pr-ovoo-w0`
```text
Painted storybook illustration in the style of the attached film frames (soft gouache, charcoal texture, paper grain), 16:9, a wordless chapter-end card: a high snowy mountain pass at dusk (blue hour), an ovoo with blue khadag scarves fluttering in the wind in the middle distance, a raven flying across the wide sky with a small red ribbon in its beak (the only red in the picture), quiet and melancholic. No people, no text.
Avoid: text, letters, people, bright colours, sunshine, 3D render.
```

Нууц 5 зурагт хавсаргах: `04-43c3593e.png`, `11-3c7ad1a4.png` (хэв маяг), `01-982f6dd4.png` (амьд дүү).

**`mem1`** — Н1 «Шагай» (намар)
```text
Painted storybook illustration in the exact style of the first two attached film frames: soft gouache with charcoal texture, warm cinematic light, paper grain, 16:9. A happy memory of a Mongolian brother (about 12; black hair, grey-brown newsboy cap, knee-length grey-brown deel with a dark red sash, dark brown felt boots) and his little sister (about 7; dark brown-black bob with bangs, a big red bow with long tails, a cream felt dress, grey-beige felt boots, like the third attached picture), drawn like the children in the film frames. Autumn on the golden steppe, the family ger behind them: the two sit on a felt mat flicking sheep ankle bones (shagai); the sister secretly nudges a bone with her finger to cheat, and the brother pretends not to notice, hiding a smile. Composition for a picture that will be torn in two: the brother in the left half, the sister in the right half, the scattered ankle bones on the felt mat exactly on the vertical centre line; each half must read on its own. Eye level. Soft, warm and slightly hazy like a memory. No text or letters anywhere.
Avoid: text, letters, modern objects, Chinese or Japanese elements, paper lanterns, adult faces, a white-haired girl, gloomy mood, harsh black outlines, 3D render.
```

**`mem2`** — Н2 «Цагаан сар» (өвлийн сүүл)
```text
Painted storybook illustration in the exact style of the first two attached film frames: soft gouache with charcoal texture, warm cinematic light, paper grain, 16:9. A happy memory of a Mongolian brother (about 12; black hair, grey-brown newsboy cap, knee-length grey-brown deel with a dark red sash, dark brown felt boots) and his little sister (about 7; dark brown-black bob with bangs, a big red bow with long tails, a cream felt dress, grey-beige felt boots, like the third attached picture), drawn like the children in the film frames. A Lunar New Year (Tsagaan Sar) morning inside the ger in late winter: the sister in a new festive deel greets her brother in the traditional way, her forearms resting under his forearms; a low table with stacked festive biscuits (ul boov) stands nearby. Composition for a picture that will be torn in two: the brother in the left half, the sister in the right half, their joined arms in the greeting exactly on the vertical centre line; each half must read on its own. Eye level. Soft, warm and slightly hazy like a memory. No text or letters anywhere.
Avoid: text, letters, modern objects, Chinese or Japanese elements, paper lanterns, adult faces, a white-haired girl, gloomy mood, harsh black outlines, 3D render.
```

**`mem3`** — Н3 «Мөсөн дээр» (өвөл)
```text
Painted storybook illustration in the exact style of the first two attached film frames: soft gouache with charcoal texture, warm cinematic light, paper grain, 16:9. A happy memory of a Mongolian brother (about 12; black hair, grey-brown newsboy cap, knee-length grey-brown deel with a dark red sash, dark brown felt boots) and his little sister (about 7; dark brown-black bob with bangs, a big red bow with long tails, a cream felt dress, grey-beige felt boots, like the third attached picture), drawn like the children in the film frames. A bright winter day on a frozen river: the brother holds his sister's hands and spins her around on the ice, both laughing, her ribbon flying. Composition for a picture that will be torn in two: the brother in the left half, the sister in the right half, their joined hands exactly on the vertical centre line; each half must read on its own. Eye level. Soft, warm and slightly hazy like a memory. No text or letters anywhere.
Avoid: text, letters, modern objects, Chinese or Japanese elements, paper lanterns, adult faces, a white-haired girl, gloomy mood, harsh black outlines, 3D render.
```

**`mem4`** — Н4 «Долоон бурхан» (зун, ногоон)
```text
Painted storybook illustration in the exact style of the first two attached film frames: soft gouache with charcoal texture, warm cinematic light, paper grain, 16:9. A happy memory of a Mongolian brother (about 12; black hair, grey-brown newsboy cap, knee-length grey-brown deel with a dark red sash, dark brown felt boots) and his little sister (about 7; dark brown-black bob with bangs, a big red bow with long tails, a cream felt dress, grey-beige felt boots, like the third attached picture), drawn like the children in the film frames. A warm summer night on the green steppe: the two lie on a felt mat in the grass; the brother points up at the seven stars of the Big Dipper and the Pole Star for his sister, who follows his finger. Composition for a picture that will be torn in two: the brother in the left half, the sister in the right half, his pointing arm and the seven stars above it exactly on the vertical centre line; each half must read on its own. Eye level. Soft, warm and slightly hazy like a memory. No text or letters anywhere.
Avoid: text, letters, modern objects, Chinese or Japanese elements, paper lanterns, adult faces, a white-haired girl, gloomy mood, harsh black outlines, 3D render.
```

**`mem5`** — Н5 «Халуурсан шөнө» (хавар)
```text
Painted storybook illustration in the exact style of the first two attached film frames: soft gouache with charcoal texture, warm cinematic light, paper grain, 16:9. A happy memory of a Mongolian brother (about 12; black hair, grey-brown newsboy cap, knee-length grey-brown deel with a dark red sash, dark brown felt boots) and his little sister (about 7; dark brown-black bob with bangs, a big red bow with long tails, a cream felt dress, grey-beige felt boots, like the third attached picture), drawn like the children in the film frames. A spring night inside the ger, the door slightly open to a mild night: the sister lies sick with fever under a deel used as a blanket; the brother sits awake beside her, holding out a small wooden bowl of milk tea. Composition for a picture that will be torn in two: the brother in the left half, the sister in the right half, the wooden bowl in his hands exactly on the vertical centre line; each half must read on its own. Eye level. Soft, warm and slightly hazy like a memory. No text or letters anywhere.
Avoid: text, letters, modern objects, Chinese or Japanese elements, paper lanterns, adult faces, a white-haired girl, gloomy mood, harsh black outlines, 3D render.
```

## 4. Боловсруулалт (баг хийнэ)

**Дүрийн кадр (A, it-goat, s-lighthorse)**
1. Дэвсгэр арилгах (remove.bg, Photopea эсвэл rembg) → PNG alpha. Ирмэгийн 1 px саарал/улаан хүрээг арилгана. Хар ба цайвар дэвсгэр дээр шалгана.
2. Мөрийг зайгаар нь кадр болгоно. Туслах юмсыг баллана: олс, саарал блок, жижиг чулуу. Сандал, гадас, хар сүүдэр чаргыг үлдээнэ.
3. Масштаб: 1 u = 4 px. Ах зогсоход 168 px, дүү 132 px. Бөхийсөн, мөлхөж буй кадрыг толгойн хэмжээгээр тааруулна. 2× эхийг (8 px/u) хадгална.
4. Байрлал: хөл кадрын доод ирмэгт, хэвтээ төв = биеийн тэнхлэг (ташаа). Хөвөх, нисэх кадрт суурийн шугамыг хадгална.
5. Цэг (anchor) кадр бүрт: `hand` (чулуу, морины хэсэг, дэнлүү), `back` (нуруун дээрх морь §0 З14–§5, чарга §2–§5), `grip` (олсны тэнхлэг), `flame` (дэнлүүний туяа). Код эд зүйлийг эдгээр цэгт зурна.
6. Хамтын кадрыг (`bs-`) нэг sprite болгож, 2 дүрийн хөлийн цэгийг тэмдэглэнэ (жишээ: `bs-tug` сандал, `bs-sled` чарга).
7. Атлас `chars2.png` (≤2048×2048, шаардвал 2 хуудас) → `js/sprites.js`-ийн хүснэгтэд кадр + anchor.
8. `sa-base`: засварласан кадрыг хуучинтай нь давхарлаж пиксел тааруулна. Хуваагдах агшинд хоёрыг уусгана.

**Multiply давхарга (far, near, ground, fg, t-rock, t-ice)**
1. Grayscale. Levels: хамгийн цайвар → яг #FFFFFF. Хамгийн бараан: far #8C8C8C, near #1A1A1A, ground #0E0E0E, fg #000.
2. Залгаа: хагас өргөнөөр шилжүүлж (offset), заагийг clone/inpaint. 2 хувийг зэрэгцүүлж шалгана.
3. Газрын шугамыг тогтсон мөрөнд: far 640/768, near 598/768, ground 130/443 (1152 өргөн).
4. Үхэгсдийн near/ground-ийг амьдынх дээр 50%-аар давхарлаж хэлбэр таарсныг шалгана.
5. JPEG q85, ≤150 KB. Орчин бүрийн `fog`, `sil`, газрын суурь өнгийг style-guide-ийн хүснэгтээс.

**Тэнгэр, дэвсгэр, өнгөт tile (sky, e7, e7b, e8, t-water, t-lip, t-snowcap)**
1. Тэнгэр, дэвсгэр: 16:9 → 1536×864, тэнгэрийг бага зэрэг blur. `e7b`-г `e7` дээр давхарлаж байрлал ижил эсэхийг шалгана. JPEG q85, ≤150 KB.
2. `t-lip`, `t-snowcap`: дэвсгэр арилгаж 512×64 PNG, хэвтээ залгаа. Код хадан блокийн дээд ирмэгт зурна (`grab:true` → `t-lip`).

**Эд зүйл, prop, FX, UI**
1. Дэвсгэр арилгах → хуудсыг тус тусад нь хайчлах → trim → 1 u = 4 px (2× эх).
2. Суурийн төвийг pivot. `items.png`, `props.png` атлас.
3. Туяаг кодоор (дэнлүү, цог, гэрэл морь, гэрэлтэй гэр, сүнсний хонх). w1 хувилбаргүй prop-ыг код хүйтэн өнгөөр будна (desaturate + #6C7684 multiply).
4. `it-rope` шулуун хэсгийг 256×24 залгаатай болгоно; код 2 цэгийн хооронд зурж, үзүүрт сэмэрсэн хэсгийг тавина.
5. `pr-windwheel` дугуйг код эргүүлнэ (90°). `pr-flag` 2 кадрыг 2.4 сек-ийн цохилтод солино.
6. `fx-seam`, `fx-frost`: хар дэвсгэртэй хэвээр, `lighter`/`screen` blend. `fx-memframe`: multiply. `fx-decals`: дэвсгэр арилгана.
7. `ui-icons`: 128×128 PNG, UI-д 48 px хүртэл жижигрүүлнэ.

**Бүлгийн карт ба дурсамжийн зураг (D)**
1. 1672×941 JPEG q85, ≤300 KB.
2. `fx-tear` маскаар голоор нь 2 хувааж `memN-a.png` (зүүн, ахын хэсэг), `memN-b.png` (баруун, дүүгийн хэсэг). Нийлүүлэхэд `memN.jpg` бүтэн.

**Нэр ба хэмжээ:** бүгд `assets/ch1/` дотор. Нэг хэсэг ачаалахад ≤1.5 MB (sections §3: одоогийн + дараагийн орчин л).

## Шийдэх

- **«Шийдэх: З8-д ах малгайгаа дүүд өмсгөвөл (sections, сонголттой) З9–З10-ын кадрууд (`bs-sled` 1, 3; `b-sled` 5; `sa-play` 8) малгайтай/малгайгүй 2 хувилбартай болно (+4 кадр, нийтэд тооцоогүй). Малгайны оронд бээлийгээ өгөх үү?»** Санал: бээлий. Тэгвэл `bs-cap` prompt-ийн «cap»-ийг «mittens» болгоход л болно.
- **«Шийдэх: P2 оньсогоны хэрэгслийг (тавиур, салхин хүрд, мөсөн хаалга, яс, хүрдэн чулуу, хонгил г.м.) эхлээд вектороор хийж, будсан зургийг дараа нь солих уу?»** Санал: тийм. Ингэвэл эхний ажил P1-д төвлөрнө.
- **«Шийдэх: Д1-д цасан ханан дээр бичихийг ардаас харсан кадраар хийх үү?»** Sheet-д дүүгийн бүтэн ардаас харсан зураг байхгүй тул алдаа гарч болно. Өөр хувилбар: хана дүрийн баруун талд, хажуугаас бичнэ (level designer-тэй тохирох).
