# Власні знімки

Набір згенерованих фотографій замість стокових. Лежить тут, звідси його бере
[`ui/kit.html`](../ui/kit.html).

**Склад набору не вигадувався наново.** Його задала колонка «Фото» в
[`ui/inventory.md`](../ui/inventory.md) — там при суцільному читанні 42
вайрфреймів позначено, якому компонентові потрібне місце під знімок:

| Компонент із інвентаря | Що йому треба | Звідки бере |
|---|---|---|
| **Картка оселі** — «так, один прямокутник із підписом» | інтер'єр, 4:3 | `room-*.jpg` |
| **Місце для фото** (`p.photo`, `div.photo`), 11 екранів — «так, це він і є» | інтер'єр | `room-*.jpg` |
| **Картка-блок** — «іноді, коли блок про господиню або про докази» | кадр оселі 3:2 і портрет | `room-*.jpg`, `person-*.jpg` |
| **Картка матеріалу й місця** — «частково: у Журналі один матеріал із трьох» | інтер'єр або портрет за темою | обидва |
| **Скелетон-картка** — «місце під знімок лишається на місці» | нічого: там верба | — |
| **Порожній стан** — «сюди стане перший знімок» | нічого: на те він і порожній | — |

Звідси два роди знімків і більше жодного:

- **8 інтер'єрів** — `room-<місцевість>-<кімната>.jpg`, кадр 4:3.
- **6 портретів** — `person-<ім'я>.jpg`, кадр 1:1.

Правило розставляння просте й не має винятків: **картка оселі — інтер'єр,
портрет — людина**. Людина ніколи не стає в кадр оселі, оселя ніколи не стає
в кружок портрета. Це не смак, а [`DESIGN.md`](../DESIGN.md) §Form: «Людина
ніколи не подається в тій самій формі, що оселя» — 4:3 у стрічці, 3:2 в
кабінеті, 1:1 колом 64 px для людини.

---

## Колорит

Один на весь набір. Температуру підібрано під палітру `DESIGN.md`, а не під
смак кадру.

Сім поверхонь системи стоять у світлості 81–100% і всі з зеленим ухилом:
туман `#F8FAF7`, папір `#FFFFFF`, верба `#E6EEE4`, трава `#DCEBDA`, лінія
`#CBD5C8`. Насичених кольорів п'ять, і єдиний теплий серед них — дуб
`#6B4A2F` з корою `#F0E8E0`. Тому знімок, який ляже на цей екран:

- **денне світло з вікна, ≈5400 K** — нейтральне, ледь холодне. Золотої
  години немає: Creative North Star напрямку зветься «Світло у вікні», і це
  вікно, а не захід сонця;
- **низька насиченість, м'який контраст.** Палітра низькохроматична, і
  соковите фото поруч із нею виглядає вирізкою з іншого продукту;
- **світла майже білі** (`#F8FAF7`), **тіні підняті й зелено-сірі, не сині**,
  найтемніший тон кадру ≈ `#14201A` — те саме чорнило, яким набрано текст;
- **тепло в кадрі робить лише дерево й небілена тканина** — дуб і кора. Усе
  інше лишається в приглушених зеленях і нейтральних сірих;
- **ніякого orange-and-teal, HDR, віньєтки, боке-кульок і світіння.**

Тепло в цьому продукті робить кадр і імена, а не палітра — так записано в
`DESIGN.md`. Звідси й межа: фотографія має право бути теплою рівно настільки,
наскільки тепле денне світло й голе дерево, і ні на крок далі.

---

## Як згенеровано

**Gemini API, модель `gemini-2.5-flash-image` (Nano Banana).**
Кадр просять у самого API — `generationConfig.imageConfig.aspectRatio`:
`4:3` для кімнат, `1:1` для портретів. Нічого не дорізається руками.

```
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent
x-goog-api-key: $GEMINI_API_KEY

{"contents":[{"parts":[{"text": "<промпт>"}]}],
 "generationConfig":{"responseModalities":["IMAGE"],
                     "imageConfig":{"aspectRatio":"4:3"}}}
```

Промпт і склад набору лежать у [`generate.py`](./generate.py) поруч — він
читає `GEMINI_API_KEY` із середовища й кладе файли сюди ж:

Ключ він шукає у двох місцях: спершу в середовищі, далі — у файлі
`visuals/.key` одним рядком. Файл у `.gitignore`, тож ключ не лишається ні в
репозиторії, ні в історії оболонки:

