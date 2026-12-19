"""Install the approved Discover SAAD cards in the homepage and Collections index."""
import re
from pathlib import Path

from collections_page import GRID, HOME_GRID
from home_showcase import asset

SOURCE = Path(__file__).with_name("discover")
PRIMARY = ("/mixers/", "/java-mix/", "/basin-mixers/", "/mixer-sets/", "/encastre/")
ANCHOR = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>.*?</a>', re.S)
ICON = (
    '<svg class="discover-icon" aria-hidden="true" focusable="false" '
    'viewBox="0 0 124 59" fill="none" stroke="currentColor" '
    'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
)
BASIN = ICON + (
    '<g transform="translate(-22 -26)">'
    '<path d="M92 50v-9q0-5-5-5H76v5h10v9M95 50H89M89 36v-7h10"/>'
    '<ellipse cx="84" cy="58.5" rx="26" ry="7.5"/>'
    '<path d="M58 59c3 15 11 23 25 23h2c14 0 22-8 25-23"/>'
    '<path d="M51 83h66" stroke="#927051" stroke-width="1.5"/>'
    '<ellipse cx="84" cy="60" rx="4" ry="1.4" stroke-width="1.3"/></g></svg>'
)
SETS = ICON + (
    '<g transform="translate(-26 -24)">'
    '<path d="M37 78V46H58V51H43V78M34 79H47M37 46V39H48"/>'
    '<path d="M78 77V43C78 30 98 30 98 43V51H93V43C93 36 83 36 83 43V77M74 79H88M87 73V65H91"/>'
    '<path d="M113 78V67H122V57Q122 51 130 51H137V56H131Q127 56 127 61V67H139V78M110 79H142M114 67V60M110 60H118M138 67V60M134 60H142"/>'
    '</g></svg>'
)
ARROW = ('<svg class="discover-arrow" aria-hidden="true" focusable="false" viewBox="0 0 40 40">'
         '<circle cx="20" cy="20" r="18.5" fill="none" stroke="#ab7f58"/>'
         '<path d="M27 20H13m6-6-6 6 6 6" fill="none" stroke="currentColor" stroke-width="1.7" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def install_discover_home(output):
    paths = {f.stem: asset(output, f"discover-{f.name}", f.read_bytes())
             for f in (SOURCE / "jewels-cover.webp", SOURCE / "java-relief.webp",
                       SOURCE / "concealed-art.svg", SOURCE / "cards.css")}
    sets_tile = (
        f'<a class="discover-tile discover-sets" href="/mixer-sets/">{SETS}'
        '<strong>أطقم<br>خلاطات</strong><small>من علامات أخرى</small></a>'
    )
    basin_tile = (
        f'<a class="discover-tile discover-basin" href="/basin-mixers/">{BASIN}'
        '<strong>خلاطات<br>المغسلة</strong><small><bdi dir="ltr" lang="en">MINI</bdi> و<bdi dir="ltr" lang="en">TOP</bdi></small></a>'
    )

    def redesign(match, *, standalone):
        cards = tuple(ANCHOR.finditer(match[2]))
        if tuple(card[1] for card in cards[:5]) != PRIMARY:
            raise ValueError("Unexpected Discover SAAD category links; no redesign applied")
        return (
            match[0][:match.start(2) - match.start(0)] + '\n'
            '<nav class="discover-grid" aria-label="تشكيلات الخلاطات">'
            '<a class="discover-jewels" href="/mixers/">'
            f'<img class="discover-jewels-photo" src="{paths["jewels-cover"]}" alt="" width="352" height="279" loading="lazy" decoding="async">'
            '<span class="discover-jewel-copy"><strong>مجوهرات <bdi lang="en" dir="ltr">SAAD</bdi></strong>'
            '<small>الخلاطات الفاخرة</small></span></a>'
            '<a class="discover-java" href="/java-mix/">'
            '<span class="discover-java-copy"><strong lang="en" dir="ltr">JAVA MIX</strong>'
            '<small>أطقم خلاطات للبيت كامل</small><small><bdi dir="ltr">5</bdi> قطع بكل موديل</small></span>'
            f'<img src="{paths["java-relief"]}" alt="" width="110" height="98" loading="lazy" decoding="async"></a>'
            + (basin_tile + sets_tile if standalone else sets_tile + basin_tile) +
            '</nav>\n'
            '<a class="collection-wide collection-wide--concealed discover-concealed" href="/encastre/">'
            f'<img class="discover-valve" src="{paths["concealed-art"]}" alt="" width="293" height="153" loading="lazy" decoding="async">'
            f'{ARROW}<span class="discover-concealed-copy"><strong>خلاطات دفن</strong>'
            '<small><span>شاورات، مغاسل وتواليت</span><bdi dir="ltr" lang="fr">ENCASTRE</bdi></small></span></a>'
            + match[2][cards[4].end():] + '</div>'
        )

    # Keep the homepage CSS URL unchanged; generate an identically styled, section-scoped
    # stylesheet for the standalone index. Both screens reference the same art assets.
    css = (SOURCE / "cards.css").read_text(encoding="utf-8")
    index_css = css.replace("#home .block > ", "#collections ").replace("#home ", "#collections ")
    index_css = index_css.replace(" > a:not(.discover-concealed) {margin-block-start:0;}",
                                  " > a:not(.discover-concealed,.antique-collection-strip) {margin-block-start:0;}")
    # The standalone Collections index shows the basin tile first in RTL order.
    old_order = '"jewel jewel sets basin"'
    if index_css.count(old_order) != 1:
        raise ValueError("Unexpected Discover SAAD tile layout")
    index_css = index_css.replace(old_order, '"jewel jewel basin sets"', 1)
    index_css += """
/* Approved wider Encastre card, standalone Collections only. */
#collections .collection-groups > a.discover-concealed {
  min-height:clamp(100px,26.5vw,120px);
}
@media (max-width:640px) {
  #collections .collection-groups > a.discover-concealed {margin-inline:-5px;}
}
#collections .discover-concealed .discover-valve {
  width:45%;object-fit:cover;object-position:center 29%;
  -webkit-mask-image:linear-gradient(to right,#000 0%,#000 85%,transparent 100%);
  mask-image:linear-gradient(to right,#000 0%,#000 85%,transparent 100%);
}
#collections .discover-concealed .discover-arrow {left:46.5%;}
#collections .discover-concealed .discover-concealed-copy {
  left:54%;right:clamp(10px,4vw,22px);top:50%;bottom:auto;transform:translateY(-50%);
}
"""
    concealed_photo = "/assets/velato-shower-brushed-rose-gold-1.webp"
    if not (output / concealed_photo.lstrip("/")).exists():
        raise ValueError("Missing approved Encastre shower photo")
    collections_style = asset(output, "discover-collections.css", index_css.encode("utf-8"))
    for page, pattern, style in (
        (output / "index.html", HOME_GRID, paths["cards"]),
        (output / "collections" / "index.html", GRID, collections_style),
    ):
        document = page.read_text(encoding="utf-8")
        document, count = pattern.subn(
            lambda match: redesign(match, standalone=pattern is GRID), document, count=1
        )
        if count != 1:
            raise ValueError(f"Expected exactly one Discover SAAD grid in {page.relative_to(output)}")
        if pattern is GRID:
            old_art = f'<img class="discover-valve" src="{paths["concealed-art"]}" alt="" width="293" height="153" loading="lazy" decoding="async">'
            new_art = f'<img class="discover-valve" src="{concealed_photo}" alt="شاور دفن روز غولد ضمن ديكور حمّام" width="1250" height="1536" loading="lazy" decoding="async">'
            if document.count(old_art) != 1:
                raise ValueError("Expected one standalone Encastre card image")
            document = document.replace(old_art, new_art, 1)
        link = f'<link rel="stylesheet" href="{style}">\n'
        page.write_text(document.replace("</head>", link + "</head>", 1), encoding="utf-8")
