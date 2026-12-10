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
  if (/^java-(aura|nova)-/.test(id)) {
    const source = attribute === 'saved' ? 'favorites' : 'search';
    const target = new URL(link.href);
    target.searchParams.set('from', source);
    link.href = target.href;
    link.addEventListener('click', event => rememberCatalogReturn(event, target, source));
  }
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

// Normalize search text only; labels, product links and model codes stay unchanged.
function normalizeCatalogSearch(value) {
  return value.toLowerCase()
    .replace(/[٠-٩۰-۹]/g, digit => String('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹'.indexOf(digit) % 10))
    .replace(/[\u0610-\u061A\u0640\u064B-\u065F\u0670]/g, '')
    .replace(/[أإآٱ]/g, 'ا')
    .replace(/\s+/g, ' ')
    .replace(/(^|[^\p{L}\p{N}])(ال)?دهبي(?=$|[^\p{L}\p{N}])/gu, '$1$2ذهبي')
    .replace(/(^|[^\p{L}\p{N}])روز[ -]جولد(?=$|[^\p{L}\p{N}])/gu, '$1روز غولد')
    .replace(/(^|[^\p{L}\p{N}])كرسي (?:تواليت|حمام) معلق(?=$|[^\p{L}\p{N}])/gu, '$1تواليت معلق')
    .replace(/(^|[^\p{L}\p{N}])(?:بكادوش|بكدوش|غرفة دوش)(?=$|[^\p{L}\p{N}])/gu, '$1غرفة شاور')
    .trim();
}

// Size searches are limited to actual basins/vanities. Prices, model codes and
// the second dimension must never satisfy an implicit width search.
const catalogBasinCategories = new Set([
  'cabinet-luxury', 'decorative-vessel-basins', 'freestanding-pedestal-basins', 'granite', 'porcelain',
]);
const catalogBasinWords = /(?:^|[^\p{L}\p{N}])(?:ال)?(?:مغسلة|مغاسل|كابينت|خزانة|جرن|اجران|basins?|vanit(?:y|ies)|cabinets?)(?=$|[^\p{L}\p{N}])/u;
const catalogSizeUnit = '(?:cm|سم|سنتيمتر|سنتي)';
const catalogSizeNumber = '\\d{1,3}(?:[.,٫]\\d{1,2})?';
const catalogDimensionPair = '(' + catalogSizeNumber + ')\\s*[x×*]\\s*(' + catalogSizeNumber + ')';
const catalogSizeValue = value => Number(value.replace(/[,٫]/g, '.'));

function parseCatalogBasinSize(value) {
  if (!catalogBasinWords.test(value)
      || /(?:^|\s)(?:ال)?(?:خلاط|خلاطات|مجلى|حنفية|mixer|faucet|kitchen)(?=\s|$)/u.test(value)) return null;
  const left = '(?<![\\p{L}\\p{N}.,٫])';
  const right = '(?![\\p{L}\\p{N}.,٫])';
  const pair = new RegExp(left + catalogDimensionPair + '(?:\\s*' + catalogSizeUnit + ')?' + right, 'u').exec(value);
  const axis = new RegExp(left + '(عرض|عمق)\\s*(' + catalogSizeNumber + ')(?:\\s*' + catalogSizeUnit + ')?' + right, 'u').exec(value);
  const single = new RegExp(left + '(' + catalogSizeNumber + ')\\s*' + catalogSizeUnit + right, 'u').exec(value);
  const match = pair || axis || single;
  if (!match) return null;
  const dimension = pair
    ? { width: catalogSizeValue(pair[1]), depth: catalogSizeValue(pair[2]) }
    : { [axis?.[1] === 'عمق' ? 'depth' : 'width']: catalogSizeValue(match[axis ? 2 : 1]) };
  const rest = (value.slice(0, match.index) + ' ' + value.slice(match.index + match[0].length))
    .replace(/(?:^|\s)(?:قياس|مقاس)(?=\s|$)/g, ' ')
    .trim().split(/\s+/).filter(term => /[\p{L}\p{N}]/u.test(term));
  return { ...dimension, terms: rest };
}

