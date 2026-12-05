"""Homepage-only teaser. No inventory, pricing, or checkout hooks."""
from home_showcase import asset

CARD = """<details class="saad-clearance-teaser" id="clearance-preview">
  <summary>
    <span class="saad-clearance-teaser__icon" aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13.2 12.8 20a1.6 1.6 0 0 1-2.2 0L4 13.4a1.6 1.6 0 0 1-.5-1.1V5a1.5 1.5 0 0 1 1.5-1.5h7.3a1.6 1.6 0 0 1 1.1.5L20 10.9a1.6 1.6 0 0 1 0 2.3Z"/><circle cx="8.1" cy="8.1" r="1.15"/></svg>
    </span>
    <span class="saad-clearance-teaser__copy"><strong>تصفية مختارات سعد</strong><small>قيد التجهيز</small></span>
    <svg class="saad-clearance-teaser__chevron" aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"><path d="m5 8 5 5 5-5"/></svg>
  </summary>
  <p>عم نجهّز لكم مختارات التصفية. المنتجات والأسعار رح تظهر عند افتتاح القسم.</p>
</details>"""

CSS = """#home .saad-clearance-teaser {
  margin: 0 18px 16px; border: 1px solid #6d5137;
  border-radius: 15px; color: #f3e5d4; background:
    radial-gradient(ellipse at 2% 110%,#57402580 0%,transparent 50%),
    linear-gradient(112deg,#30251a,#171410 59%);
}
#home .saad-clearance-teaser summary {
  list-style: none; display: flex; align-items: center; gap: 11px;
  min-height: 74px; padding: 11px 14px; cursor: pointer; border-radius: inherit;
}
#home .saad-clearance-teaser summary::-webkit-details-marker { display:none; }
#home .saad-clearance-teaser summary:focus-visible { outline:2px solid #efcfa5; outline-offset:3px; }
#home .saad-clearance-teaser__icon { display:grid; place-items:center; flex:0 0 36px; width:36px; height:36px;
  border-radius:50%; color:#f0c996; background:radial-gradient(circle,#be8b5855,transparent 71%); }
#home .saad-clearance-teaser__icon svg { width:21px; height:21px; filter:drop-shadow(0 0 4px #b58b5e66); }
#home .saad-clearance-teaser__copy { display:grid; gap:2px; min-width:0; flex:1; }
#home .saad-clearance-teaser__copy strong { font-size:clamp(16px,4.4vw,20px); line-height:1.35; }
#home .saad-clearance-teaser__copy small { color:#dec7a9; font-size:12px; }
#home .saad-clearance-teaser__chevron { width:16px; height:16px; flex:none; color:#d5b78d; }
#home .saad-clearance-teaser[open] .saad-clearance-teaser__chevron { transform:rotate(180deg); }
#home .saad-clearance-teaser p { color:#e0d4c7; margin:0 14px; padding:9px 0 13px;
  border-top:1px solid #9a795440; font-size:13px; line-height:1.7; }
"""

def install_home_clearance(output):
    page = output / "index.html"
    document = page.read_text(encoding="utf-8")
    anchor = '</a><div class="block latest-release">'
    if (document.count(anchor) != 1
        or document.count('</head>') != 1
        or 'id="clearance-preview"' in document):
        raise ValueError("Expected one homepage teaser insertion point")
    section = document[document.index('<section id="home">'):document.index('<section class="panel" id="collections"')]
    if anchor not in section or not section.split(anchor, 1)[0].rstrip().endswith('</span>') or 'class="top-ten-entry"' not in section:
        raise ValueError("Expected the homepage Top 10 before the insertion point")
    css = asset(output, "home-clearance-teaser.css", CSS.encode())
    document = document.replace('</head>', f'<link rel="stylesheet" href="{css}" data-clearance-teaser-css>\n</head>', 1)
    document = document.replace(anchor, '</a>\n' + CARD + '\n<div class="block latest-release">', 1)
    page.write_text(document, encoding="utf-8")
