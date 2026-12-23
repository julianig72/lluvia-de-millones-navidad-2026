const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync("index.html", "utf8");
const start = html.indexOf("    function heatSigma(amount) {");
const end = html.indexOf("    function renderHeat(points) {", start);
assert.ok(start >= 0 && end > start, "No se encuentra el renderizador de calor");
const { heatSigma, paintHeat } = vm.runInNewContext(
  `${html.slice(start, end)}; ({ heatSigma, paintHeat })`
);

for (const amount of [6000, 60000, 600000, 20000000, 200000000, 800000000]) {
  const ratio = (heatSigma(amount * 2) / heatSigma(amount)) ** 2;
  assert.ok(Math.abs(ratio - 2) < 1e-12, "Doble importe debe producir doble área");
}

function render(points) {
  let pixels;
  const context = {
    createImageData: (width, height) => ({ data: new Uint8ClampedArray(width * height * 4) }),
    putImageData: image => { pixels = image.data; }
  };
  paintHeat({ width: 600, height: 600, getContext: () => context }, points);
  return pixels;
}
function point(amount) {
  return { centerX: 300, centerY: 300, amount, sigma: heatSigma(amount) * 5 };
}
const small = render([point(10000000)]);
const large = render([point(40000000)]);
const area = pixels => pixels.filter((_, index) => index % 4 === 3 && pixels[index] > 0).length;
assert.ok(Math.abs(area(large) / area(small) - 4) < .02, "La huella visible debe conservar la proporción");
assert.equal(small[(300 * 600 + 300) * 4 + 3], 245, "El centro debe ser intenso");
const combined = render([point(10000000), point(10000000), point(10000000)]);
const center = (300 * 600 + 300) * 4;
assert.notEqual(small.slice(center, center + 3).join(), combined.slice(center, center + 3).join(), "Las zonas superpuestas acumulan importe");
console.log("Área proporcional, colores acumulados y opacidad del radar: correcto.");