```sh
python3 -I visuals/generate.py                      # увесь набір
python3 -I visuals/generate.py --only person-oksana # перезняти один кадр
```

Разово можна й через середовище — `GEMINI_API_KEY=… python3 -I visuals/generate.py`.

Готові файли він не чіпає: щоб перезняти кадр, його спершу видаляють.

**Якщо кадри робляться деінде** — генератором, у якого немає API тут, — набір
складається в цю саму теку під тими самими іменами, а скрипт перевіряє, що
вийшло:

```sh
python3 -I visuals/generate.py --check
```

Він скаже, яких файлів бракує і де кадр не той: портрет, покладений у слот
кімнати, видно одразу, бо 4:3 і 1:1 не плутаються. Поки файлів немає, кіт
не ламається — на місці знімка стоїть підписаний прямокутник із тим самим
текстом, що й `alt`.

Промпт збирається з чотирьох блоків у такому порядку:
**рід кадру → що саме на ньому → стиль → заборонене.** Стиль і заборонене
однакові для всіх; міняється тільки другий блок. Щоб наступне фото вийшло в
тому самому наборі, беруться блоки нижче дослівно — їх не переказують
своїми словами.

### Блок 1 — рід кадру: інтер'єр

```text
SUBJECT: the interior of one room in a modest rural house in a Ukrainian
village. Plain whitewashed or lime-painted walls, wooden floorboards or
simple painted boards, low ceiling, a real window with a daylight view of a
garden or trees. Simple old wooden furniture, nothing designer, nothing from
a hotel or a showroom.
The room is clean and tidy — but it is plainly, visibly inhabited: a book
left open, a blanket folded over the chair-back but not squared off, mugs on
the table, slippers by the bed, a plant on the sill, a towel on a hook. Lived
in, not staged; tidy, not sterile. Warm and quiet, never luxurious.
Empty of people and empty of pets.
```

### Блок 1 — рід кадру: портрет

```text
SUBJECT: a candid lifestyle portrait of one person, photographed in the same
soft daylight — half-length or head-and-shoulders, the person turned slightly
towards the camera and looking into the lens, relaxed, calm, with an easy
unforced half-smile. Everyday clothes in muted natural colours: linen, wool,
plain cotton, a simple knitted cardigan or shirt. No make-up beyond nothing,
no jewellery beyond a plain ring.
Background: an ordinary, uncluttered outdoor or indoor setting thrown gently
out of focus — a whitewashed wall, a doorway, a hedge, a garden — reading as
soft muted green and grey, with no readable detail competing with the face.
The head is centred in the square frame with generous room around it, so the
picture survives being cropped to a circle.
```

Останнє речення — технічна вимога, а не настрій: портрет показується кружком
64 px, і обличчя, зсунуте до краю, після обрізання втрачає половину.

### Блок 3 — стиль. Однаковий для всіх чотирнадцяти кадрів

```text
PHOTOGRAPHIC STYLE (identical for every frame in this set, never vary it):
Natural available daylight falling through a window — soft, diffused,
bright-overcast rather than direct sun. Colour temperature neutral and very
slightly cool, about 5400 K. No golden hour, no amber or sepia cast, no
orange-and-teal grading, no coloured gels.
Low saturation, gentle contrast, flat-ish tonal curve. Highlights soft and
almost white (#F8FAF7), never blown out. Shadows open and lifted, green-grey
rather than blue, never crushed; the darkest tone in the frame is about
#14201A. Mid-greens are muted and desaturated (#DCEBDA to #2E6B45).
The only warm note anywhere in the frame is bare wood (#6B4A2F) and
unbleached linen (#F0E8E0) — everything else stays in muted greens and
neutral greys.
Shot on a 35 mm full-frame camera, 35 mm lens at f/4, ISO 200, held at eye
level, straight-on, horizon level, no tilt, no dutch angle. Depth of field
deep enough that the whole space reads. Fine natural film grain.
Quiet documentary photography: unstyled, unposed, honest. No HDR, no
vignette, no lens flare, no bokeh balls, no glow, no bloom.
```

Шістнадцяткові коди стоять у промпті навмисно: модель читає їх як цільові
тони й тримає набір в одному колориті надійніше, ніж від слів «мутований
зелений».

### Блок 4 — заборонене

Спільне для всіх:

