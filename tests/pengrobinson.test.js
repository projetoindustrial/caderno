// Teste de regressão do PR-EOS do CO2 (node tests/pengrobinson.test.js)
const fs = require("fs"), path = require("path");
const src = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");
const consts = src.match(/const TC_CO2[^\n]*\n/)[0];
const a = src.indexOf("function pengRobinsonZ"), b = src.indexOf("function updateCO2CCS");
const PR = new Function(consts + src.slice(a, b) + "; return { pengRobinsonZ, MW_CO2, R_CO2 };")();
const rho = (T, P) => (P * PR.MW_CO2 / 1000) / (PR.pengRobinsonZ(T, P) * PR.R_CO2 * T);
let falhas = 0;
function ok(c, m) { if (!c) { falhas++; console.error("FALHOU:", m); } else console.log("ok:", m); }
// Líquido sub-crítico: 246 K e 16 bar -> ~1.090 kg/m3 (ordem de grandeza; PR subestima um pouco)
const rl = rho(246, 16e5); ok(rl > 900 && rl < 1250, `246 K/16 bar líquido (rho=${rl.toFixed(0)})`);
// Vapor sub-crítico: 300 K e 1 bar -> ~1,8 kg/m3
const rv = rho(300, 1e5); ok(rv > 1.6 && rv < 2.0, `300 K/1 bar gás (rho=${rv.toFixed(2)})`);
// Supercrítico denso: 320 K e 150 bar -> 600-800 kg/m3
const rs = rho(320, 150e5); ok(rs > 550 && rs < 850, `320 K/150 bar supercrítico (rho=${rs.toFixed(0)})`);
// Z sempre > 0 e finito
for (const T of [220, 250, 280, 304, 320, 400]) for (const P of [1e5, 10e5, 50e5, 73e5, 200e5]) { const Z = PR.pengRobinsonZ(T, P); ok(Z > 0 && Number.isFinite(Z), `Z>0 em ${T} K/${P/1e5} bar`); }
process.exit(falhas ? 1 : 0);
