"""Install the curated collection, exhibition film and first-paint brand mark."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import re

from java_editions import edition_url

SOURCE = Path(__file__).with_name("showcase")
FILM_HASH = "2028907b69c2ae087b27cd95934db06c3730569313612284ef72f5b8ebb79567"
PICKS = (
    ("cobra-plus-2027", "خلاط مغسلة كوبرا بلس", "COBRA Plus", "cobra-finish-2"),
    ("cabinet-v1-leather", "مغسلة مع خزانة", "V1 Leather", "cabinet-v1-leather-black"),
    ("shower-ferrari", "شاور فيراري", "Shower Ferrari", "shower-ferrari-brushed-gold-1"),
    ("avatar", "خلاط مغسلة فضائي أفتار", "AVATAR", "avatar-cover"),
    ("wall-toilet-nero-9", "تواليت معلّق نيرو 9", "Nero 9", "wall-toilet-nero-9-oro-cover"),
    ("lunaire-digital-blus-concealed-basin", "خلاط مغسلة دفن", "Lunaire Digital blus", "cinematic-lunaire-basin-gray-1"),
    ("gessi-venti-semi-pro", "خلاط مجلى فينتي", "Gessi Venti Semi-Pro", "gessi-venti-semi-pro-01"),
    ("cobra", "خلاط مغسلة كوبرا", "Cobra", "cobra-gray"),
    ("st-01-kitchen-mixer", "خلاط مجلى 3 في 1", "Kitchen Mixer S.T 01", "st-01-kitchen-mixer-2027-01"),
    ("lunaire-digital-blus-concealed-set", "طقم شاور ومغسلة دفن", "Lunaire Digital blus", "cinematic-lunaire-shower-rose-gold-1"),
)
HOME = re.compile(r'<section id="home"[^>]*>.*?</section>', re.S)
HERO = re.compile(r'<a class="hero"[^>]*>.*?</a>\s*<script>.*?</script>', re.S)
STORY = re.compile(r'<aside class="heritage-preview"[^>]*>.*?</aside>', re.S)
HERITAGE_PAGE = re.compile(r'<section\b[^>]*\bid="heritage"[^>]*>.*?</section>', re.S)
CONTACT_PANEL = re.compile(r'<section\b[^>]*\bid="contact"[^>]*>.*?</section>', re.S)
TOP_TEN_ENTRY = re.compile(r'<a class="top-ten-entry"[^>]*>.*?</a>', re.S)
EMPTY_PICKS = re.compile(r'<p class="top-ten-status">[^<]*</p>')
STYLESHEET = re.compile(r'<link rel="stylesheet" href="[^"]+">')
NAV_STYLE = re.compile(r'href="(/assets/storefront-navigation-[0-9a-f]+\.css)"')
CORE_STYLE = re.compile(r'href="(/assets/storefront-[0-9a-f]+\.css)"')
EXHIBITIONS = (
    ("syria-build-2025", "Syria Build", "2025"),
    ("project-syria-2026", "Project Syria", "2026"),
)
CUSTOMER_SERVICE = """<div class="customer-service" role="region" aria-labelledby="saad-support-title">
  <h2 id="saad-support-title">خدمة عملاء <bdi lang="en" dir="ltr">SAAD</bdi></h2>
  <a class="support-number" href="tel:+963937876093"><bdi dir="ltr">0937 876 093</bdi></a>
  <a class="support-whatsapp" href="https://wa.me/963937876093">راسلنا على واتساب</a>
</div>"""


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


def exhibition_cards():
    cards = "\n".join(
        f'<a href="/exhibitions/{slug}/"><span lang="en" dir="ltr">{name}</span><bdi>{year}</bdi></a>'
        for slug, name, year in EXHIBITIONS
    )
    return f"""<div class="block home-exhibitions">
  <h2><button class="exhibition-jump" type="button" aria-haspopup="dialog" aria-controls="home-exhibition-picker"><bdi lang="en" dir="ltr">SAAD</bdi> في المعارض</button></h2>
  <div class="exhibition-cards">{cards}</div>
  <dialog class="exhibition-picker" id="home-exhibition-picker" aria-labelledby="exhibition-picker-title" dir="rtl">
    <button class="exhibition-picker-close" type="button" aria-label="إغلاق نافذة المعارض" autofocus>×</button>
    <h3 id="exhibition-picker-title">اختر المعرض</h3>
    <div class="exhibition-picker-options">
      <a class="exhibition-picker-option" href="/exhibitions/syria-build-2025/" lang="en" dir="ltr">Syria Build 2025</a>
      <a class="exhibition-picker-option" href="/exhibitions/project-syria-2026/" lang="en" dir="ltr">Project Syria 2026</a>
    </div>
  </dialog>