```text
DO NOT INCLUDE: any text, lettering, captions, signage, watermark, logo or
brand mark. No borders or frames. No collage or split frame. No illustration,
painting, 3D render or CGI look — this is a photograph. No plastic or waxy
surfaces. No fisheye or wide-angle distortion. No heavy post-processing.
```

Додатково для інтер'єрів:

```text
ALSO AVOID: people, hands, pets. Mess, clutter, dirt, peeling damage or
abandonment. Hotel-room or Airbnb-showroom styling, matching cushion sets,
scented-candle arrangements, fairy lights, neon. Open fire or lit flames.
Modern glossy kitchens, chrome, glass walls, loft or industrial style.
Religious iconography as the subject of the frame. Televisions.
```

Додатково для портретів:

```text
ALSO AVOID: studio lighting, seamless paper backdrops, headshot or corporate
look, LinkedIn polish, beauty retouching, smoothed skin, teeth-whitening.
Fashion posing, crossed arms, hands framing the face. Sunglasses, hats with
wide brims that hide the eyes, heavy makeup, bright or saturated clothing,
patterns, slogans. Group shots, more than one person. Pets held in arms.
Traditional folk costume or embroidered shirts worn as a costume.
```

Три заборони варто пояснити, бо вони не очевидні:

- **«Ніякої вишиванки як костюма».** Продукт продає тишу й звичайне життя,
  а не етнографію. Господиня в вишиванці на тлі тину — це сувенірна листівка,
  і вона обіцяє виставу, якої в оселі не буде.
- **«Ніякого відкритого вогню».** Камін згадано в зручностях, але запалений
  камін у кадрі — це вечір і гучний настрій. Набір знятий удень.
- **«Ніякого глянцю й ретуші в портреті».** Портрет стоїть поруч із рядком
  «Перевірено 12.09.2026, куратором». Відретушоване обличчя поруч із датою
  перевірки знецінює дату.

---

## Блок 2 — що саме на кадрі. Чотирнадцять рядків

Назви місцевостей і осель узяті з вайрфреймів, не вигадані тут: «Тиха Хата»
у Витачеві, «Стара Груша» під Каневом, «Під Лісом» під Богуславом, «Клуня» —
друга оселя тієї самої господині.

### Інтер'єри · 4:3

| Файл | Де це | Блок 2 |
|---|---|---|
| `room-vytachiv-vitalnia.jpg` | «Тиха Хата», Витачів | *A living room in the village house «Тиха Хата» in Vytachiv on the Dnipro. A whitewashed masonry stove in the corner, a worn wooden table under the window, two mismatched chairs, a woven runner on the floor. Morning light from the garden side.* |
| `room-vytachiv-spalnia.jpg` | «Тиха Хата» | *A small bedroom in the same house. A wooden bed with plain white linen and a folded grey wool blanket, a chair serving as a bedside table with a book and a glass of water on it, a narrow window with a linen curtain pushed aside, a garden beyond.* |
| `room-vytachiv-klunia.jpg` | «Клуня», Витачів | *The inside of an old barn («клуня») converted into a guest room. Bare weathered timber walls and exposed roof beams, daylight coming down in broad soft shafts from a gap under the roof ridge and from one small window. A bed low on the plank floor, a chair, a tin jug.* |
| `room-kaniv-kukhnia.jpg` | «Стара Груша», Канів | *The kitchen of the village house «Стара Груша» near Kaniv. A plain wooden worktop, enamel pots, a kettle, bunches of dried herbs on a nail, ceramic mugs upside down on a cloth, a jar of preserves. One window above the sink looking into an old orchard.* |
| `room-kaniv-vitalnia.jpg` | «Стара Груша» | *The living room of the same house. An old sofa with a woollen throw, a low table with a half-drunk cup of tea and a newspaper, a bookshelf of mismatched spines, a rag rug. Two windows, daylight from the left.* |
| `room-bohuslav-veranda.jpg` | «Під Лісом», Богуслав | *A glazed wooden veranda of the village house «Під Лісом» near Bohuslav. A long table and bench along the glazing, a blanket left on the bench, boots by the door, firewood stacked outside. Beyond the glass — a quiet forest edge in flat overcast light.* |
| `room-bohuslav-spalnia.jpg` | «Під Лісом» | *An attic bedroom under the slope of the roof in the same house. Bare rafters, a bed made up with white linen, a wool blanket thrown back as if someone has just got up, a dormer window full of grey-green daylight and treetops.* |
| `room-bohuslav-robocha.jpg` | «Під Лісом» | *A working corner by the window in the same house: a plain wooden desk pushed against the glass, a closed laptop, a notebook and pen, a mug, a desk lamp switched off because the daylight is enough, a cable running to a socket. Trees outside the window.* |

