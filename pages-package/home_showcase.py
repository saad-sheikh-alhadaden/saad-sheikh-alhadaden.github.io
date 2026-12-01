"""Install the curated collection, exhibition film and first-paint brand mark."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import re

from java_editions import AURA_LANDING

SOURCE = Path(__file__).with_name("showcase")
FILM_HASH = "2028907b69c2ae087b27cd95934db06c3730569313612284ef72f5b8ebb79567"
PICKS = (
    ("cobra-plus-2027", "خلاط مغسلة كوبرا بلس", "COBRA Plus", "cobra-finish-2"),
    ("cabinet-v1-leather", "مغسلة مع خزانة", "V1 Leather", "cabinet-v1-leather-black"),
    ("shower-ferrari", "شاور فيراري", "Shower Ferrari", "shower-ferrari-brushed-gold-1"),
    ("avatar", "خلاط مغسلة فضائي أفتار", "AVATAR", "avatar-cover"),
    ("wall-toilet-nero-7", "تواليت معلّق نيرو 7", "Nero 7", "wall-toilet-nero-7"),
    ("lunaire-digital-blus-concealed-basin", "خلاط مغسلة دفن", "Lunaire Digital blus", "cinematic-lunaire-basin-gray-1"),
    ("gessi-venti-semi-pro", "خلاط مجلى فينتي", "Gessi Venti Semi-Pro", "gessi-venti-semi-pro-01"),
    ("cobra", "خلاط مغسلة كوبرا", "Cobra", "cobra-gray"),
    ("st-01-kitchen-mixer", "خلاط مجلى 3 في 1", "Kitchen Mixer S.T 01", "st-01-kitchen-mixer-2027-01"),
    ("lunaire-digital-blus-concealed-set", "طقم شاور ومغسلة دفن", "Lunaire Digital blus", "cinematic-lunaire-shower-rose-gold-1"),
)
HOME = re.compile(r'<section id="home"[^>]*>.*?</section>', re.S)
HERO = re.compile(r'<a class="hero"[^>]*>.*?</a>\s*<script>.*?</script>', re.S)
STORY = re.compile(r'<aside class="heritage-preview"[^>]*>.*?</aside>', re.S)
TOP_TEN_ENTRY = re.compile(r'<a class="top-ten-entry"[^>]*>.*?</a>', re.S)
EMPTY_PICKS = re.compile(r'<p class="top-ten-status">[^<]*</p>')
STYLESHEET = re.compile(r'<link rel="stylesheet" href="[^"]+">')


def asset(output, name, contents):
    path = Path(name)
    filename = f"{path.stem}-{sha256(contents).hexdigest()[:12]}{path.suffix}"
    (output / "assets" / filename).write_bytes(contents)
    return f"/assets/{filename}"


def picks_markup(output):
    cards = []
    for path, arabic, name, photo in PICKS:
        image = f"/assets/{photo}.webp"
        if not (output / path / "index.html").is_file() or not (output / image[1:]).is_file():
            raise ValueError(f"Missing Top 10 product or image: {path}")
        cards.append(f'<a class="mixer-product saad-pick" href="/{path}/?from=top-10">'
                     f'<img src="{image}" alt="" loading="lazy" decoding="async" width="400" height="500">'
                     f'<span class="pick-copy"><strong>{escape(arabic)}</strong>'
                     f'<bdi lang="en" dir="ltr">{escape(name)}</bdi></span></a>')
    return '<nav class="saad-picks" aria-label="الموديلات العشرة المختارة">' + "".join(cards) + "</nav>"


def film_markup(video, cover):
    return f'''<figure class="exhibition">
  <div class="film-frame">
    <div class="film-screen">
      <a class="exhibition-cover" href="{video}" aria-label="شاهد جولة جناح لا كاسا">
        <img src="{cover}" width="512" height="910" alt="" loading="lazy" decoding="async">
        <span class="film-action"><span class="play-mark" aria-hidden="true">▶</span> شاهد الجولة</span>
      </a>
      <video hidden controls playsinline muted loop preload="none" width="512" height="910"
        poster="{cover}" data-src="{video}" aria-label="جولة في جناح لا كاسا"></video>
    </div>
    <button class="film-close" type="button" hidden>إغلاق الفيديو <span aria-hidden="true">×</span></button>
  </div>
  <figcaption class="film-caption"><bdi lang="en" dir="ltr">Project Syria</bdi><span>جناح <bdi lang="en" dir="ltr">La Casa</bdi></span></figcaption>
  <p class="film-error" role="status" hidden>تعذّر تشغيل الفيديو. <a href="{video}">افتح الفيديو مباشرةً</a></p>
</figure>'''


def story_markup(story, portrait):
    opening, _, copy = story.removesuffix("</aside>").partition(">")
    copy = copy.replace(' <span aria-hidden="true">←</span>', "")
    return f"""{opening}>
  <div class="heritage-copy">{copy.strip()}</div>
  <div class="heritage-portrait">
    <img src="{portrait}" width="480" height="640" loading="lazy" decoding="async"
         alt="محمد خير شيخ الحدادين، مؤسّس الشركة">
  </div>