</div>"""


PROJECT_SYRIA_SCREEN = (
    ("cobra", "COBRA Plus", "خلاط كوبرا بلس بتشطيب روز غولد في مشهد مزاد", "في إصدار بلس، اتّسعت الفوّهة ليأخذ الماء شكل شلال. ويبرز الروز غولد انحناءة العنق."),
    ("pelle", "PELLE", "قفّازان أسودان يحملان خلاطاً بكسوة حمراء مجدولة", "جلد أحمر بنقشة ماسية يكسو الجسم الأسطواني، وتخرج منه فوّهة معدنية بخطّ مستقيم."),
    ("white-sculpture", "COBRA · الأبيض", "كوبرا بلون أبيض إلى جانب قناع وقفّازين", "بالأبيض، يبرز الفراغ بين انحناءتي الكوبرا. ومن طرف القوس، تنساب المياه كشلال عريض."),
    ("vault", "SEA SHELL", "خلاط صدفة البحر بتشطيب أبيض أمام الخزنة", "جسم انسيابي مستوحى من الصدفة، بتدفّق للمغسلة وآخر يصعد إلى الأعلى للمضمضة."),
    ("like", "LIKE.", "خلاط كروم بشكل إشارة الإعجاب، وإلى جانبه نسخة شفافة", "إشارة الإعجاب تتحوّل إلى خلاط مغسلة إيطالي بتشطيب كروم لامع."),
    ("masters-touch", "COBRA · الذهبي", "يد بقفّاز أسود تلامس ذراع خلاط كوبرا ذهبي", "انحناءة الكوبرا نفسها بتشطيب ذهبي مرآتي؛ لمعانها يرسم القوس من زاوية إلى أخرى."),
)


def project_syria_team(output):
    filename = "project-syria-2026-team.webp"
    uri = asset(output, filename, (SOURCE / filename).read_bytes())
    return f"""<figure class="exhibition-team">
  <a href="{uri}" aria-label="عرض صورة فريق SAAD كاملة">
    <img src="{uri}" width="1536" height="1024" loading="lazy" decoding="async" alt="فريق SAAD بأزياء La Casa de Papel في جناح المعرض">
  </a>
</figure>"""


def project_syria_avatar(output):
    filename = "project-syria-2026-avatar.webp"
    uri = asset(output, filename, (SOURCE / filename).read_bytes())
    return f"""<section class="exhibition-avatar" aria-labelledby="exhibition-avatar-title">
  <div class="exhibition-avatar-copy">
    <h2 id="exhibition-avatar-title"><bdi lang="en" dir="ltr">AVATAR</bdi></h2>
    <p class="exhibition-avatar-subtitle">الخلاط الروبوتي الإيطالي من إصدارات <bdi lang="en" dir="ltr">MILANO ITALY</bdi></p>
    <p>تعطيه أمراً بصوتك، فينفّذه ويردّ عليك. ويمكنك أيضاً التحكّم به باللمس.</p>
    <p>لم نُرد للزوّار أن يتخيّلوا المستقبل فقط. أردنا أن يتحدّثوا إليه، وأن يسمعوا ردّه.</p>
  </div>
  <a class="exhibition-avatar-art" href="{uri}" aria-label="عرض صورة AVATAR كاملة">
    <img src="{uri}" width="1536" height="864" loading="lazy" decoding="async" alt="خلاط AVATAR بإضاءة زرقاء على منصّة بين ستائر حمراء">
  </a>
</section>"""


def project_syria_signature(output):
    filename = "project-syria-2026-signature.png"
    uri = asset(output, filename, (SOURCE / filename).read_bytes())
    return f"""<span class="exhibition-signature-art"><img src="{uri}" width="1536" height="864" loading="lazy" decoding="async" alt="SAAD SHEIKH ALHADADEN"></span>
    <p>ولهذه المرّة، أعطينا شعار <bdi class="exhibition-brand-ink" lang="en" dir="ltr">SAAD</bdi> هيئةً خاصة بالمعرض: أخذ من <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa</bdi> جرأة الأحمر، واحتفظ بالخطوط التي تعرفوننا بها.</p>"""


def project_syria_opening_film(output):
    filename = "project-syria-2026-opening-cover.jpg"
    uri = asset(output, filename, (SOURCE / filename).read_bytes())
    return f"""<section class="exhibition-opening-film" aria-labelledby="exhibition-opening-title">
  <p>في المعرض، أخرجنا عالم <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa</bdi> من الشاشة. ولمن لم يكن هناك، أردنا أن نعيد المشهد إلى الشاشة من جديد، ولكن هذه المرّة كما صغناه نحن. كتبنا للحملة سيناريو خاصاً: من <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa</bdi> أخذنا إيقاع التشويق، ومن <bdi class="exhibition-brand-ink" lang="en" dir="ltr">SAAD</bdi> أخذنا ما تدور حوله الحكاية، قطعاً عرضناها كما تُعرض المجوهرات.</p>
  <div class="exhibition-opening-player">
    <button type="button" class="exhibition-opening-play" aria-label="تشغيل فيلم La Casa by SAAD">
      <img src="{uri}" width="1320" height="700" loading="lazy" decoding="async" alt="">
      <span class="exhibition-opening-play-icon" aria-hidden="true">▶</span>
      <span class="exhibition-opening-duration" aria-label="3 دقائق و28 ثانية"><bdi dir="ltr">3:28</bdi></span>
    </button>
  </div>
  <h2 id="exhibition-opening-title"><bdi lang="en" dir="ltr">La Casa by SAAD</bdi></h2>
  <a class="exhibition-opening-link" href="https://www.youtube.com/watch?v=069VBkGgUTU" target="_blank" rel="noopener noreferrer">المشاهدة على YouTube</a>
</section>"""


def project_syria_screen(output):
    cards = []
    for index, (key, title, alt, line) in enumerate(PROJECT_SYRIA_SCREEN, 1):
        filename = f"project-syria-2026-{key}.webp"
        uri = asset(output, filename, (SOURCE / filename).read_bytes())
        cards.append(f"""<figure>
  <a href="{uri}" aria-label="تكبير الصورة: {escape(title, quote=True)}">
    <img src="{uri}" width="1536" height="864" loading="lazy" decoding="async" alt="{escape(alt, quote=True)}">
  </a>
  <figcaption>
    <div><bdi dir="ltr" class="exhibition-screen-number">{index:02d}</bdi><h3><bdi>{escape(title)}</bdi></h3></div>
    <p>{escape(line)}</p>
  </figcaption>