Робочий куток стоїть у наборі не для краси: четвертий сегмент брифу —
іноземці, які працюють з України, і для них світло з інтернетом не настрій,
а робоча вимога. Якщо в наборі немає кадру зі столом біля вікна, продукт
обіцяє робоче місце словами й не показує його.

### Портрети · 1:1

| Файл | Хто | Блок 2 |
|---|---|---|
| `person-mariia.jpg` | Марія, господиня «Тихої Хати» | *A Ukrainian woman of about 45, the host of a village house. Short-ish dark hair going grey at the temples, weathered friendly face, fine lines around the eyes, a grey-green linen shirt. Standing in her own yard against a whitewashed wall.* |
| `person-halyna.jpg` | Галина, господиня «Старої Груші» | *A Ukrainian woman of about 50, a village host. Hair pinned back, a plain dark green wool cardigan over a grey shirt, calm steady gaze. Standing in a doorway, an old orchard softly out of focus behind her.* |
| `person-oksana.jpg` | Оксана, авторка відгуку | *A Ukrainian woman of about 35, a city guest. Long light-brown hair loose, an oatmeal linen shirt, relaxed and rested. Outdoors against a soft green hedge.* |
| `person-andrii.jpg` | Андрій, автор відгуку | *A Ukrainian man of about 40, a city guest. Short dark hair, a few days of stubble, a plain grey-green crew-neck sweater. Outdoors against a whitewashed wall in flat daylight.* |
| `person-tetiana.jpg` | Тетяна, авторка відгуку | *A Ukrainian woman of about 28, a guest who stayed a long time. Dark hair in a low loose bun, a soft grey knitted cardigan, a quiet half-smile. Indoors by a window, a plain wall behind her.* |
| `person-ihor.jpg` | Ігор, автор відгуку | *A Ukrainian man of about 48, a city guest. Greying close-cropped hair and beard, glasses with thin metal frames, a dark olive shirt. Outdoors, blurred trees behind him.* |

Марія, Оксана, Андрій, Тетяна й Ігор — імена з вайрфреймів `host.html` і
`review.html`. Галина дописана тут: у «Старої Груші» в макеті господині не
названо, а портрет другої господині кіту потрібен, щоб картка «Хто
господиня» показувала не одну людину. Імена демонстраційні — так і записано
в `wireframes/review.html`.

---

## Щоб додати ще один знімок

1. Вирішити, якого він роду: інтер'єр чи портрет. Третього роду в наборі
   немає, і додавати його означає міняти правило, а не файл.
2. Узяти блок 1 за родом, блок 3 і блок 4 — **дослівно звідси**.
3. Написати свій блок 2 одним абзацом: що в кадрі, яке світло, з якого боку.
   Про колір у блоці 2 не писати жодного слова — колір задає блок 3, і два
   описи кольору в одному промпті тягнуть кадр у різні боки.
4. Назвати файл змістовно: `room-<місцевість>-<кімната>.jpg` або
   `person-<ім'я>.jpg`. Числа в назві (`-1`, `-2`) ставити лише тоді, коли
   двох однакових кімнат в одній оселі справді дві.
5. Дописати рядок у таблицю вище. Таблиця — джерело правди по набору: якщо
   файл є, а рядка немає, наступний знімок вийде іншим.

## Межі цього набору

- **Це згенеровані зображення, а не фотографії реальних осель і реальних
  людей.** На демо-етапі інакше й не буває, і ховати це не можна: продукт
  стоїть на тому, що показане — справжнє. Коли підуть справжні оселі, набір
  заміняється знімками з перевірки, а не доповнюється ними.
- **Смуга доказу поверх такого кадру — макетна.** «Перевірено 12.09.2026,
  куратором» у кіті стоїть як зразок компонента. Ставити цю смугу на
  згенерований кадр у живому продукті не можна: позначка без перевірки за
  нею нічого не доводить — `DESIGN.md`, §Доказ.
- **Обличчя нікому не належать.** Портрети не зображують конкретних людей і
  не підписані як справжні гості.
