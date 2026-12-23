const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync("index.html", "utf8");
const start = html.indexOf("    function numberNeighborhood(number) {");
const end = html.indexOf("    function renderNumberNeighborhood(number) {", start);
assert.ok(start >= 0 && end > start, "No se encuentra el buscador");
const catalogue = JSON.parse(fs.readFileSync("assets/prize-catalog.json", "utf8")).records;
const { find, range } = vm.runInNewContext(
  `${html.slice(start, end)}; ({ find: numberNeighborhood, range: numberScaleRange })`, { catalogue }
);
const neighbors = result => [...result.before, ...result.after].map(row => row[0]).join(",");

assert.equal(neighbors(find(76)), "13,39,78,91");
assert.equal(neighbors(find(66)), "13,39,76,78");
assert.equal(find(66).exact[1][0], "r");
assert.equal(find(76).exact.slice(1).reduce((sum, row) => sum + row[1], 0), 220);
assert.deepEqual(Array.from(find(0).before), []);
assert.deepEqual(Array.from(find(99999).after), []);
assert.ok([...find(11076).before, ...find(11076).after].every(row => row.slice(1).some(part => part[0] !== "r")));
for (const number of [0, 76, 11076, 99999]) {
  const left = Math.max(0, number - 10), right = Math.min(99999, number + 10);
  let span = right - left;
  for (let zoom = -1; zoom >= -10; zoom--) {
    const expanded = range(number, left, right, zoom);
    assert.ok(expanded.left >= 0 && expanded.right <= 99999);
    assert.ok(expanded.left <= number && expanded.right >= number);
    assert.ok(expanded.right - expanded.left >= span);
    span = expanded.right - expanded.left;
  }
  assert.equal(span, 99999);
}
console.log("Vecinos, premios acumulados y ampliación hasta la distribución completa: correcto.");