</figure>""")
    return f"""<section class="exhibition-screen" aria-labelledby="exhibition-screen-title">
  <header>
    <span>من أرشيف الجناح</span>
    <h2 id="exhibition-screen-title">ما رآه الزوّار على الشاشة</h2>
    <p>على شاشة الجناح، كان لكل قطعة مشهدها: ظهرت <bdi lang="en" dir="ltr">COBRA</bdi> على منصّة مزاد، وظهرت <bdi lang="en" dir="ltr">PELLE</bdi> بين مصراعين داكنين. هذه بعض اللقطات التي صمّمناها للعرض.</p>
  </header>
  <div class="exhibition-screen-grid">{''.join(cards)}</div>
</section>"""


def project_syria_finale(output):
    filename = "project-syria-2026-brothers.webp"
    uri = asset(output, filename, (SOURCE / filename).read_bytes())
    team_filename = "project-syria-2026-closing-team.webp"
    team_uri = asset(output, team_filename, (SOURCE / team_filename).read_bytes())
    return f"""<section class="exhibition-finale" aria-labelledby="exhibition-finale-title">
  <div class="exhibition-finale-copy">
    <h2 id="exhibition-finale-title">خارج إطار المشهد</h2>
    <p>في اللقطة الأولى، كان القناع على الوجه. وفي الأخيرة، صار في اليد. وحين انطفأت أضواء الجناح، بقيت في ذاكرتي هذه الوجوه:</p>
  </div>
  <a class="exhibition-finale-art" href="{uri}" aria-label="عرض صورة SAAD وأحمد كاملة">
    <img src="{uri}" width="1024" height="1536" loading="lazy" decoding="async" alt="SAAD وأحمد شيخ الحدادين، وأمامهما قناع دالي وقطعة ورق زرقاء مطويّة">
  </a>
  <p class="exhibition-finale-thanks-rest">ناس آمنوا بفكرة كانت في رأسي، وسهروا على تفاصيل لم يرها الزوّار، لكنّهم شعروا بها. لكلّ من أعطى هذه التجربة من وقته وتعبه وروحه، شكراً من القلب. ما بقي بعد المعرض هو ما صنعناه معاً.</p>
  <a class="exhibition-finale-art exhibition-finale-team" href="{team_uri}" aria-label="عرض صورة الفريق كاملة">
    <img src="{team_uri}" width="1536" height="1024" loading="lazy" decoding="async" alt="صورة جماعية لفريق SAAD داخل جناح Project Syria 2026">
  </a>
