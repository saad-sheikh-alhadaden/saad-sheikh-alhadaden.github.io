"""Presentation and position-preserving navigation for the two basin collections."""
from pathlib import Path
import json
import re
from urllib.parse import urlsplit

from goccia_products import get_panel, replace_once, schema_tag, dump
from home_showcase import asset

GROUP_LABELS = {
    "خلاطات مغسلة قصيرة": "خلاطات مغسلة ميني",
    "خلاطات مغسلة مرتفعة": "خلاط مغسلة توب",
}
RETURN_TAG = re.compile(r'<script defer src="/assets/basin-section-return-[a-f0-9]+\.js"></script>')
CARDS = re.compile(r'<a class="hero mixer-product" href="([^"]+)">.*?</a>', re.S)
LANDING_CARDS = re.compile(r'<a class="basin-category-card" href="([^"]+)">.*?</a>', re.S)
JSON_LD = re.compile(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)

CSS = """
section[data-basin-height-parent] .product-info > .basin-batch-colors {
  display:flex; align-items:center; flex-wrap:wrap; gap:.3rem .6rem;
  padding:0; margin:.6rem 0 .85rem; border:0; background:none;
}
section[data-basin-height-parent] .basin-batch-colors > .goccia-finish-heading {
  margin:0; color:#65533a; font-weight:650; font-size:.88rem;
}
section[data-basin-height-parent] .basin-batch-colors > .goccia-swatches {
  display:flex; align-items:center; flex-wrap:wrap; gap:.3rem; padding:0; margin:0;
}
section[data-basin-height-parent] .basin-batch-colors .goccia-swatch {
  display:inline-flex; flex-direction:row; align-items:center; gap:.35rem; min-width:0;
  min-height:36px; padding:.3rem .5rem; border:1px solid #b5a58b;
  border-radius:999px; background:transparent; color:#30271b;
  font-size:.75rem; line-height:1.15;
}
section[data-basin-height-parent] .basin-batch-colors .goccia-swatch[aria-pressed=true] {
  border-color:#553d22; box-shadow:inset 0 0 0 1px #553d22;
}
section[data-basin-height-parent] .basin-batch-colors .goccia-dot {
  width:.87rem; height:.87rem; flex:none; margin:0; border:1px solid #756858; box-shadow:none;
}
section[data-basin-height-parent] .basin-batch-colors.is-single .goccia-swatch {
  padding:0; min-height:0; border:0; box-shadow:none;
}
section[data-basin-height-parent] .product-info > .basin-warranty {
  display:grid; gap:.25rem; padding:.8rem 0 0; margin:.9rem 0 0;
  border:0; border-top:1px solid #c0aa8c; background:none; border-radius:0;
}
"""

