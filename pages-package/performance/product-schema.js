// Retain the server-rendered ProductGroup, variant offers and rich product metadata.
const initialProductSchema = document.head.querySelector('#store-product-schema');
const initialProductData = initialProductSchema ? JSON.parse(initialProductSchema.textContent) : null;
const initialProductId = document.documentElement.dataset.javaModel || document.documentElement.dataset.screen;
let productSchemaNode = initialProductSchema;
const selectedPrices = new Map();

function holidaySchemaPrices(value, rate) {
  if (Array.isArray(value)) return value.map(item => holidaySchemaPrices(item, rate));
  if (!value || typeof value !== 'object') return value;
  const data = {...value};
  for (const key of ['price', 'lowPrice', 'highPrice']) {
    if (data[key] != null && Number.isFinite(Number(data[key]))) {
      data[key] = holidayPriceAtRate(Number(data[key]), rate);
    }
  }
  for (const key of ['offers', 'hasVariant', 'priceSpecification']) {
    if (data[key]) data[key] = holidaySchemaPrices(data[key], rate);
  }
  return data;
}

function renderProductSchema(screen) {
  const product = products[screen?.id];
  if (!product) {
    productSchemaNode?.remove();
    productSchemaNode = null;
    return;
  }
  const matchesInitial = screen.id === initialProductId && initialProductData;
  const url = new URL(product.listPath, location.origin);
  const group = screen.querySelector('[data-mixer-finish]');
  // Edition galleries historically use hashes. The corresponding canonical item has a crawlable URL.
  if (group && /^java-(aura|nova)-/.test(screen.id)) {
    const [, edition, ...model] = screen.id.split('-');
    url.pathname = '/java-mix/' + edition + '/' + model.join('-') + '/';
    url.hash = '';
  }
  const state = selectedPrices.get(screen.id);
  const rate = holidayRateForProduct(product, holidayRate);
  const data = matchesInitial
    ? (rate ? holidaySchemaPrices(initialProductData, rate) : {...initialProductData}) : {
    '@context': 'https://schema.org', '@type': 'Product', sku: screen.id, url: url.href,
    name: product.name
  };
  if (data['@type'] !== 'ProductGroup' && state) {
    const image = screen.querySelector('.product-image img');
    if (image?.getAttribute('src')) data.image = image.src;
    const heading = screen.querySelector('[data-screen-heading]')?.textContent.trim();
    if (heading && !matchesInitial) data.name = heading;
    // Keep multi-offer lists and ranges. A single offer tracks the selected unit price.
    if (!Array.isArray(data.offers) && data.offers?.['@type'] !== 'AggregateOffer') {
      if (state.price == null || !Number.isFinite(state.price)) delete data.offers;
      else {
        const offerUrl = new URL(data.url || url.href);
        if (group && javaMixPage) offerUrl.searchParams.set('color', javaMixFinish);
        data.offers = {...data.offers, '@type': 'Offer', priceCurrency: 'USD', price: state.price, url: offerUrl.href};
      }
    }
  }
  if (!productSchemaNode) {
    productSchemaNode = document.createElement('script');
    productSchemaNode.type = 'application/ld+json';
    productSchemaNode.id = 'store-product-schema';
    document.head.append(productSchemaNode);
  }
  const text = JSON.stringify(data);
  if (productSchemaNode.textContent !== text) productSchemaNode.textContent = text;
}
