const fs = require("node:fs");
const vm = require("node:vm");
const data = fs.readFileSync(process.argv[2], "utf8");
const start = data.indexOf("const products = {");
const end = data.indexOf("\n};", start);
if (start < 0 || end < 0) throw new Error("Product catalog not found");
const records = vm.runInNewContext("(" + data.slice(data.indexOf("{", start), end + 2) + ")", {}, {timeout: 1000});
const clean = {};
for (const [sku, p] of Object.entries(records)) {
  const variants = new Set([...Object.keys(p.images ?? {}), ...Object.keys(p.prices ?? {}), p.defaultColor].filter(Boolean));
  const prices = {};
  for (const variant of variants) {
    if (p.prices?.[variant] === null) continue;
    const price = p.prices?.[variant] ?? p.price;
    if (Number.isFinite(price) && price > 0) prices[variant] = price;
  }
  if (Object.keys(prices).length) {
    const name = p.bundleName || p.listLabel || p.name;
    if (typeof name !== "string" || !name.trim()) throw new Error("Missing catalog name: " + sku);
    const images = Object.fromEntries(Object.keys(prices).flatMap(variant => {
      const image = p.images?.[variant];
      return typeof image === "string" && image.startsWith("/assets/") ? [[variant,image]] : [];
    }));
    clean[sku] = {prices, name, images, ...(process.argv.includes('--include-path') ? {path:p.listPath} : {}), final: !!p.finalClearancePrice, one: p.maxOrderQuantity === 1,
      ...(Number.isInteger(p.maxDiscountRate) ? {maxDiscountRate: p.maxDiscountRate} : {})};
  }
}
if (Object.keys(clean).length < 300) throw new Error("Incomplete price catalog");
process.stdout.write(JSON.stringify(clean));