let catalogSizeTitles;
function catalogBasinDimensions(id, product) {
  if (!catalogBasinCategories.has(product.category)) return [];
  // The storefront already publishes measured cabinet titles in its share
  // metadata. Read only the title for this product, never its keyword string.
  if (!catalogSizeTitles) {
    try { catalogSizeTitles = JSON.parse(document.querySelector('[data-share-pages]').dataset.sharePages); }
    catch { catalogSizeTitles = {}; }
  }
  // Prefer typed size options where offered, otherwise use measured titles.
  const formattedPairs = '(?:' + catalogDimensionPair + '\\s*/\\s*)*'
    + catalogDimensionPair + '\\s*' + catalogSizeUnit + '(?![\\p{L}\\p{N}])';
  function extract(value) {
    const groups = normalizeCatalogSearch(value).matchAll(new RegExp(
      '(?<![\\p{L}\\p{N}.,٫])' + formattedPairs, 'gu'));
    return [...groups].flatMap(group => [...group[0].matchAll(new RegExp(catalogDimensionPair, 'g'))]
      .map(([, width, depth]) => ({ width: catalogSizeValue(width), depth: catalogSizeValue(depth) })));
  }
  const options = Object.values(product.colorLabels || {}).flatMap(extract);
  return options.length ? options : [product.name, product.listLabel, catalogSizeTitles[id]?.title]
    .filter(Boolean).flatMap(extract);
}

function catalogFerrariPriority(id, value) {
  if (!/(?:^|\s)(?:فيراري|ferrari)(?:\s|$)/u.test(value)) return 0;
  const part = /(?:^|\s)(?:راس|رؤوس|قطعة|head|heads)(?:\s|$)/u.test(value);
  return id === (part ? 'head-shower-ferrari' : 'shower-ferrari') ? 1 : 0;
}

let catalogSearchRows;

function renderCatalogSearch() {
  const value = normalizeCatalogSearch(query.value);
  const items = document.createDocumentFragment();
  if (value) {
    const sizing = parseCatalogBasinSize(value);
    const terms = sizing?.terms ?? value.split(/\s+/);
    catalogSearchRows ??= catalogRows().map(([id, product]) => [
      id, product, normalizeCatalogSearch([product.search, product.name, product.listLabel].filter(Boolean).join(' ')),
    ]);
    let firstMatch;
    for (const [id, product, searchable] of catalogSearchRows) {
      if (!terms.every(term => searchable.includes(term))) continue;
      if (sizing && !catalogBasinDimensions(id, product).some(size =>
        (sizing.width === undefined || size.width === sizing.width)
        && (sizing.depth === undefined || size.depth === sizing.depth))) continue;
      const link = catalogLink(id, product, 'searchProduct');
      if (catalogFerrariPriority(id, value)) firstMatch = link;
      else items.append(link);
    }
    if (firstMatch) items.prepend(firstMatch);
  }
  if (value && !items.childElementCount) {
    const noMatch = document.createElement('p');
    noMatch.id = 'no-match';
    noMatch.textContent = 'ما في نتائج مطابقة.';
    items.append(noMatch);
  }
  result.replaceChildren(items);
  result.hidden = !value;
}

const catalogReturnKey = 'saad-catalog-list-return';

function plainCatalogClick(event) {
  return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
}

function rememberCatalogReturn(event, target, source) {
  if (event.defaultPrevented || !plainCatalogClick(event)) return;
  const state = { source, target: target.href, page: location.href, top: scrollY, text: query.value };
  try { history.replaceState({...history.state, catalogListReturn: state}, ''); } catch {}
  try { sessionStorage.setItem(catalogReturnKey, JSON.stringify(state)); } catch {}
}

window.addEventListener('pageshow', () => {
  const state = history.state?.catalogListReturn;
  if (state?.page === location.href) {
    if (state.source === 'search') {
      query.value = state.text;
      renderCatalogSearch();
    }
    requestAnimationFrame(() => scrollTo({top: state.top, behavior: 'instant'}));
  }

  const source = new URLSearchParams(location.search).get('from');
  if (!/^\/java-mix\/(aura|nova)\/[a-z-]+\/$/.test(location.pathname)
      || (source !== 'search' && source !== 'favorites')) return;
  const back = document.getElementById('back');
  let previous;
  try { previous = JSON.parse(sessionStorage.getItem(catalogReturnKey)); } catch {}
  const canReturn = history.length > 1 && previous?.target === location.href && document.referrer
    && new URL(previous.page).href.split('#')[0] === document.referrer;
  back.href = source === 'favorites' ? '/#favorites' : '/#home';
  back.textContent = 'رجوع';
  back.setAttribute('aria-label', source === 'favorites' ? 'الرجوع للمفضّلة' : 'الرجوع لنتائج البحث');
  back.onclick = event => {
    if (!canReturn || !plainCatalogClick(event)) return;
    event.preventDefault();
    history.back();
  };
});
