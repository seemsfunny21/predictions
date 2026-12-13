"use strict";
const fs = require("fs"), path = require("path"), crypto = require("crypto"), assert = require("assert");
const root = __dirname;
const src = fs.readFileSync(path.join(root, "shop-art.js"), "utf8");
const SHOP_ART = new Function(src + ";return SHOP_ART;")();
const codes = Object.keys(SHOP_ART);
assert(codes.length >= 122, "expected at least 122 shop images, got " + codes.length);
const hashes = new Set();
for (const [code, rel] of Object.entries(SHOP_ART)) {
  assert.strictEqual(rel, "./images/shop/" + code + ".svg", code);
  const file = path.join(root, rel);
  assert(fs.existsSync(file), "missing " + rel);
  const body = fs.readFileSync(file, "utf8");
  assert(body.includes("<svg") && body.includes('viewBox="0 0 480 480"'), code);
  assert(body.length < 120000, code + " too large");
  assert(body.includes("data:image/webp;base64,"), code + " must embed a real photo");
  hashes.add(crypto.createHash("sha256").update(body).digest("hex"));
}
assert.strictEqual(hashes.size, codes.length, "shop images must be unique per item");
for (const prefix of ["background_", "effect_", "frame_", "color_", "trophy_"])
  assert(codes.filter(c => c.startsWith(prefix)).length >= 17, prefix);
for (const code of ["seasonal_halloween", "donation_legend", "title_custom", "gift_general_coffee", "gift_general_chocolate"])
  assert(SHOP_ART[code], code);
const app = fs.readFileSync(path.join(root, "app.js"), "utf8");
assert(app.includes("function shopArt(code)") && app.includes("hasItemArt(i)"), "app integration");
const index = fs.readFileSync(path.join(root, "index.html"), "utf8");
assert(index.includes("shop-art.js"), "index loads shop-art");
const catalogSrc = fs.readFileSync(path.join(root, "photo-catalog.js"), "utf8");
const PRODUCT_PHOTOS = new Function(catalogSrc + ";return PRODUCT_PHOTOS;")();
const sources = Object.values(PRODUCT_PHOTOS).map(p => p.source);
assert.strictEqual(new Set(sources).size, sources.length, "no duplicate photo sources in shop");
for (const code of codes) assert(PRODUCT_PHOTOS[code] && PRODUCT_PHOTOS[code].source, code + " credit");
console.log("shop-art.test.cjs OK", codes.length, "unique real photos,", sources.length, "catalog entries, no duplicates");
