"""Trim unrelated collection markup from the pilot storefront pages."""
from hashlib import sha256
import json
import re

PILOTS = ('java-mix-cube-kitchen-mixer', 'kitchen-mixers')
COLLECTIONS = (
    'decorative-vessel-basins', 'cabinet-luxury', 'porcelain', 'granite',
    'concealed-accessory', 'wall-toilets', 'stand-toilets', 'grohe',
)


def slim_cube_product_page(output):
    for route in PILOTS:
        trim_collections(output, output / route / 'index.html')


def trim_collections(output, target):
    page = target.read_text()
    home = (output / 'index.html').read_text()
    for section in COLLECTIONS:
        if f'id="{section}"' not in home:
            raise ValueError(f'Missing homepage fallback for {section}')
        pattern = rf'<section\b[^>]*\bid="{section}"[^>]*>.*?</section>'
        page, count = re.subn(pattern, '', page, count=1, flags=re.S)
        if count != 1:
            raise ValueError(f'Missing pilot page section {section}')

    # Bookmarked in-page collection links still open the same collection.
    script = f'''(() => {{
  const collections = new Set({json.dumps(COLLECTIONS)});
  const openCollection = () => {{
    if (collections.has(location.hash.slice(1))) location.replace('/' + location.hash);
  }};
  window.addEventListener('hashchange', openCollection);
  openCollection();
}})();
'''
    digest = sha256(script.encode()).hexdigest()[:12]
    asset = f'/assets/cube-collection-links-{digest}.js'
    (output / asset.lstrip('/')).write_text(script)
    target.write_text(page.replace('</title>', f'</title><script defer src="{asset}"></script>', 1))