</section>"""


def syria_build_story(output):
    def photo(key, ext="jpg"):
        name = f"syria-build-2025-{key}.{ext}"
        return asset(output, name, (SOURCE / name).read_bytes())

    film = b"".join(part.read_bytes() for part in sorted(SOURCE.glob("syria-build-2025-film-*.part")))
    if sha256(film).hexdigest() != "0df61472f1b1630bb2889de78300a48556f51faa52d9587977876780986d4400":
        raise ValueError("Incomplete Syria Build exhibition film")
    film_url = asset(output, "syria-build-2025-film.mp4", film)
    poster = photo("film-poster", "webp")

    return f"""<article class="syria25">
  <header class="syria25-intro">
    <p class="syria25-kicker">مدينة المعارض بدمشق</p>
    <p>في العام الأول بعد التحرير، ومع عودة المعارض إلى دمشق، قدّمت <bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">SAAD</bdi> رؤيتها في جناحها في <strong><bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">Syria Build 2025</bdi></strong>. وافتتحنا الجناح بعنوانٍ يختصر فكرته:</p>
  </header>
  <figure class="syria25-finale" style="width:min(46%,20rem);margin-inline:auto">
    <img class="syria25-photo" src="{photo('shower-display')}" width="790" height="988" decoding="async" alt="الشاورات المعروضة في جناح SAAD في سيريا بيلد">
  </figure>
  <p class="syria25-hook" style="text-align:center;margin-top:1rem"><strong>عنّا فكرة… عندك الجرأة تجرّبها؟؟..</strong></p>
  <div class="syria25-vision" dir="rtl" style="display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:clamp(.65rem,3vw,2rem);align-items:center;width:min(100%,46rem);margin:clamp(.85rem,3vw,1.8rem) auto 0">
    <p style="font-size:clamp(.875rem,2.4vw,1.04rem)">في جناحها، قدّمت <bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">SAAD</bdi> الأدوات الصحية من زاوية مختلفة: جزءًا من تصميم المكان، لا مجرّد قطع تؤدّي وظيفة. من لمعة الخلّاط تحت الضوء إلى ملمس المغسلة، صُمّم العرض ليُظهر كيف تتكامل التفاصيل وتمنح المساحة طابعها.</p>
    <figure>
      <img class="syria25-photo" src="{photo('pisces-detail')}" width="790" height="988" loading="lazy" decoding="async" alt="خلاط ذهبي مع حوض PISCES في جناح SAAD">
    </figure>
  </div>
  <div class="syria25-experience" dir="rtl" style="display:flow-root;width:min(100%,46rem);margin:clamp(1.4rem,4vw,2.7rem) auto 0">
  <figure class="syria25-film" style="float:right;width:38%;margin:0 0 .45rem clamp(.65rem,3vw,2rem)">
    <video controls playsinline preload="none" width="1080" height="1920" poster="{poster}" style="display:block;width:100%;height:auto;aspect-ratio:9/16;background:#0d0c0b" aria-label="فيديو جناح SAAD في معرض سيريا بيلد 2025">
      <source src="{film_url}" type="video/mp4">
    </video>
  </figure>
    <div style="text-align:right;font-size:clamp(.875rem,2.4vw,1.04rem)">
      <p>خلال سنوات الثورة السورية، اكتسبنا في <strong><bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">SAAD</bdi></strong> خبرةً من تجاربنا في لبنان وتركيا والإمارات والسويد. ترك كل بلدٍ أثره في نظرتنا إلى التصميم، وفي اهتمامنا بالتفاصيل التي ترافق الناس في بيوتهم كل يوم.</p>
      <p style="margin-top:.7em">ومع بدء إعادة الإعمار في سوريا، أردنا أن نضع هذه الخبرة موضع العمل هنا، في بلدنا. كان معرض <strong><bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">Syria Build 2025</bdi></strong> منصّتنا.</p>
    </div>
  </div>
  <p class="syria25-experience-close" style="width:min(100%,46rem);margin:.65rem auto 0;font-size:clamp(.875rem,2.4vw,1.04rem)">ما قدّمناه في الجناح لم يكن للعرض وحده. أردنا له أن يجد مكانه في البيوت التي تُبنى من جديد.</p>
  <div class="syria25-legacy" dir="rtl" style="display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:clamp(.85rem,4vw,2.4rem);align-items:center;width:min(100%,46rem);margin:clamp(1.25rem,4vw,2.6rem) auto 0">
    <p style="color:var(--syria25-heading);text-align:right;font-size:clamp(1rem,3.8vw,1.3rem);line-height:1.75">في <strong><bdi lang="en" dir="ltr" style="color:var(--syria25-bronze)">SAAD</bdi></strong>، نحمل معنا ما تعلّمناه ممّن سبقونا، ونترك لكلّ جيلٍ مساحةً ليضيف رؤيته.</p>
    <figure class="syria25-finale" style="width:100%;margin:0">
      <a class="exhibition-finale-art syria25-portrait" href="{photo('portrait', 'webp')}" aria-label="عرض الصورة كاملة">
        <img src="{photo('portrait', 'webp')}" width="1152" height="1536" loading="lazy" decoding="async" alt="صورة عائلية داخل جناح SAAD في سيريا بيلد">
      </a>
    </figure>
  </div>
  <figure class="syria25-team" dir="rtl">
    <figcaption class="syria25-team-quote">
      <span>الجرأة ليست في طرح الفكرة، بل في الوقوف وراءها حتى تصبح واقعًا.</span>
      <strong>وهذا ما فعلناه، معًا.</strong>
    </figcaption>
    <img class="syria25-photo" src="{photo('team')}" width="1024" height="1536" loading="lazy" decoding="async" alt="صورة جماعية في معرض Syria Build 2025">
  </figure>
  <p class="syria25-next">في مشاركتنا التالية، قدّمنا للجناح فكرة مختلفة. <a class="exhibition-history-link" href="/exhibitions/project-syria-2026/"><bdi lang="en" dir="ltr">Project Syria 2026</bdi></a></p>
</article>"""


def write_exhibition_pages(output, core_style, nav_style, style, video, cover, concept_portrait):
    for slug, name, year in EXHIBITIONS:
        title = f"{name} {year}"
        description = f"مشاركة شركة سعد شيخ الحدادين في معرض {title}."
        concept = film = avatar = signature = spread = opening_film = opening_script = screen = finale = viewer = viewer_script = ""
        intro = f"<p>{description}</p>"
        back_control = '<a class="circle" id="back" href="/#home" aria-label="العودة للمتجر">رجوع</a>'
        header_actions, copy_script = back_control, ""
        exhibition_style = ""
        title_accent = ' style="color:var(--syria25-bronze)"' if slug == "syria-build-2025" else ""
        if slug == "syria-build-2025":
            intro = syria_build_story(output)
            chapter_uri = asset(output, "syria-build-2025.css", (SOURCE / "syria-build-2025.css").read_bytes())
            exhibition_style = f'<link rel="stylesheet" href="{chapter_uri}">'
            viewer_uri = asset(output, "exhibition-viewer.js", (SOURCE / "exhibition-viewer.js").read_bytes())
            viewer_script = f'<script defer src="{viewer_uri}"></script>'
            viewer = """<dialog class="exhibition-viewer" id="exhibition-viewer" aria-label="عرض الصورة">
  <button type="button" class="exhibition-viewer-close" aria-label="إغلاق الصورة" autofocus>×</button>
</dialog>"""
        if slug in ("project-syria-2026", "syria-build-2025"):
            copy_uri = asset(output, "exhibition-copy-link.js", (SOURCE / "exhibition-copy-link.js").read_bytes())
            copy_script = f'<script defer src="{copy_uri}"></script>'
            header_actions = f"""<div class="exhibition-header-actions">
      <button class="share-pill exhibition-copy-link" type="button" aria-label="نسخ رابط المعرض" title="نسخ رابط المعرض">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M12 15V3m-4 4 4-4 4 4M7 10H5v11h14V10h-2"/>
        </svg>
      </button>
      {back_control}
      <output class="exhibition-copy-status" role="status" aria-live="polite"></output>
    </div>"""
        if slug == "project-syria-2026":
            intro = ""
            opening_film = project_syria_opening_film(output)
            opening_uri = asset(output, "exhibition-opening-film.js", (SOURCE / "exhibition-opening-film.js").read_bytes())
            opening_script = f'<script defer src="{opening_uri}"></script>'
            viewer_uri = asset(output, "exhibition-viewer.js", (SOURCE / "exhibition-viewer.js").read_bytes())
            viewer_script = f'<script defer src="{viewer_uri}"></script>'
            viewer = """<dialog class="exhibition-viewer" id="exhibition-viewer" aria-label="عرض الصورة">
  <button type="button" class="exhibition-viewer-close" aria-label="إغلاق الصورة" autofocus>×</button>
