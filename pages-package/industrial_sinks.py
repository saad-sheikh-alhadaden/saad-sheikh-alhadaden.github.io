"""Owner-supplied industrial sink catalogue data, in USD before promotions."""

GRADES = ("201", "304")
# (asset key, customer-facing finish, Arabic alt label, swatch)
FINISHES = (
    ("chrome", "CHROME", "كروم", "linear-gradient(135deg,#797c80,#f5f4f2,#9a9da0)"),
    ("gray", "GRAY", "رمادي", "#666769"),
    ("black", "BLACK", "أسود", "#202124"),
    ("gold", "GOLD", "ذهبي", "linear-gradient(135deg,#905a13,#e8ba5b,#986618)"),
    ("rose-gold", "ROSE GOLD", "روز غولد", "linear-gradient(135deg,#9e6351,#e8b39e,#ae745f)"),
)
MODELS = {
    "60x45": ("CHROME", (35, 45, 45, 60, 60), (60, 70, 70, 75, 75)),
    "70x50": ("GRAY", (50, 60, 60, 65, 65), (75, 80, 80, 85, 85)),
    "80x50": ("GOLD", (60, 70, 70, 75, 75), (85, 90, 90, 100, 100)),
    "85x50": ("ROSE GOLD", (65, 75, 75, 80, 80), (100, 110, 110, 125, 125)),
}

def slug(size):
    return f"industrial-stainless-steel-sink-{size}"

def product_prices(rows):
    return {f"{grade}|{label}": amount
            for grade, row in zip(GRADES, rows, strict=True)
            for (_, label, _, _), amount in zip(FINISHES, row, strict=True)}

STAINLESS = {slug(size): (size, cover, product_prices(rows))
             for size, (cover, *rows) in MODELS.items()}

GRADE_CSS = """
.steel-grade-picker { border:0; margin:.9rem 0 1rem; padding:0; min-inline-size:0; }
.steel-grade-picker legend { padding:0; margin:0 0 .55rem; font-size:.93rem; font-weight:650; color:#614c34; }
.steel-grade-choices { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.55rem; }
.steel-grade-choices label { position:relative; cursor:pointer; display:block; min-inline-size:0; }
.steel-grade-choices input { position:absolute; inset:0; opacity:0; width:100%; height:100%; margin:0; cursor:pointer; }
.steel-grade-face { position:relative; min-height:50px; display:flex; align-items:center;
  justify-content:center; gap:.4rem; box-sizing:border-box; padding:0 1.65rem; border:1px solid #aa9578;
  border-radius:12px; background:#f6eee1; color:#614b36; }
.steel-grade-face svg { opacity:.8; flex:none; }
.steel-grade-face bdi { font-weight:750; letter-spacing:.075em; font-variant-numeric:tabular-nums; }
.steel-grade-face::after { content:""; position:absolute; inset-inline-end:.65rem; width:15px; height:15px;
  box-sizing:border-box; border:1px solid #a68d70; border-radius:50%; pointer-events:none; }
.steel-grade-choices input:checked + .steel-grade-face { border:2px solid #c28a49;
  box-shadow:0 0 0 1px #8b5a2a; background:#322418; color:#ffe6bb; }
.steel-grade-choices input:checked + .steel-grade-face::after { content:"✓"; display:grid; place-items:center;
  border-color:#efd19b; background:#efd19b; color:#332115; font:800 11px/1 system-ui,sans-serif; }
.steel-grade-choices label:focus-within .steel-grade-face { position:relative; }
.steel-grade-choices input:focus-visible + .steel-grade-face { outline:2px solid #f4dfbb; outline-offset:3px; }
[id^="industrial-stainless-steel-sink-"] .piano-size { display:flex; flex-wrap:wrap; gap:.45rem;
  justify-content:space-between; align-items:center; margin:.9rem 0 .7rem; }
[id^="industrial-stainless-steel-sink-"] .piano-size > :is(bdi,.piano-material) { display:inline-flex; gap:.38em;
  align-items:center; padding:.32rem .62rem; color:#4a3418; background:#f7eedc;
  border:1px solid #a68a56; border-radius:.42rem; font-size:.86rem; white-space:nowrap; }
[id^="industrial-stainless-steel-sink-"] .piano-features { border-block-start:1px solid #b9a485;
  margin-block-start:1.3rem; padding-block-start:1rem; }
[id^="industrial-stainless-steel-sink-"] .piano-features h2 { font-size:1.18rem; margin:0 0 .55rem; }
[id^="industrial-stainless-steel-sink-"] .piano-features ul { padding-inline-start:1.2rem; line-height:1.75; }
[id^="industrial-stainless-steel-sink-"] .product-info .goccia-swatches { grid-template-columns:repeat(5,minmax(0,1fr)); }
[id^="industrial-stainless-steel-sink-"] .product-info .goccia-swatch > bdi { font-size:clamp(.53rem,2.4vw,.68rem); }
.steel-price-block .price-tag { margin:.2rem 0; }
#kitchen-sinks .steel-from { color:#e2caaa; font-size:.75rem; margin-inline-start:.35em; }
#kitchen-sinks .hero-industrial-sink .mixer-product-copy small { color:#b9a891; }
"""
