"""Arabic names and mounting details shared by the product page and its gallery."""
from html import escape
import re

EDITION_NAMES = {"aura": "أورا", "cube": "كيوب", "nova": "نوفا"}
FINISH_NAMES = {
    "CHROME": "كروم", "BLACK": "أسود", "GRAY": "رمادي", "GOLD": "ذهبي",
    "BRUSHED GOLD": "ذهبي مفرّش", "ROSE GOLD": "روز غولد",
    "BLACK & CHROME": "أسود وكروم", "BLACK & ROSE GOLD": "أسود وروز غولد",
    "CHROME & ROSE GOLD": "كروم وروز غولد", "Polished Black Nickel": "نيكل أسود لامع",
}
TYPES = {
    "basin": "خلاط مغسلة شك", "bath": "خلاط بانيو جداري", "toilet": "خلاط تواليت جداري",
    "kitchen": "خلاط مجلى شك", "wall-kitchen": "خلاط مجلى جداري",
}
DESCRIPTIONS = {
    "aura": {
        "basin": "خلاط مغسلة من النحاس يركب على سطح المغسلة، بمقبض مفتوح وفوهة بحواف ناعمة.",
        "bath": "خلاط حمام نحاسي يركب على الحائط فوق البانيو، بمقبض أورا المفتوح ومحوّل بين فوهة البانيو والدش.",
        "toilet": "خلاط تواليت من النحاس يركب على الحائط، بمقبض مفتوح ومخرج سفلي لوصل الخرطوم.",
        "kitchen": "خلاط مطبخ نحاسي يركب على سطح المجلى. تجمع أورا بين الرقبة المقوّسة والمقبض الجانبي المفتوح.",
        "wall-kitchen": "خلاط مطبخ نحاسي يركب على الحائط فوق المجلى، برقبة مقوّسة ومقبض أورا المفتوح.",
    },
    "cube": {
        "basin": "خلاط مغسلة شك من النحاس بتصميم كيوب اليميني. يركب على سطح المغسلة، بجسم مربّع وفوهة مستقيمة.",
        "bath": "خلاط حمام نحاسي يركب على الحائط فوق البانيو، بفوهة مستقيمة ومحوّل بين البانيو والدش.",
        "toilet": "خلاط تواليت من النحاس يركب على الحائط، بجسم هندسي ومقبض مسطّح ومخرج سفلي لوصل الخرطوم.",
        "kitchen": "خلاط مطبخ نحاسي يركب على سطح المجلى، بقاعدة مربّعة وفوهة مسطّحة تمتد فوق الحوض.",
        "wall-kitchen": "خلاط مطبخ نحاسي يركب على الحائط فوق المجلى. تجمع كيوب بين جسم هندسي ورقبة مرتفعة منحنية.",
    },
    "nova": {
        "basin": "خلاط مغسلة من النحاس يركب على سطح المغسلة. تتبع الفوهة انحناءة مقبض نوفا في تصميم متناسق.",
        "bath": "خلاط حمام نحاسي يركب على الحائط فوق البانيو، بمقبض مستدير الحواف ومحوّل بين فوهة البانيو والدش.",
        "toilet": "خلاط تواليت من النحاس يركب على الحائط، بمقبض مستدير الحواف ومخرج سفلي لوصل الخرطوم.",
        "kitchen": "خلاط مطبخ نحاسي يركب على سطح المجلى، برقبة عالية مقوّسة ومقبض جانبي مستدير الحواف.",
        "wall-kitchen": "خلاط مطبخ نحاسي يركب على الحائط فوق المجلى، برقبة مقوّسة ومقبض أمامي مستدير الحواف.",
    },
}


def item_type(edition, model):
    if model == "basin" and edition == "cube":
        return "خلاط مغسلة مربع"
    return TYPES[model]


def item_name(edition, model, finish=""):
    parts = [item_type(edition, model)]
    if finish:
        parts.append(FINISH_NAMES[finish])
    return " ".join(parts) + " – " + EDITION_NAMES[edition]


def describe_panels(page, items):
    def replace(match):
        if match[1] not in items:
            return match[0]
        edition, model, default = items[match[1]]
        name = item_name(edition, model, default)
        heading = (item_type(edition, model) + ' <span data-java-finish-ar>' + FINISH_NAMES[default]
                   + '</span> – ' + EDITION_NAMES[edition])
        panel = re.sub(r'(<h([12]) data-screen-heading>).*?</h\2>', lambda m: m[1] + heading + f'</h{m[2]}>',
                       match[0], count=1)
        panel = re.sub(r'(<img [^>]*?alt=")[^"]*', lambda m: m[1] + escape(name), panel, count=1)
        # Two source panels already include a general mounting description.
        panel = re.sub(r'<div class="product-summary"><p class="product-description"[^>]*>[^<]*</p></div>', '', panel, count=1)
        description = (f'<div class="product-summary"><p class="product-description java-item-description" lang="ar" dir="rtl">'
                       f'{DESCRIPTIONS[edition][model]}</p></div>')
        return panel.replace('<div class="warranty">', description + '<div class="warranty">', 1)
    return re.sub(r'<section id="(java-[^"]+)"[^>]*>.*?</section>', replace, page, flags=re.S)