</dialog>"""
            avatar = project_syria_avatar(output)
            signature = project_syria_signature(output)
            team = project_syria_team(output)
            screen = project_syria_screen(output)
            finale = project_syria_finale(output)
            film = f"""<figure class="exhibition-film" aria-labelledby="exhibition-challenge-title">
  <video controls playsinline preload="none" width="512" height="910" poster="{cover}"
         src="{video}" aria-label="جولة في جناح SAAD — Project Syria 2026"></video>
  <figcaption>
    <h2 id="exhibition-challenge-title">التحدّي</h2>
    <p>أردنا أن يلتقي عالم <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa de Papel</bdi> بهويّة <bdi class="exhibition-brand-ink" lang="en" dir="ltr">SAAD</bdi> من دون أن يطغى أحدهما على الآخر. والهارموني الذي أردناه بدأ من أدقّ التفاصيل: درجة الأحمر، ملمس الأزياء، وانعكاس الضوء على القطع. حين اجتمعت، حمل المشهد روح <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa de Papel</bdi>، وكان بتوقيعنا.</p>
    {signature}
  </figcaption>
</figure>"""
            spread = f'<div class="exhibition-editorial-spread">{film}</div>'
            concept = f"""<section class="exhibition-concept" aria-labelledby="exhibition-concept-title">
  <a class="exhibition-concept-art" href="{concept_portrait}" aria-label="عرض صورة افتتاح المعرض كاملة">
    <img src="{concept_portrait}" width="760" height="950" decoding="async"
         alt="بورتريه يجمع نصف وجه ونصف قناع دالي">
  </a>
  <div class="exhibition-concept-copy">
  <h2 id="exhibition-concept-title">جناح <bdi class="exhibition-brand-ink" lang="en" dir="ltr">SAAD</bdi> بروح <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa</bdi></h2>
  <p>في حكايتنا، لم تكن المجوهرات داخل الخزنة. كانت أمام الزوّار.</p>
  <p>كانت جرأتنا أن نأخذ قطعةً نستخدمها كل يوم ونضعها في المكان الذي نخصّصه عادةً للأشياء النادرة: تحت الضوء، وحدها.</p>
  </div>
</section>
<div class="exhibition-story"><h2>كيف وُلدت الفكرة؟</h2>
  <p>بعد <a class="exhibition-history-link" href="/exhibitions/syria-build-2025/"><bdi lang="en" dir="ltr">Syria Build 2025</bdi></a>، لم نُرد أن نعود بنسخة أكبر من الجناح نفسه. كان علينا أن نفكّر خارج حدود الجناح كما عرفناه: ماذا لو لم يأتِ الزائر ليرى المعروضات فحسب، بل وجد نفسه، منذ اللحظة الأولى، داخل مشهد لم يتوقّعه؟ كان ذلك أصعب من بناء جناح أكبر، وأكثر جرأة. ومن هذا السؤال وُلدت فكرة <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa de Papel</bdi>.</p>
  <p>لم تبقَ حكاية <bdi class="exhibition-brand-ink" lang="en" dir="ltr">La Casa de Papel</bdi> على الشاشة. عند باب الجناح، كان فريقنا يؤدّي دوره في المشهد. اعتنينا بتفاصيل الأزياء، من طيّة القماش إلى القناع. وما إن رفع الزائر عينيه عن الشاشة حتى اكتشف أنّ الحكاية لم تتوقّف هناك. كانت تجري حوله.</p>
  {team}
  <p>بالأزياء أدخلنا الزوّار إلى الحكاية. لكن عند الخزنة، كان علينا أن نرويها بطريقتنا: في الحكاية الأصلية، الخزنة تحرس الذهب. فما الذي يستحقّ أن تحرسه خزنة <bdi class="exhibition-brand-ink" lang="en" dir="ltr">SAAD</bdi>؟</p>
  <p>لم نُودع فيها ذهباً. أحضرنا إلى الجناح قطعاً من مجموعاتنا المقبلة، وعرضناها أمام الزوّار قبل طرحها. كانت القطع نفسها هناك، لا صورها.</p>
  <p>وحين انزاحت الستارة، ظهر <bdi lang="en" dir="ltr">AVATAR</bdi> كأنّه خرج من مشهد خيال علمي. لكنّه لم يبقَ على الشاشة: كان أمام الزوّار، بإمكانهم أن يخاطبوه وأن يسمعوا ردّه.</p>
</div>"""
        back_script = asset(output, "exhibition-back.js", (SOURCE / "exhibition-back.js").read_bytes())
        folder = output / "exhibitions" / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | SAAD</title>
<meta name="description" content="{description}">
<link rel="canonical" href="https://saad1910.com/exhibitions/{slug}/">
<link rel="icon" href="/assets/saad-brand-icon-48.png">
<link rel="stylesheet" href="{core_style}">
<link rel="stylesheet" href="{nav_style}">
<link rel="stylesheet" href="{style}">
{exhibition_style}
<script defer src="{back_script}"></script>
{viewer_script}
{opening_script}
{copy_script}
</head>
<body>
<div class="app">
  <header class="top">
    <a class="brand" href="/#home">
      <img src="/assets/saad-gold-mark.webp" width="1089" height="996" alt="">
      <span class="brand-name">شركة سعد شيخ الحدادين</span>
    </a>
    {header_actions}
  </header>
  <main class="panel exhibition-page{' syria25-paper' if slug == 'syria-build-2025' else ''}">
    <h1><bdi lang="en" dir="ltr"{title_accent}>{title}</bdi></h1>
    {concept}
    {intro}
    {avatar}
    {spread}
    {opening_film}
    {screen}
    {finale}
  </main>
  {viewer}
</div>
</body>
</html>
""", encoding="utf-8")


