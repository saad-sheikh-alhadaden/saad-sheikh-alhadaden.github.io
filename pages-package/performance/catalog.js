// Display names, paths and sort order are attached to the existing products at build time.
let orderedCatalog;
const transientFavorites = new Map();

function catalogRows() {
  return orderedCatalog ??= Object.entries(products).sort((a, b) => a[1].listOrder - b[1].listOrder);
}

function catalogLink(id, product, attribute) {
  const link = document.createElement('a');
  link.href = product.listPath;
  link.textContent = (attribute === 'saved' && product.favoriteLabel) || product.listLabel || product.name;
  link.dataset[attribute] = id;
  return link;
}

function isCatalogFavorite(product) {
  if (transientFavorites.has(product.favoriteKey)) return transientFavorites.get(product.favoriteKey);
  try {
    const current = localStorage.getItem(product.favoriteKey);
    if (current !== null) return current === '1';
    return Object.keys(product.legacyOptions || {}).some(key => localStorage.getItem('saad-saved-' + key) === '1');
  } catch { return false; }
}

function renderCatalogFavorites() {
  const items = document.createDocumentFragment();
  for (const [id, product] of catalogRows()) {
    if (isCatalogFavorite(product)) items.append(catalogLink(id, product, 'saved'));
  }
  saved.hidden = !items.childElementCount;
  emptySaved.hidden = !saved.hidden;
  saved.replaceChildren(items);
}

function paintFavorite(button, product) {
  if (!button) return;
  const favorite = isCatalogFavorite(product);
  button.textContent = favorite ? '♥' : '♡';
  button.setAttribute('aria-pressed', String(favorite));
  button.setAttribute('aria-label', (favorite ? 'إزالة من' : 'إضافة إلى') + ' المفضّلة · ' + product.name);
}

function bindCatalogFavorite(id, product, screen) {
  const button = screen?.querySelector('[data-save]');
  if (!button) return;
  button.addEventListener('click', () => {
    const next = !isCatalogFavorite(product);
    try {
      localStorage.setItem(product.favoriteKey, next ? '1' : '0');
      transientFavorites.delete(product.favoriteKey);
    } catch { transientFavorites.set(product.favoriteKey, next); }
    paintFavorite(button, product);
  });
  paintFavorite(button, product);
}

function refreshCatalogFavorites() {
  const active = document.querySelector('main > section:not([hidden])');
  if (active?.id === 'favorites') renderCatalogFavorites();
  else if (active && products[active.id]) {
    paintFavorite(active.querySelector('[data-save]'), products[active.id]);
  }
}

function renderCatalogSearch() {
  const normalize = value => value.toLowerCase().replace(/[٠-٩]/g, digit => '٠١٢٣٤٥٦٧٨٩'.indexOf(digit)).trim();
  const value = normalize(query.value);
  const items = document.createDocumentFragment();
  if (value) {
    const terms = value.split(/\s+/);
    for (const [id, product] of catalogRows()) {
      const searchable = normalize([product.search, product.name, product.listLabel].filter(Boolean).join(' '));
      if (terms.every(term => searchable.includes(term))) items.append(catalogLink(id, product, 'searchProduct'));
    }
  }
  noMatch.hidden = !value || items.childElementCount > 0;
  result.replaceChildren(items, noMatch);
  result.hidden = !value;
}
