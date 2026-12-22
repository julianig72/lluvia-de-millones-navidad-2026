const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const html = fs.readFileSync("index.html", "utf8");
const start = html.indexOf("    function numberNeighborhood(number) {");
const end = html.indexOf("    function renderNumberNeighborhood(number) {", start);
assert.ok(start >= 0 && end > start, "No se encuentra el buscador");
const catalogue = JSON.parse(fs.readFileSync("assets/prize-catalog.json", "utf8")).records;
const find = vm.runInNewContext(`${html.slice(start, end)}; numberNeighborhood`, { catalogue });
const neighbors = result => [...result.before, ...result.after].map(row => row[0]).join(",");

assert.equal(neighbors(find(76)), "13,39,78,91");
assert.equal(neighbors(find(66)), "13,39,76,78");
assert.equal(find(66).exact[1][0], "r");
assert.equal(find(76).exact.slice(1).reduce((sum, row) => sum + row[1], 0), 220);
assert.deepEqual(Array.from(find(0).before), []);
assert.deepEqual(Array.from(find(99999).after), []);
assert.ok([...find(11076).before, ...find(11076).after].every(row => row.slice(1).some(part => part[0] !== "r")));
console.log("Vecinos sin reintegros exclusivos y premios acumulados: correcto.");
