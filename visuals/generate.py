#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генерація набору visuals/ для «Хати в селі» через Gemini API (Nano Banana).

Запуск:
    GEMINI_API_KEY=... python3 -I visuals/generate.py [--only room-vytachiv-vitalnia]

Склад набору визначений колонкою «Фото» в ui/inventory.md:
  · картка оселі / місце для фото / кадр у панелі → інтер'єри (4:3)
  · блок про господиню, автор відгуку            → портрети (1:1)
"""

import argparse, base64, json, os, pathlib, subprocess, sys, time
import urllib.error, urllib.request

OUT = pathlib.Path(__file__).resolve().parent
ENDPOINT = ("https://generativelanguage.googleapis.com/v1beta/models/"
            "{model}:generateContent")

# ─────────────────────────────────────────────────────────────────────────
# ОДИН КОЛОРИТ НА ВЕСЬ НАБІР
# Температура підібрана під палітру DESIGN.md: поверхні туман #F8FAF7,
# верба #E6EEE4, трава #DCEBDA — нейтрально-холодні з зеленим ухилом;
# єдине тепло в системі — дуб #6B4A2F і кора #F0E8E0. Тому денне світло
# нейтральне (≈5400 K), тіні зелено-сірі, а не сині, і жодного золотого
# часу: «Світло у вікні» — це вікно, а не захід сонця.
# ─────────────────────────────────────────────────────────────────────────
STYLE = """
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
"""

FORBIDDEN_COMMON = """
DO NOT INCLUDE: any text, lettering, captions, signage, watermark, logo or
brand mark. No borders or frames. No collage or split frame. No illustration,
painting, 3D render or CGI look — this is a photograph. No plastic or waxy
surfaces. No fisheye or wide-angle distortion. No heavy post-processing.
"""

ROOM_SUBJECT = """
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
"""

ROOM_FORBIDDEN = """
ALSO AVOID: people, hands, pets. Mess, clutter, dirt, peeling damage or
abandonment. Hotel-room or Airbnb-showroom styling, matching cushion sets,
scented-candle arrangements, fairy lights, neon. Open fire or lit flames.
Modern glossy kitchens, chrome, glass walls, loft or industrial style.
Religious iconography as the subject of the frame. Televisions.
"""

PORTRAIT_SUBJECT = """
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
"""

PORTRAIT_FORBIDDEN = """
ALSO AVOID: studio lighting, seamless paper backdrops, headshot or corporate
look, LinkedIn polish, beauty retouching, smoothed skin, teeth-whitening.
Fashion posing, crossed arms, hands framing the face. Sunglasses, hats with
wide brims that hide the eyes, heavy makeup, bright or saturated clothing,
patterns, slogans. Group shots, more than one person. Pets held in arms.
Traditional folk costume or embroidered shirts worn as a costume.
"""

ROOMS = [
    ("room-vytachiv-vitalnia",
     "A living room in the village house «Тиха Хата» in Vytachiv on the Dnipro. "
     "A whitewashed masonry stove in the corner, a worn wooden table under the "
     "window, two mismatched chairs, a woven runner on the floor. Morning light "
     "from the garden side."),
    ("room-vytachiv-spalnia",
     "A small bedroom in the same house. A wooden bed with plain white linen and "
     "a folded grey wool blanket, a chair serving as a bedside table with a book "
     "and a glass of water on it, a narrow window with a linen curtain pushed "
     "aside, a garden beyond."),
    ("room-vytachiv-klunia",
     "The inside of an old barn («клуня») converted into a guest room. Bare "
     "weathered timber walls and exposed roof beams, daylight coming down in "
     "broad soft shafts from a gap under the roof ridge and from one small "
     "window. A bed low on the plank floor, a chair, a tin jug."),
    ("room-kaniv-kukhnia",
     "The kitchen of the village house «Стара Груша» near Kaniv. A plain wooden "
     "worktop, enamel pots, a kettle, bunches of dried herbs on a nail, ceramic "
     "mugs upside down on a cloth, a jar of preserves. One window above the sink "
     "looking into an old orchard."),
    ("room-kaniv-vitalnia",
     "The living room of the same house. An old sofa with a woollen throw, a "
     "low table with a half-drunk cup of tea and a newspaper, a bookshelf of "
     "mismatched spines, a rag rug. Two windows, daylight from the left."),
    ("room-bohuslav-veranda",
     "A glazed wooden veranda of the village house «Під Лісом» near Bohuslav. "
     "A long table and bench along the glazing, a blanket left on the bench, "
     "boots by the door, firewood stacked outside. Beyond the glass — a quiet "
     "forest edge in flat overcast light."),
    ("room-bohuslav-spalnia",
     "An attic bedroom under the slope of the roof in the same house. Bare "
     "rafters, a bed made up with white linen, a wool blanket thrown back as if "
     "someone has just got up, a dormer window full of grey-green daylight and "
     "treetops."),
    ("room-bohuslav-robocha",
     "A working corner by the window in the same house: a plain wooden desk "
     "pushed against the glass, a closed laptop, a notebook and pen, a mug, a "
     "desk lamp switched off because the daylight is enough, a cable running to "
     "a socket. Trees outside the window."),
]

PORTRAITS = [
    ("person-mariia",
     "A Ukrainian woman of about 45, the host of a village house. Short-ish "
     "dark hair going grey at the temples, weathered friendly face, fine lines "
     "around the eyes, a grey-green linen shirt. Standing in her own yard "
     "against a whitewashed wall."),
    ("person-halyna",
     "A Ukrainian woman of about 50, a village host. Hair pinned back, a plain "
     "dark green wool cardigan over a grey shirt, calm steady gaze. Standing in "
     "a doorway, an old orchard softly out of focus behind her."),
    ("person-oksana",
     "A Ukrainian woman of about 35, a city guest. Long light-brown hair loose, "
     "an oatmeal linen shirt, relaxed and rested. Outdoors against a soft green "
     "hedge."),
    ("person-andrii",
     "A Ukrainian man of about 40, a city guest. Short dark hair, a few days of "
     "stubble, a plain grey-green crew-neck sweater. Outdoors against a "
     "whitewashed wall in flat daylight."),
    ("person-tetiana",
     "A Ukrainian woman of about 28, a guest who stayed a long time. Dark hair "
     "in a low loose bun, a soft grey knitted cardigan, a quiet half-smile. "
     "Indoors by a window, a plain wall behind her."),
    ("person-ihor",
     "A Ukrainian man of about 48, a city guest. Greying close-cropped hair and "
     "beard, glasses with thin metal frames, a dark olive shirt. Outdoors, "
     "blurred trees behind him."),
]


def build_prompt(kind, subject):
    if kind == "room":
        return "\n".join([ROOM_SUBJECT.strip(), subject.strip(), STYLE.strip(),
                          FORBIDDEN_COMMON.strip(), ROOM_FORBIDDEN.strip()])
    return "\n".join([PORTRAIT_SUBJECT.strip(), subject.strip(), STYLE.strip(),
                      FORBIDDEN_COMMON.strip(), PORTRAIT_FORBIDDEN.strip()])


class Fatal(RuntimeError):
    """Те, що не лікується повтором: ключ, модель, доступ. Валить прогін
    одразу — інакше чотирнадцять кадрів по черзі впираються в те саме."""


def _post(model, key, body):
    req = urllib.request.Request(
        ENDPOINT.format(model=model), data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST")
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


def call(model, key, prompt, ratio, tries=4):
    """Повертає (байти, mime). Конфіг пробується від повного до найпростішого:
    не кожна версія моделі знає imageConfig, і не кожна приймає IMAGE саме."""
    shapes = [
        {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": ratio}},
        {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": ratio}},
        {"responseModalities": ["TEXT", "IMAGE"]},
        {},
    ]
    last = None
    for shape in shapes:
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        if shape:
            body["generationConfig"] = shape
        for attempt in range(tries):
            try:
                data = _post(model, key, body)
                for part in data["candidates"][0]["content"]["parts"]:
                    if "inlineData" in part:
                        blob = part["inlineData"]
                        return (base64.b64decode(blob["data"]),
                                blob.get("mimeType", "image/png"))
                last = "у відповіді немає зображення: " + json.dumps(data)[:300]
                break
            except urllib.error.HTTPError as e:
                last = "HTTP %s · %s" % (
                    e.code, e.read().decode("utf-8", "replace")[:300])
                if e.code == 400 and ("API_KEY_INVALID" in last
                                      or "API key not valid" in last):
                    raise Fatal("ключ не прийнято: " + last)
                if e.code == 400:
                    break                      # конфіг не підійшов — пробуємо простіший
                if e.code in (401, 403, 404):
                    raise Fatal(last)          # ключ, доступ або модель
                if e.code not in (429, 500, 502, 503, 504):
                    break
            except Exception as e:             # noqa: BLE001
                last = repr(e)
            time.sleep(2 ** attempt * 3)
    raise RuntimeError(last)


def save_jpeg(raw, mime, dst):
    """Gemini віддає PNG. Кладемо .jpg — отже, конвертуємо, а не просто
    перейменовуємо: файл із чужим вмістом під розширенням .jpg — брехня
    в імені, і він важить утричі більше, ніж має."""
    if mime == "image/jpeg":
        dst.write_bytes(raw); return
    tmp = dst.with_suffix(".src")
    tmp.write_bytes(raw)
    try:
        subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82",
             str(tmp), "--out", str(dst)],
            check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        dst.write_bytes(raw)            # без sips лишаємо як є: краще файл, ніж нічого
        print("   (sips не спрацював — %s лишився як %s)" % (dst.name, mime))
    finally:
        tmp.unlink(missing_ok=True)


def dimensions(path):
    """Розмір JPEG або PNG без сторонніх бібліотек."""
    b = path.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF:
            i += 1; continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return (int.from_bytes(b[i + 7:i + 9], "big"),
                    int.from_bytes(b[i + 5:i + 7], "big"))
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2; continue
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return None, None


def check():
    """Що з набору вже лежить, а чого бракує. Для ручної збірки."""
    jobs = ([("room", n, "4:3", 4 / 3) for n, _ in ROOMS]
            + [("portrait", n, "1:1", 1.0) for n, _ in PORTRAITS])
    missing = wrong = 0
    for kind, name, ratio, want in jobs:
        f = OUT / (name + ".jpg")
        if not f.exists():
            print("·  немає   %-28s треба %s" % (name + ".jpg", ratio)); missing += 1
            continue
        w, h = dimensions(f)
        if not w:
            print("?  %-28s не вдалось прочитати розмір" % (name + ".jpg",)); continue
        got = w / h
        ok = abs(got - want) / want < 0.06
        if not ok: wrong += 1
        print("%s %-28s %4d×%-4d  %s" % ("✓ " if ok else "⚠ ", name + ".jpg", w, h,
              "кадр той" if ok else "кадр НЕ ТОЙ — треба %s" % ratio))
    print("\nЗ %d: на місці %d, бракує %d%s"
          % (len(jobs), len(jobs) - missing, missing,
             ", із чужим кадром %d" % wrong if wrong else ""))
    return 1 if (missing or wrong) else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-2.5-flash-image")
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--check", action="store_true",
                    help="не генерувати: показати, яких кадрів бракує і чи той у них кадр")
    args = ap.parse_args()

    if args.check:
        sys.exit(check())

    # Ключ беремо зі середовища, а як його там немає — з visuals/.key.
    # Файл у .gitignore: так ключ не треба щоразу писати в командний рядок
    # і він не лишається ні в історії оболонки, ні в репозиторії.
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    keyfile = OUT / ".key"
    if not key and keyfile.exists():
        # Рядки з '#' — підказка всередині файлу, а не ключ.
        key = next((ln.strip() for ln in keyfile.read_text(encoding="utf-8").splitlines()
                    if ln.strip() and not ln.lstrip().startswith("#")), "")
    if not key:
        sys.exit("Ключа немає. Два способи:\n"
                 "  1. покласти його одним рядком у %s\n"
                 "  2. або передати так: GEMINI_API_KEY=... python3 -I %s\n"
                 "Узяти ключ: https://aistudio.google.com/apikey"
                 % (keyfile, pathlib.Path(__file__).name))
    if key.endswith("...") or key in ("ваш_ключ", "your_key", "КЛЮЧ") or len(key) < 30:
        sys.exit("Це підказка з інструкції, а не ключ: %r\n"
                 "Справжній ключ — суцільний рядок без пробілів і крапок у кінці.\n"
                 "AI Studio видає два формати: AIza... і AQ... — обидва робочі.\n"
                 "Узяти: https://aistudio.google.com/apikey" % key)

    try:
        sys.stdout.reconfigure(line_buffering=True)   # щоб видно було поступ
    except AttributeError:
        pass
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = ([("room", n, s, "4:3") for n, s in ROOMS]
            + [("portrait", n, s, "1:1") for n, s in PORTRAITS])
    if args.only:
        jobs = [j for j in jobs if j[1] in args.only]

    failed = []
    for kind, name, subject, ratio in jobs:
        dst = OUT / (name + ".jpg")
        if dst.exists() and dst.stat().st_size > 0:
            print("· вже є  %s" % dst.name); continue
        try:
            raw, mime = call(args.model, key, build_prompt(kind, subject), ratio)
            save_jpeg(raw, mime, dst)
            print("✓ %-28s %6.0f КБ" % (dst.name, dst.stat().st_size / 1024))
        except Fatal as e:
            sys.exit("\n✗ %s\n%s\nПрогін зупинено: решту кадрів не пробуємо."
                     % (name, e))
        except Exception as e:                      # noqa: BLE001
            print("✗ %-28s %s" % (name, e)); failed.append(name)
    print("\nГотово: %d із %d" % (len(jobs) - len(failed), len(jobs)))
    if failed:
        print("Не вийшли: " + ", ".join(failed)); sys.exit(1)


if __name__ == "__main__":
    main()