RETURN_JS = """
(() => {
  const section = document.querySelector("[data-basin-height-parent]");
  const back = document.getElementById("back");
  if (!section || !back) return;
  const root = "/basin-mixers/";
  const group = section.dataset.basinHeightParent;
  const isList = section.id === "basin-mixers";
  const listPath = isList ? location.pathname : group;
  const key = "saad-basin-list:" + listPath;
  const previous = document.referrer ? new URL(document.referrer) : null;

  function read() {
    try {
      const record = JSON.parse(sessionStorage.getItem(key));
      return record && Date.now() - record.at < 60 * 60 * 1000 ? record : null;
    } catch { return null; }
  }
  function save(record) {
    try { sessionStorage.setItem(key, JSON.stringify(record)); } catch {}
  }
  const ordinaryClick = (event) => event.button === 0 && !event.altKey && !event.ctrlKey &&
    !event.metaKey && !event.shiftKey && !event.defaultPrevented;

  function sync() {
    if (section.hidden) return;
    back.href = group;
    back.setAttribute("aria-label", isList ? "العودة لخلاطات المغسلة" : "العودة للموديلات");
  }
  sync();
  addEventListener("hashchange", sync);
  addEventListener("pageshow", sync);

  if (isList) {
    section.addEventListener("click", event => {
      const card = event.target.closest("a.mixer-product");
      if (!card || !ordinaryClick(event) || card.origin !== location.origin) return;
      save({product:card.pathname, offset:card.getBoundingClientRect().top, y:scrollY,
            at:Date.now(), returning:false});
    });
    function restore(event) {
      const record = read();
      const nativeBack = event.persisted ||
        performance.getEntriesByType("navigation")[0]?.type === "back_forward";
      if (!record || (!record.returning && !nativeBack)) return;
      if (!Number.isFinite(record.offset) || !Number.isFinite(record.y)) return;
      const card = [...section.querySelectorAll("a.mixer-product")].find(a => a.pathname === record.product);
      if (!card) return;
      save({...record,returning:false});
      requestAnimationFrame(() => requestAnimationFrame(() => {
        if (section.hidden) return;
        const y = scrollY + card.getBoundingClientRect().top - record.offset;
        window.scrollTo({top:Math.max(0,y),behavior:"instant"});
      }));
    }
    addEventListener("pageshow", restore);
    return;
  }

  back.addEventListener("click", event => {
    if (section.hidden || !ordinaryClick(event) || !group.startsWith(root)) return;
    const record = read();
    if (record?.product !== location.pathname ||
        previous?.origin !== location.origin || previous.pathname !== group) return;
    save({...record,returning:true});
    if (history.length > 1) {
      event.preventDefault();
      history.back();
    }
  });
})();
"""

def labels(value):
    for before, after in GROUP_LABELS.items():
        value = value.replace(before,after)
    return value


def reorder_schema(document, routes):
    order = {p:i for i,p in enumerate(routes)}
    def update(match):
        data = json.loads(match[2])
        if not isinstance(data, dict) or data.get("@type")!="CollectionPage":
            return match[0]
        listing = data.get("mainEntity",{})
        items = listing.get("itemListElement",[])
        def path(item):
            return urlsplit(item.get("url") or item.get("item") or "").path
        if not items or {path(i) for i in items}!=set(order):
            return match[0]
        items.sort(key=lambda i:order[path(i)])
        for i,item in enumerate(items,1):
            item["position"]=i
        return match[1]+dump(data)+match[3]
    return JSON_LD.sub(update,document)


def replace_card_sequence(panel, pattern, paths):
    matches=list(pattern.finditer(panel))
    before = {m[1]:m[0] for m in matches}
    if set(paths)!=set(before) or len(matches)!=len(paths):
        raise ValueError("Unexpected basin card layout")
    start,end=matches[0].start(),matches[-1].end()
    return panel[:start]+"".join(before[p] for p in paths)+panel[end:]


