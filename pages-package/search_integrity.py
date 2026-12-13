"""Target explicit duplicate snippets and image sitemap entries after storefront build."""
import re
from html import escape, unescape
from xml.etree import ElementTree as ET

SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE = "http://www.google.com/schemas/sitemap-image/1.1"
DESCRIPTION = re.compile(r'(<meta\s+name="description"\s+content=")([^"]+)(")', re.I)

DISTINCTIONS = {
    "floor-toilet-sofa": "كرسي كنباية أبيض، مقاس 65×47 سم.",
    "floor-toilet-sofa-black-gold": "كرسي كنباية بالأسود والذهبي، مقاس 65×47 سم.",
    "clearance-rova-piano-shower-gray": "شاور روفا بيانو باللون الرمادي.",
    "clearance-rova-piano-shower-black": "شاور روفا بيانو باللون الأسود.",
    "shower-elite": "شاور Elite.",
    "shower-lumina": "شاور Lumina.",
    "shower-pure-plus": "شاور Pure Plus.",
    "shower-hydro-nova": "شاور Hydro Nova.",
    "shower-spa-pro-titanium": "شاور Spa Pro Titanium.",
    **{f"german-{slug}-{kind}": f"التشطيب: {finish}."
       for slug, finish in (("gray", "رمادي"), ("brushed-gold", "ذهبي مفرّش"))
       for kind in ("bath-mixer", "bidet-mixer", "basin-mixer", "bar", "sprayer")},
}


SHOPPING_SNIPPETS = {
    "piano-sink-2027": "مجلى مطبخ بيانو 2027 مقاس 75×45 سم، ستانلس ستيل 304، مع شاشة حرارة تعمل بتدفّق الماء وقاعدة موبايل. شوف الصور والألوان والأسعار بمتجر سعد.",
    "granite-travertino-illuminated": "مغسلة غرانيت ترافنتينو بيج مضاءة، مقاس 60×50 أو 80×50 سم، مع رف ديكور ومراية بإضاءة لمس بثلاث درجات. شوف الصور والأسعار بمتجر سعد.",
    "kitchen-accessories": "ملحقات المجلى من سعد: غسالة كاسات تركب عحافة المجلى، حنفيات فلتر SR شكّ وجدارية، رف تنشيف قابل للطي، سلة خضار وفواكه، ولوح تقطيع. شوف الصور والأسعار.",
    "cup-washer": "غسالة أكواب (غسالة كاسات للمجلى) سوداء من متجر سعد. اشطف الكاسات والفناجين بضغطة واحدة، مع خمس نفاثات وتصريف مباشر إلى الحوض.",
    "sr-deck-kitchen-faucet": "حنفية فلتر مياه SR شكّ تركب على سطح المجلى. خط واحد لمياه الشرب، مع إمكانية وصلها بفلتر البيت. شوف الألوان والأسعار بمتجر سعد.",
    "sr-wall-kitchen-faucet": "حنفية فلتر مياه SR جدارية تركب عالحيط فوق المجلى. خط واحد لمياه الشرب، مع إمكانية وصلها بفلتر البيت. شوف الألوان والأسعار بمتجر سعد.",
    "foldable-sink-drying-rack": "رف تنشيف صحون وأكواب قابل للطي، ينفرد فوق المجلى لتصريف المياه مباشرة إلى الحوض، وينلفّ بعد الاستعمال. شوف الصورة والسعر بمتجر سعد.",
    "sink-fruit-vegetable-basket": "سلة ومصفاة خضار وفواكه توضع فوق المجلى للغسل والتصفية مباشرة في الحوض. شوف صورة سلة المجلى والسعر بمتجر سعد.",
    "kitchen-cutting-board": "لوح تقطيع للمطبخ بمقبض مدمج يسهّل حمله وشطفه فوق المجلى. شوف صورة لوح التقطيع والسعر بمتجر سعد.",
    "kitchen-3in1": "خلاط مجلى ثلاثي 3 في 1 من متجر سعد، بمصبّ مرتفع ومخرجين في رأس واحد. تصفّح التشطيبات، ومنها الرمادي وPolished Black Nickel.",
    "catalogue": "كتالوجات متجر سعد للأدوات الصحية في سوريا: مجوهرات SAAD، خلاطات JAVA MIX، الدفن، تشكيلة المطبخ، والشاورات والمغاسل والتواليتات والجاكوزي وإكسسوارات وملحقات الحمّام.",
}


def apply_search_integrity(output):
    descriptions = 0
    for slug, distinction in DISTINCTIONS.items():
        page = output / slug / "index.html"
        html = page.read_text(encoding="utf-8")
        explicit_head = html.find("</head>")
        implicit_head = html.find('<div class="app"')
        boundary = explicit_head if explicit_head >= 0 else implicit_head
        matches = list(DESCRIPTION.finditer(html, 0, max(boundary, 0)))
        if len(matches) != 1:
            raise ValueError(f"Expected one description for {slug}")
        match, = matches
        if not unescape(match[2]).startswith(distinction):
            updated = html[:match.start(2)] + escape(distinction + " ", quote=True) + html[match.start(2):]
            page.write_text(updated, encoding="utf-8")
            descriptions += 1
    for slug, snippet in SHOPPING_SNIPPETS.items():
        page = output / slug / "index.html"
        html = page.read_text(encoding="utf-8")
        boundary = html.find("</head>")
        if boundary < 0:
            boundary = html.find('<div class="app"')
        matches = list(DESCRIPTION.finditer(html, 0, max(boundary, 0)))
        if len(matches) != 1:
            raise ValueError(f"Expected one description for {slug}")
        match, = matches
        if unescape(match[2]) != snippet:
            page.write_text(html[:match.start(2)] + escape(snippet, quote=True) + html[match.end(2):], encoding="utf-8")
            descriptions += 1
    image_path = output / "product-images.xml"
    doc = ET.parse(image_path)
    root = doc.getroot()
    images, loc = f"{{{IMAGE}}}image", f"{{{IMAGE}}}loc"
    removed = 0
    for entry in root:
        seen = set()
        for img in list(entry.findall(images)):
            url = img.findtext(loc)
            if url and url in seen:
                entry.remove(img)
                removed += 1
            if url:
                seen.add(url)
    if removed:
        ET.register_namespace("", SITEMAP)
        ET.register_namespace("image", IMAGE)
        doc.write(image_path, encoding="utf-8", xml_declaration=True)
    return descriptions, removed
