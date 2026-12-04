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
.steel-grade-picker legend { padding:0; margin:0 0 .55rem; font-size:.93rem; font-weight:650; color:#e7d8c0; }
.steel-grade-choices { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.55rem; }
.steel-grade-choices label { position:relative; cursor:pointer; display:block; min-inline-size:0; }
.steel-grade-choices input { position:absolute; inset:0; opacity:0; width:100%; height:100%; margin:0; cursor:pointer; }
.steel-grade-face { min-height:46px; display:flex; align-items:center; justify-content:center; gap:.45rem;
  border:1px solid #62523f; border-radius:11px; background:#1b1814; color:#d5c8b6; }
.steel-grade-face svg { opacity:.7; }
.steel-grade-face bdi { font-weight:700; letter-spacing:.075em; font-variant-numeric:tabular-nums; }
.steel-grade-choices input:checked + .steel-grade-face { border-color:#c49a65;
  background:linear-gradient(125deg,#2c2118,#211a14); color:#f4dfbb; }
.steel-grade-choices input:focus-visible + .steel-grade-face { outline:2px solid #f4dfbb; outline-offset:3px; }
#kitchen-sinks .steel-from { color:#e2caaa; font-size:.75rem; margin-inline-start:.35em; }
#kitchen-sinks .hero-industrial-sink .mixer-product-copy small { color:#b9a891; }
"""