def polish_basin(out):
    script = asset(out,"basin-list-navigation.js",RETURN_JS.encode())
    styles = asset(out,"basin-detail-compact.css",CSS.encode())
    product_paths = {}
    root_file = out / "basin-mixers/index.html"
    document = labels(root_file.read_text())
    panel = get_panel(document,"basin-mixers")
    order = ["/basin-mixers/short/","/basin-mixers/tall/"]
    panel_new = replace_card_sequence(panel,LANDING_CARDS,order)
    root_file.write_text(reorder_schema(replace_once(document,panel,panel_new),order))
    for group in ("tall","short"):
        target = out / "basin-mixers" / group / "index.html"
        s = labels(target.read_text())
        panel = get_panel(s,"basin-mixers")
        order = [m[1] for m in CARDS.finditer(panel)]
        if group=="tall":
            order.remove("/tall-goccia/")
            order.insert(2,"/tall-goccia/")
            bronze = {"/basin-antique-05/", "/basin-c-037/", "/basin-antique-06/", "/basin-antique-07/"}
            if not bronze.issubset(order):
                raise ValueError("Missing card from the tall bronze grouping")
            order = [route for route in order if route not in bronze] + [route for route in order if route in bronze]
            s = replace_once(s,panel,replace_card_sequence(panel,CARDS,order))
            s = reorder_schema(s,order)
            # Start the four bronze cards together on a fresh grid row.
            s = replace_once(s, '<meta charset="utf-8">',
                '<meta charset="utf-8">\n<style>'
                '#basin-mixers a.mixer-product[href="/basin-antique-05/"]{grid-column-start:1}'
                '</style>')
        s,n = RETURN_TAG.subn(f'<script defer src="{script}"></script>',s)
        if n!=1:
            raise ValueError("Expected one basin return script in category")
        target.write_text(s)
        for route in order:
            product_paths[route.strip("/")] = group

    for slug,group in product_paths.items():
        target = out / slug / "index.html"
        s = labels(target.read_text())
        panel = get_panel(s,slug)
        body=panel
        if 'class="basin-batch-colors"' not in body:
            body,n=re.subn(
                r'(<p class="goccia-finish-heading"[^>]*>.*?</p>\s*<div class="goccia-swatches"[^>]*>.*?</div>)',
                r'<div class="basin-batch-colors">\1</div>',body,count=1,flags=re.S)
            if n!=1:
                raise ValueError(f"Missing color box for {slug}")
        if len(re.findall(r'<button[^>]*class="goccia-swatch"[^>]*\bdata-color=',body))==1:
            body=replace_once(body,'class="basin-batch-colors"','class="basin-batch-colors is-single"')
            body,n=re.subn(r'(<p class="goccia-finish-heading"[^>]*>).*?</p>',
                           lambda m:m[1]+"اللون:</p>",body,count=1,flags=re.S)
            if n!=1:
                raise ValueError(f"Missing color label for {slug}")
        if slug == "basin-5109":
            # Use the same storefront finish picker as Cobra, without
            # changing the existing color values or gallery bindings.
            def use_standard_finish_picker(match):
                buttons = re.sub(
                    r'<button type="button" class="goccia-swatch" data-color="([^"]+)"[^>]* aria-pressed="(true|false)">.*?</button>',
                    lambda m: (f'<button type="button" class="option" data-color="{m[1]}" '
                               f'aria-pressed="{m[2]}">{m[1]}</button>'),
                    match[1], flags=re.S,
                )
                if buttons.count('class="option"') != 3 or 'goccia-swatch' in buttons:
                    raise ValueError(f"Expected three finish options for {slug}")
                return '<p>اختر اللون</p><div class="options" aria-label="الألوان">' + buttons + '</div>'

            body,n=re.subn(r'<div class="basin-batch-colors"><p class="goccia-finish-heading"[^>]*>.*?</p>'
                           r'<div class="goccia-swatches"[^>]*>(.*?)</div></div>',
                           use_standard_finish_picker,body,count=1,flags=re.S)
            if n!=1:
                raise ValueError(f"Missing original finish controls for {slug}")
        warranty,=re.findall(r'<div class="warranty">.*?</div>',body,re.S)
        body=replace_once(body,warranty,"")
        body,n=re.subn(r'<p class="product-description">.*?</p>',
            lambda m:m[0]+warranty.replace('class="warranty"','class="warranty basin-warranty"',1),
            body,count=1,flags=re.S)
        if n!=1:
            raise ValueError(f"Missing product description for {slug}")
        if 'class="category"><a href="/basin-mixers/">' in body:
            body=replace_once(body,'class="category"><a href="/basin-mixers/">خلاطات مغسلة</a>',
                        f'class="category"><a href="/basin-mixers/{group}/">{GROUP_LABELS["خلاطات مغسلة مرتفعة" if group=="tall" else "خلاطات مغسلة قصيرة"]}</a>')
        s=replace_once(s,panel,body)
        s,n=RETURN_TAG.subn(f'<script defer src="{script}"></script>',s)
        if n!=1:
            raise ValueError(f"Missing return helper for {slug}")
        s=replace_once(s,'<meta charset="utf-8">',f'<meta charset="utf-8">\n<link rel="stylesheet" href="{styles}">')
        target.write_text(s)