HERITAGE_PHOTO_VIEWER = """<dialog id="heritage-photo-viewer" aria-label="عرض الصورة المكبّرة">
  <button type="button" class="heritage-photo-close" aria-label="إغلاق الصورة" autofocus>×</button>
  <div class="heritage-photo-content"></div>
</dialog>"""


def story_markup(story, portrait):
    opening, _, copy = story.removesuffix("</aside>").partition(">")
    copy = copy.replace(' <span aria-hidden="true">←</span>', "")
    copy, count = re.subn(r"<p>[^<]*</p>", '<p>أسّس السيد محمد خير شيخ الحدادين شركتنا في دمشق عام 1910، واتّخذ لها مقرًّا في شارع الملك فيصل، مقابل قوس المناخلية. ومن بعده، حمل ابنه <span class="heritage-majed-name">ماجد شيخ الحدادين</span> هذا الإرث، وتناقلته العائلة من جيلٍ إلى جيل.</p>', copy, count=1)
    if count != 1:
        raise ValueError("Missing homepage heritage introduction")
    return f"""{opening}>
  <div class="heritage-copy">{copy.strip()}</div>
  <div class="heritage-portrait">
    <button type="button" class="heritage-photo-open" data-heritage-photo="photo" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة ماجد شيخ الحدادين">
    <img class="heritage-original-portrait" data-personal-photo src="{portrait}" width="880" height="1036" loading="lazy" decoding="async"
         alt="ماجد شيخ الحدادين">
  </button>
  </div>
</aside>"""


def leadership_markup(portrait, philosophy, standards, executive):
    return f"""<div class="heritage-vision">
  <div class="vision-copy">
    <h2>رؤية <bdi lang="en" dir="ltr">SAAD</bdi></h2>
    <p>أن نكون المرجع الأول والرمز الأبرز للأناقة والابتكار في عالم التجهيزات الصحية الفاخرة على مستوى سوريا والمنطقة لنمنح كل مساحة نلمسها هوية استثنائية تدوم عبر الأجيال..</p>
  </div>
  <button type="button" class="heritage-photo-open" data-heritage-photo="photo" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة سعد شيخ الحدادين">
    <img data-personal-photo src="{portrait}" width="480" height="600" alt="سعد شيخ الحدادين" loading="lazy" decoding="async">
  </button>
</div>
<div class="heritage-philosophy" role="region" aria-labelledby="saad-philosophy-title" dir="rtl">
  <div class="heritage-philosophy-lead">
  <button type="button" class="heritage-photo-open" data-heritage-photo="mixer" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة الخلّاط">
    <img src="{philosophy}" width="790" height="988" alt="خلّاط أسود بقوس من الماء" loading="lazy" decoding="async">
  </button>
  <div class="heritage-philosophy-copy">
    <h2 id="saad-philosophy-title">فلسفة <bdi lang="en" dir="ltr">SAAD</bdi></h2>
    <h3>نحن لا نتبع الموضة، بل نصنعها</h3>
    <p>نؤمن في SAAD أن الأدوات الصحية ليست مجرد تفاصيل وظيفية في المنزل، بل هي قطع فنية تُضفي طابعاً من الفخامة والسكينة على المساحات اليومية.</p>
  </div>
  </div>
  <p class="heritage-philosophy-continuation">فلسفتنا تقوم على التوازن الدقيق بين أصالة الحِرفة التي ورثناها منذ أكثر من قرن، وبين جرأة التصميم المعاصر الذي يرتقي بذائقة المكان.</p>
</div>
<section class="heritage-standards" aria-labelledby="saad-standards-title" dir="rtl">
  <button type="button" class="heritage-photo-open" data-heritage-photo="standards" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة معايير SAAD">
    <img src="{standards}" width="790" height="988" alt="يدان فوق خلّاط معدني يتدفّق منه الماء" loading="lazy" decoding="async">
  </button>
  <div class="heritage-standards-copy">
    <h2 id="saad-standards-title">معايير <bdi lang="en" dir="ltr">SAAD</bdi></h2>
    <ul role="list">
      <li><strong>نقاء الخامة:</strong> ننتقي أجود المعادن والتشطيبات المقاومة للزمن لضمان أداء يدوم لسنوات.</li>
      <li><strong>فرادة التصميم:</strong> قطع حصرية مدروسة بعناية لتمنح كل زاوية في منزلك حضوراً استثنائياً.</li>
      <li><strong>التزام ما بعد البيع:</strong> ثقة نترجمها بكفالة ذهبية تمتد لخمس سنوات، وعناية ترافقك دائماً.</li>
    </ul>
  </div>
</section>
<figure class="heritage-executive-portrait">
  <button type="button" class="heritage-photo-open" data-heritage-photo="executive" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة أحمد شيخ الحدادين">
    <img data-personal-photo src="{executive}" width="1024" height="1536" alt="أحمد شيخ الحدادين" loading="lazy" decoding="async">
  </button>
</figure>
<p class="vision-executive" lang="en" dir="ltr"><strong>Ahmad Sheikh Alhadaden</strong><span>CEO</span></p>
<p class="heritage-closing" dir="rtl">إرثٌ عائلي بدأ في دمشق عام <bdi class="heritage-closing-year" dir="ltr">1910</bdi>. نحمله اليوم، وللجيل القادم أن يكتب فصله.</p>"""



