'use strict';
/**
 * BATERÍA 172 · EL PUA, COMO SU PROGRAMACIÓN OFICIAL (21-dic-2026)
 *
 * Norberto, con la programación corregida del PUA del PER 19054 (11-ene → 5-mar-2027) delante: «ahí debe salir exactamente lo
 * que vamos a hacer». STARGATE «súper ligero»: un reto por semana, que es la «experiencia en mi portfolio» de esa semana; la
 * Actividad 1 se presenta en la semana 2 y se entrega el lunes 1-feb; la 2, en la 5 y el lunes 15-feb (calendario oficial); la semana 8, sin
 * reto; sin batalla final. Se EJECUTA lo que usa la web (stargate.js, calendario.js, motor/semanas.js y el paquete del motor).
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, "..");
const L = f => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };
const glob = (html, n) => { const i = html.indexOf("window." + n + "="); if (i < 0) return null;
  const a = i + ("window." + n + "=").length, j = html.indexOf(";window.", a), k = html.indexOf(";</script>", a);
  return JSON.parse(html.slice(a, j < 0 || (k >= 0 && k < j) ? k : j)); };

const REC = L("recluta.html"), SES = L("sesion.html");
const W = { console, document: { addEventListener() {}, querySelector() { return null; }, querySelectorAll() { return []; }, getElementById() { return null; } },
  localStorage: { getItem() { return null; }, setItem() {} }, location: { search: "", href: "" }, navigator: { userAgent: "" } };
W.window = W; W.self = W;
vm.createContext(W);
vm.runInContext(L("motor/semanas.js"), W);
vm.runInContext(L("assets/js/calendario.js"), W);
W.SG_ACTIVIDADES = glob(REC, "SG_ACTIVIDADES");
W.SG_RETOS_TIPO = glob(REC, "SG_RETOS_TIPO");
W.SG_AYUDA_RETOS = glob(REC, "SG_AYUDA_RETOS") || { B5: "regular" };
W.SG_GANCHO_RETOS = glob(REC, "SG_GANCHO_RETOS") || { B5: "regular" };
// de stargate.js, el trozo de las actividades y los textos por tipo (el resto pide un navegador)
const SGJS = L("assets/js/stargate.js"), ini = SGJS.indexOf("window.SG.actividadDe = function"), fin = SGJS.indexOf("window.SG.relojHtml = function");
W.SG = {};
vm.runInContext(SGJS.slice(ini, fin), W);
const SG = W.SG;

console.log("\n  · Las actividades, en las semanas y fechas de la programación");
{
  const A = SG.actividadesDe("PUA"), G = SG.actividadesDe("REGULAR");
  c(A[0].sem === 2 && A[1].sem === 5, "🔴 en PUA, la Actividad 1 se presenta en la semana 2 y la 2 en la 5", A.map(a => a.sem));
  c(A[0].resuelve === 6 && A[1].resuelve === 8, "   y se resuelven en la 6 y en la 8", A.map(a => a.resuelve));
  const e1 = SG.entregaDe(A[0], "2027-01-11", []), e2 = SG.entregaDe(A[1], "2027-01-11", []);
  c(e1 && e1.texto === "lunes 1 de febrero", "🔴 con el PER 19054 (semana 1 el 11-ene), la Actividad 1 se entrega el lunes 1 de febrero (calendario oficial)", e1 && e1.texto);
  c(e2 && e2.texto === "lunes 15 de febrero", "🔴 y la Actividad 2, el lunes 15 de febrero", e2 && e2.texto);
  c(G[0].sem === 2 && G[0].entrega === 5 && G[1].sem === 6 && G[1].entrega === 9 && !("dia" in G[0]), "   REGULAR, intacto (los grupos vivos)", G.map(a => [a.sem, a.entrega]));
  c(JSON.stringify(A[0].retos.map(r => r[0])) === '["L1","B1"]' && JSON.stringify(A[1].retos.map(r => r[0])) === '["B2","B3","B5"]',
    "   los retos que la adelantan, solo los que existen en un PUA", A.map(a => a.retos.map(r => r[0])));
}

console.log("\n  · Los textos de cada reto, por tipo de grupo (SG.textosPorTipo existía solo de nombre)");
{
  const regB5 = W.SG_AYUDA_RETOS.B5;
  SG.textosPorTipo("PUA");
  c(/Google Forms/.test(W.SG_AYUDA_RETOS.B5) && /Edpuzzle/.test(W.SG_AYUDA_RETOS.B2), "🔴 en PUA, B5 es la experiencia de Forms y B2 lleva Edpuzzle", W.SG_AYUDA_RETOS.B5);
  SG.textosPorTipo("REGULAR");
  c(W.SG_AYUDA_RETOS.B5 === regB5, "   y al volver a REGULAR, los de siempre (no se quedan pegados)");
}

console.log("\n  · Semana a semana, lo de la programación");
{
  const SEM = glob(SES, "SG_SEMANAS"), P = W.SGCAL.vista("PUA", SEM);
  c(P.length === 8, "   8 semanas", P.length);
  const nRetos = P.map(s => s.lanza.filter(t => /^Reto/.test(t)).length);
  c(JSON.stringify(nRetos) === "[2,1,1,1,1,1,1,0]", "🔴 un reto por semana (la 1, también el relámpago de Bran; la 8, ninguno)", nRetos);
  c(/^Actividad 1/.test(P[1].lanza[0]) && /^Actividad 2/.test(P[4].lanza[0]) && !P[0].lanza.some(t => /^Actividad/.test(t)),
    "🔴 la Actividad 1 se lanza en la semana 2 y la 2 en la 5 (no en la 1 y la 3)");
  c(P.map(s => s.clases).join("|") === "Clases 1–2|Clases 3–4|Clases 5–6|Clases 7–8|Clases 9–10|Clases 11–12|Clases 13–14|Clases 15–16",
    "   dos clases por semana, numeradas como la programación", P.map(s => s.clases));
  c(P.every((s, i) => new RegExp("Test del Tema " + (i + 1)).test(s.hito)), "   cada semana, su test");
  c(P.every(s => !/relámpago «(?!Del boceto)/.test(s.foro) && !/batalla final|simulacro/i.test(s.lanza.join(" "))),
    "   ni el foro ni los retos nombran relámpagos que el PUA no tiene, ni batalla final");
  c(!P.some(s => s.insignias.indexOf("P8_noa") >= 0 || s.insignias.indexOf("H6_mano-rapida") >= 0 || s.insignias.indexOf("H7_listo-para-la-batalla") >= 0),
    "   ni anuncian insignias que en PUA no se pueden ganar (Noa, Mano rápida, Listo para la batalla)");
}

console.log("\n  · Los fragmentos: los recupera el reto principal de su semana");
{
  const F = glob(REC, "SG_FRAGMENTOS");
  const m = {}; F.forEach(f => (m[f.n] = f.reto_pua));
  c(JSON.stringify([m[1], m[2], m[3], m[4], m[5], m[6], m[7]]) === '["L1","B2","B3","B4","B5","B6","B7"]', "🔴 Bran con L1; Tomás… Mara, con B2…B7", m);
  const noa = F.find(f => f.n === 8);
  c(noa && noa.reto_pua === "" && noa.publica_pua === 8, "   Noa (la semana 8 no tiene reto), para todos en la 8", noa);
}

console.log("\n  · El paquete que se siembra en un grupo PUA");
{
  const { catalogo } = require(path.join(R, "motor", "catalogo.js")), P = require(path.join(R, "motor", "paquete.js"));
  const cat = catalogo(), pq = P.paquete({ nombre: "PUA", tipo: "PUA", inicio: "2027-01-11", pausas: [] }, cat);
  const ids = pq.misiones.map(m => m.stargateId || m.id.split("__").pop()).filter(id => id !== "H1");
  c(JSON.stringify(ids.sort()) === JSON.stringify(["B1", "B2", "B3", "B4", "B5", "B6", "B7", "L1", "X1", "X2"]), "🔴 diez retos: los de la programación", ids);
  const der = pq.campanas.filter(x => /^derivada/.test(x.id)).map(x => x.stargateInsignia);
  c(der.indexOf("H6_mano-rapida") < 0 && der.indexOf("H4_tripulacion-cero") >= 0 && der.indexOf("H5_la-liberacion") >= 0,
    "   sin «Mano rápida» (un solo relámpago); Tripulación Cero y La liberación, con lo que hay", der);
  const pl = pq.campanas.filter(x => /^tema/.test(x.id));
  c(pl.length === 7 && pl.every(x => x.missionIds.length > x.optionalMissionIds.length), "   siete planetas, todos con un reto que los cierra", pl.map(x => x.id));
  const pr = P.paquete({ nombre: "R", tipo: "REGULAR", inicio: "2027-01-11", pausas: [] }, cat);
  c(pr.campanas.some(x => x.stargateInsignia === "H6_mano-rapida"), "   y REGULAR sigue con su «Mano rápida»");
}

console.log("\n  Batería 172 · el PUA, como su programación oficial");
console.log("  " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
process.exit(fallos.length ? 1 : 0);
