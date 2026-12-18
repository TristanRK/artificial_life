// Compile the same map module the browser uses, then check the raw pixel buffer.
const assert = require("node:assert/strict");
const js = require("typescript").transpileModule(
  require("fs").readFileSync(__dirname + "/map.ts", "utf8"),
  { compilerOptions: { module: 1, target: 9 } },
).outputText;
const api = {};
new Function("exports", js)(api);
global.ImageData = class {
  constructor(n) {
    this.data = new Uint8ClampedArray(n * n * 4);
  }
};
let pixels;
const render = api.renderer({
  getContext: (name) =>
    name === "2d" ? { putImageData: (image) => (pixels = image.data) } : null,
});
const frame = { fields: new Float32Array(4 * 9), cfg: { n: 3 }, fork: null };
function colour(p, scale = api.range(0)) {
  frame.fields.fill(p, 18, 27);
  const data = api.prepare(frame, 0, scale, 1);
  render(frame, 0, data.fractions);
  return [...pixels.slice(0, 3)];
}
const colors = [80, 40, 26, 16, 4, 0].map((x) => colour(x));
assert.equal(new Set(colors.map(String)).size, 6);
assert.deepEqual(colour(150), colour(100));
assert.deepEqual(colour(0), [225, 187, 130]);
colour(40);
const auto = api.prepare(frame, 0, { mode: "Automatic" }, 1);
assert.equal(auto.lo, 0);
assert.equal(auto.hi, 100);
frame.fields.fill(40, 27);
assert.equal(api.prepare(frame, 8, api.range(8), 1).fractions[0], 0.5);
colour(16);
assert.equal(api.values(frame, 8)[0], -24);
console.log(
  "High biomass decline, saturation, uniform range and reference checks passed",
  colors,
);