def generation_portrait(output, name, filename, photo_id, width, height, caption=""):
    image = asset(output, filename, (SOURCE / filename).read_bytes())
    name = escape(name)
    return f"""<figure>
  <button type="button" class="heritage-photo-open" data-heritage-photo="{photo_id}" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة {name}">
    <img data-personal-photo src="{image}" width="{width}" height="{height}" alt="{name}" loading="lazy" decoding="async">
  </button>
  <figcaption><span>{name}</span>{caption}</figcaption>
</figure>"""


def family_generations_markup(output):
    people = (
        ('محمد خير الشيخ الحدادين', 'FOUNDER · 1910', 1086, 1448),
        ('ماجد شيخ الحدادين', 'SECOND GENERATION', 880, 1198),
        ('محمد خير شيخ الحدادين', 'THIRD GENERATION', 1086, 1448),
        ('منذر شيخ الحدادين', 'THIRD GENERATION', 1254, 1254),
    )
    cards = "\n    ".join(
        generation_portrait(output, name, f"saad-generation-{index}.jpg",
                            f"generation-{index}", width, height,
                            f'<bdi lang="en" dir="ltr">{escape(label)}</bdi>')
        for index, (name, label, width, height) in enumerate(people, start=1)
    )
    fourth = (
        ("سعد شيخ الحدادين", "saad-fourth-saad.webp", "fourth-saad", 1122, 1402),
        ("محمد نور شيخ الحدادين", "saad-fourth-mohammad-nour.webp", "fourth-nour", 1086, 1448),
        ("أحمد شيخ الحدادين", "saad-fourth-ahmad.webp", "fourth-ahmad", 864, 1536),
    )
    fourth_cards = "\n      ".join(generation_portrait(output, *person) for person in fourth)
    future = generation_portrait(output, "منذر شيخ الحدادين", "saad-future-zezooo.webp",
                                 "future-zezooo", 1254, 1254,
                                 '<bdi lang="en" dir="ltr">Zezooo</bdi>')
    return f"""<section class="heritage-generations" aria-labelledby="saad-generations-title" dir="rtl">
  <h2 id="saad-generations-title">أجيالٌ صنعت الإرث</h2>
  <p class="heritage-generations-subtitle">جذورٌ تمتد لأكثر من قرنٍ في دمشق.</p>
  <div class="heritage-generations-grid">
    {cards}
  </div>
  <section class="heritage-generation-chapter heritage-fourth" aria-labelledby="saad-fourth-title">
    <h3 id="saad-fourth-title">الجيل الرابع</h3>
    <p class="heritage-chapter-label" lang="en" dir="ltr">FOURTH GENERATION</p>
    <div class="heritage-generations-grid heritage-fourth-grid">
      {fourth_cards}
    </div>
  </section>
  <section class="heritage-generation-chapter heritage-future" aria-labelledby="saad-future-title">
    <h3 id="saad-future-title">المستقبل</h3>
    <div class="heritage-generations-grid heritage-future-grid">
      {future}
    </div>
  </section>
  <p class="heritage-generations-signature" lang="en" dir="ltr">SAAD · DAMASCUS · EST. 1910</p>
</section>"""


def latest_release(cover, mobile_covers):
    srcset = ", ".join(f"{url} {width}w" for width, url in mobile_covers)
    srcset += f", {cover} 790w"
    return f"""<div class="block latest-release">
  <h2>أحدث الإصدارات</h2>
  <a class="latest-release-link" href="{edition_url("aura")}">
    <span class="latest-release-copy">
      <strong><bdi lang="en" dir="ltr">AURA</bdi></strong>
      <span>أحدث إصدارات <bdi lang="en" dir="ltr">JAVA MIX</bdi></span>
      <span class="latest-release-cta">اكتشف التشكيلة</span>
    </span>
    <img src="{cover}" srcset="{srcset}" sizes="(max-width: 600px) 136px, 790px"
         alt="" width="790" height="988" loading="lazy" decoding="async">
  </a>
</div>"""


GOLDEN_GUARANTEE = """<aside class="golden-guarantee" aria-labelledby="golden-guarantee-title">
  <h2 id="golden-guarantee-title">كفالة <bdi lang="en" dir="ltr">SAAD</bdi></h2>
  <p>خمس سنوات من العناية</p>
  <small>تشمل كفالة SAAD الذهبية جميع منتجاتنا. نضمن جودتها وثبات ألوانها لمدة خمس سنوات، مع استبدال فوري خلال أول سنتين، وصيانة خلال السنوات الثلاث التالية.</small>
</aside>"""