</aside>"""


def latest_release(cover):
    return f"""<div class="block latest-release">
  <h2>أحدث الإصدارات</h2>
  <a class="latest-release-link" href="{AURA_LANDING}">
    <span class="latest-release-copy">
      <strong><bdi lang="en" dir="ltr">AURA</bdi></strong>
      <span>أحدث إصدارات <bdi lang="en" dir="ltr">JAVA MIX</bdi></span>
      <span class="latest-release-cta">اكتشف التشكيلة</span>
    </span>
    <img src="{cover}" alt="" width="790" height="988" loading="lazy" decoding="async">
  </a>
</div>"""


GOLDEN_GUARANTEE = """<aside class="golden-guarantee" aria-labelledby="golden-guarantee-title">
  <h2 id="golden-guarantee-title" lang="en" dir="ltr">SAAD GOLDEN GUARANTEE</h2>
  <p>خمس سنوات من العناية</p>
  <small>سنتان للتبديل الفوري وثلاث سنوات للصيانة</small>
</aside>"""


def install_showcase(output, aura_cover):
    film = b"".join(part.read_bytes() for part in sorted(SOURCE.glob("la-casa-*.part")))
    if sha256(film).hexdigest() != FILM_HASH:
        raise ValueError("Incomplete exhibition film")
    video = asset(output, "saad-la-casa.mp4", film)
    cover = asset(output, "la-casa-cover.webp", (SOURCE / "la-casa-cover.webp").read_bytes())
    portrait = asset(output, "founder-portrait.webp", (SOURCE / "founder-portrait.webp").read_bytes())
    style = asset(output, "saad-showcase.css", (SOURCE / "feature.css").read_bytes())
    script = asset(output, "saad-showcase.js", (SOURCE / "feature.js").read_bytes())
    emblem = b64encode((SOURCE / "saad-copper.webp").read_bytes()).decode()
    critical = (SOURCE / "loading.css").read_text().replace("COPPER_EMBLEM", emblem)
    startup = (SOURCE / "loading.js").read_text()
    first_paint = f'<style>{critical}</style><script>{startup}</script>'
    opening_name = "opening-la-casa.mp4"
    opening_video = asset(output, opening_name, (SOURCE / opening_name).read_bytes())
    opening_poster = b64encode((SOURCE / "opening-la-casa.webp").read_bytes()).decode()
    opening_paint = (
        '<style>html[data-store-intro][data-store-loading]:not([data-store-film-playing])::before'
        '{background-image:url("data:image/webp;base64,'
        + emblem
        + '"),linear-gradient(#140b085e,#140b0877),url("data:image/webp;base64,'
        + opening_poster
        + '");background-position:calc(50% - 5px) center,center,center;'
        'background-size:70px auto,cover,cover}</style>'
        f'<meta name="saad-opening-video" content="{opening_video}">'
    )
    cards, exhibit = picks_markup(output), film_markup(video, cover)
    latest = latest_release(aura_cover)

    def replace_home(match):
        home = match[0]
        story = STORY.search(home)
        if not story or not HERO.search(home):
            raise ValueError("Home story or featured model layout changed")
        home = home.replace(story[0], "", 1)
        home = HERO.sub("", home, count=1)
        home, releases = TOP_TEN_ENTRY.subn(lambda entry: entry[0] + latest, home, count=1)
        if not releases:
            raise ValueError("Missing homepage Top 10 entry")
        return home.removesuffix("</section>") + story_markup(story[0], portrait) + exhibit + GOLDEN_GUARANTEE + "</section>"

    def async_styles(match):
        tag = match[0]
        return tag[:-1] + ' media="print" data-store-style><noscript>' + tag + '</noscript>'

    for page in output.rglob("index.html"):
        html = page.read_text()
        if HOME.search(html):
            html = HOME.sub(replace_home, html, count=1)
            html, count = EMPTY_PICKS.subn(lambda _: cards, html, count=1)
            if not count:
                raise ValueError(f"Top 10 panel missing in {page}")
            html = html.replace('<div class="app">', f'<link rel="stylesheet" href="{style}"><script defer src="{script}"></script><div class="app">', 1)
        elif page.parent.name not in ("bathroom-fixtures-damascus", "kitchen-mixers-damascus"):
            continue
        html = STYLESHEET.sub(async_styles, html)
        paint = opening_paint + first_paint if page == output / "index.html" else first_paint
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + paint, 1)
        page.write_text(html)

    # Replace the retired rotating-cover script's CSP authorization.
    headers = output / "_headers"
    old = "sha256-pefZ2yVZyS0o0FpxxP+i+JrRtAGvAOthzisvFYT/o6Y="
    policy = headers.read_text()
    if old not in policy:
        raise ValueError("Review storefront script policy before installing loading mark")
    headers.write_text(policy.replace(old, "sha256-" + b64encode(sha256(startup.encode()).digest()).decode()))