def install_showcase(output, aura_cover):
    film = b"".join(part.read_bytes() for part in sorted(SOURCE.glob("la-casa-*.part")))
    if sha256(film).hexdigest() != FILM_HASH:
        raise ValueError("Incomplete exhibition film")
    video = asset(output, "saad-la-casa.mp4", film)
    cover = asset(output, "la-casa-cover.webp", (SOURCE / "la-casa-cover.webp").read_bytes())
    concept_name = "la-casa-concept-portrait.webp"
    concept_portrait = asset(output, concept_name, (SOURCE / concept_name).read_bytes())
    asset(output, "founder-portrait.webp", (SOURCE / "founder-portrait.webp").read_bytes())
    portrait_name = "majed-heritage-original-short.jpg"
    portrait = asset(output, portrait_name, (SOURCE / portrait_name).read_bytes())
    owner = asset(output, "owner-portrait.webp", (SOURCE / "owner-portrait.webp").read_bytes())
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
    cards, exhibit = picks_markup(output), exhibition_cards()
    latest_cover = asset(output, "aura-home-cover.webp", (SOURCE / "aura-home-cover.webp").read_bytes())
    mobile_covers = []
    for width in (208, 272, 408):
        name = f"aura-home-cover-{width}w.webp"
        mobile_covers.append((width, asset(output, name, (SOURCE / name).read_bytes())))
    latest = latest_release(latest_cover, mobile_covers)
    philosophy_name = "saad-philosophy-mixer-close.jpg"
    philosophy = asset(output, philosophy_name, (SOURCE / philosophy_name).read_bytes())
    standards_name = "saad-standards-mixer.jpg"
    standards = asset(output, standards_name, (SOURCE / standards_name).read_bytes())
    executive_name = "ahmad-ceo-portrait.jpg"
    executive = asset(output, executive_name, (SOURCE / executive_name).read_bytes())
    leadership = leadership_markup(owner, philosophy, standards, executive)
    generations = family_generations_markup(output)
    father_name = "saad-father-portrait.jpg"
    father = asset(output, father_name, (SOURCE / father_name).read_bytes())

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
            html, contacts = CONTACT_PANEL.subn(
                lambda panel: panel[0].removesuffix("</section>") + CUSTOMER_SERVICE + "</section>",
                html, count=1,
            )
            if not contacts and page == output / "branches" / "index.html":
                raise ValueError("Missing contact panel")
            html = HERITAGE_PAGE.sub(
                lambda section: section[0].replace(
                    '<p>واليوم يتابع سعد شيخ الحدادين مسيرة العائلة، ويختار للمجموعة تصاميم تميّزها الخامة والتفاصيل.</p>',
                    f'''<div class="heritage-family-note" dir="rtl">
  <figure class="heritage-family-portrait">
    <button type="button" class="heritage-photo-open" data-heritage-photo="photo" aria-haspopup="dialog" aria-controls="heritage-photo-viewer" aria-label="تكبير صورة منذر شيخ الحدادين">
    <img data-personal-photo src="{father}" width="1280" height="1280" alt="منذر شيخ الحدادين" loading="lazy" decoding="async">
  </button>
    <figcaption>منذر شيخ الحدادين</figcaption>
  </figure>
  <div class="heritage-family-copy">
    <h3 class="heritage-family-bridge">من مدرسة الأب إلى رؤية الابن</h3>
    <p>ومن عمل عائلته اكتسب <span class="heritage-saad-name">سعد شيخ الحدادين</span> خبرته، وعمّقها بتجاربه في عدّة بلدان، منها لبنان والإمارات، وصولًا إلى السويد.</p>
  </div>
</div>''', 1,
                ).replace(
                    '<h2>حكاية بدأت عام <bdi>1910</bdi></h2>',
                    '<h2>حكاية إرثٍ دمشقي بدأت عام <bdi>1910</bdi></h2>', 1,
                ).replace(
                    '<p>بدأت حكاية العائلة مع محمد خير شيخ الحدادين عام 1910، في تجارة الأدوات الصحية.</p>',
                    '<p>تعود جذور <bdi lang="en" dir="ltr">SAAD</bdi> إلى دمشق، حيث توارثت العائلة تجارة الأدوات الصحية جيلًا بعد جيل.</p>', 1,
                ).replace(
                    '<a href="#top-10">استكشف اختيارات <bdi>Top 10</bdi> <span aria-hidden="true">←</span></a>', "", 1,
                ).removesuffix("</section>") + leadership + generations + "</section>",
                html, count=1,
            )
            html, count = EMPTY_PICKS.subn(lambda _: cards, html, count=1)
            if not count:
                raise ValueError(f"Top 10 panel missing in {page}")
            html = html.replace('<div class="app">', f'<link rel="stylesheet" href="{style}"><script defer src="{script}"></script>{HERITAGE_PHOTO_VIEWER}<div class="app">', 1)
        elif page.parent.name not in ("bathroom-fixtures-damascus", "kitchen-mixers-damascus"):
            continue
        html = STYLESHEET.sub(async_styles, html)
        if page == output / "index.html":
            html, count = re.subn(
                r'(<link rel="stylesheet" href="/assets/storefront-gallery-strip-[^"]+\.css" media="print" data-store-style)(>)',
                r'\1 data-store-nonblocking\2',
                html,
            )
            if count != 1:
                raise ValueError("Missing homepage gallery stylesheet")
        paint = opening_paint + first_paint if page == output / "index.html" else first_paint
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + paint, 1)
        if page == output / "index.html":
            html = html.replace(
                '<body>\n', '<body>\n<button type="button" class="saad-opening-skip">تخطّي</button>\n', 1
            )
        page.write_text(html)

    home = (output / "index.html").read_text()
    core_style = CORE_STYLE.search(home)[1]
    nav_style = NAV_STYLE.search(home)[1]
    write_exhibition_pages(output, core_style, nav_style, style, video, cover, concept_portrait)

    # Replace the retired rotating-cover script's CSP authorization.
    headers = output / "_headers"
    old = "sha256-pefZ2yVZyS0o0FpxxP+i+JrRtAGvAOthzisvFYT/o6Y="
    policy = headers.read_text()
    if old not in policy:
        raise ValueError("Review storefront script policy before installing loading mark")
    headers.write_text(policy.replace(old, "sha256-" + b64encode(sha256(startup.encode()).digest()).decode()))
