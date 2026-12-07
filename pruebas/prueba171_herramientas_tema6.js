'use strict';
/**
 * BATERÍA 171 · HERRAMIENTAS PARA JUGAR Y NEURAL QUIZ, TRAS EL DESPEGUE (7-dic-2026). Norberto: «en el tema 6 de juego, añade logos y
 * enlaces directos y descripciones de varias herramientas, kahoot, wayground, wordwall, gimkit, blooket… Habla de NEURALQUIZ… dedica un par
 * de diapositivas». Se ejecuta diasHerramientas de sesion.js sobre el dato de verdad (SG_HERRAMIENTAS de sesion.html).
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, "..");
const L = (f) => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato).slice(0, 300))); };
const S = L("assets/js/sesion.js"), H = L("sesion.html"), CSS = L("assets/css/stargate.css"), G = JSON.parse(L("_guiones_sg.json"));
const glob = (n) => { const m = H.match(new RegExp("window\\." + n + "=(.*?);window\\.")); return m ? JSON.parse(m[1]) : null; };
const HJ = glob("SG_HERRAMIENTAS"), SECC = glob("SG_SECCIONES_SESION");

console.log("\n  · El dato");
c(HJ && Array.isArray(HJ["10"]) && HJ["10"].length === 4, "la semana 10 (tema 6, Ludo) trae 4 diapositivas: dos de herramientas y dos de Neural Quiz");
const D = (HJ && HJ["10"]) || [];
const cartas = D.flatMap(d => d.cartas || []);
const nombres = cartas.map(x => x.nom);
c(["Kahoot!", "Wayground", "Wordwall", "Gimkit", "Blooket"].every(n => nombres.includes(n)), "🔴 Kahoot, Wayground, Wordwall, Gimkit y Blooket, con su tarjeta", nombres);
c(cartas.filter(x => x.logo).every(x => fs.existsSync(path.join(R, "assets/img/herramientas", x.logo + ".webp"))), "   cada logo está en assets/img/herramientas (los de Neural Quiz, sin inventar)");
c(cartas.filter(x => x.logo).every(x => /^https:\/\/[a-z0-9.-]+\.[a-z]+\//.test(x.url) && x.web && x.que && x.para), "   cada una con enlace directo (https), qué es y para qué");
c(D.filter(d => d.tipo === "neural").length === 2 && D.filter(d => d.tipo === "neural").every(d => d.url === "https://neuralquiz.mistercuarter.es" && fs.existsSync(path.join(R, "assets/img/herramientas", d.img + ".webp")) && d.puntos.length === 3),
  "🔴 Neural Quiz: dos diapositivas, con su imagen, su web y tres puntos");
c(fs.existsSync(path.join(R, "assets/img/herramientas/neuralquiz.webp")), "   y su icono");
c(D.every(d => Array.isArray(G[d.k]) && G[d.k].length >= 3), "   cada diapositiva con su guion para el docente (_guiones_sg.json)");
c(!/Claude/.test(JSON.stringify(D)), "   nada visible dice «Claude»");

console.log("\n  · Su sitio en la clase");
const iD = (SECC || []).findIndex(x => x[0] === "despegue"), iH = (SECC || []).findIndex(x => x[0] === "herramientas");
c(iH === iD + 1 && !(SECC[iH] || [])[3], "sección «herramientas» justo tras el despegue y encendida de serie (para todo el profesorado)");
c(/medio=medio\.concat\(diasHerramientas\(s\)\);\n/.test(S) && S.indexOf("medio=medio.concat(diasHerramientas(s))") > S.indexOf("var lec=leccionDe(s);"), "🔴 van después del Genially o de la lección");

console.log("\n  · Se pinta (diasHerramientas, ejecutada)");
const trozo = (re) => (S.match(re) || [""])[0];
const codigo = [trozo(/function esc\(s\)\{[^\n]*\n/), trozo(/  function pistaRev\(txt, ico\)\{[^\n]*\n/), trozo(/  var HJ_IMG=[^\n]*\n/),
  trozo(/  function diasHerramientas\(s\)\{[\s\S]*?\n  \}\n/), trozo(/  function diaHerramientas\(s, d\)\{[\s\S]*?\n  \}\n/), trozo(/  function diaNeural\(s, d\)\{[\s\S]*?\n  \}\n/)].join("\n");
const ctx = vm.createContext({ window: { SG_HERRAMIENTAS: HJ }, capaFondo: () => '<div class="dia-fondo"></div>' });
try { vm.runInContext(codigo + ";r10=diasHerramientas({sem:10});r9=diasHerramientas({sem:9})", ctx); } catch (e) { c(false, "se ejecuta", e.message); }
const r = ctx.r10 || [];
c(r.length === 4 && ctx.r9 && ctx.r9.length === 0, "4 diapositivas en la semana 10; ninguna en las demás");
c(r.every(x => x.sec === "herramientas" && x.t === "pr" && x.frag >= 3), "en la sección «herramientas», en el despegue, y cada una se descubre por pasos (frag)");
c(r.every(x => { const n = (x.html.match(/class="(hj-c|hj-p)" data-f="\d"/g) || []).length; return n === x.frag; }), "🔴 una tarjeta o un punto por paso (data-f 1…n)");
c(r.every(x => /data-revelable data-f="\d" role="button"/.test(x.html)), "   pulsar la rejilla descubre la siguiente");
c(r.every(x => (x.html.match(/target="_blank" rel="noopener"/g) || []).length >= 1), "   los enlaces se abren en otra pestaña");
c(/assets\/img\/herramientas\/kahoot\.webp/.test(r[0].html) && /neuralquiz-sala\.webp/.test(r[3].html) && /hj-fondo/.test(r[3].html), "   con sus logos; la segunda de Neural Quiz, con la sala de juegos de fondo");

console.log("\n  · La piel");
c(/\.hj-rejilla\{display:grid;grid-template-columns:repeat\(3,minmax\(0,1fr\)\);[^}]*align-items:stretch\}/.test(CSS), "tarjetas iguales en rejilla (la misma altura)");
c(/\.hj-c\{[^}]*opacity:0;/.test(CSS) && /\.hj-c\.on\{opacity:1;transform:none\}/.test(CSS) && /\.hj-p\.on\{opacity:1;transform:none\}/.test(CSS), "   escondidas hasta su paso");
c(/@media \(max-width:720px\)\{\n  \.hj-rejilla\{grid-template-columns:minmax\(0,1fr\)\}/.test(CSS), "   en el móvil, una columna");
c(/@media \(prefers-reduced-motion:reduce\)\{\.hj-c,\.hj-p\{transition:none;transform:none\}\}/.test(CSS), "   sin movimiento si el sistema lo pide");

console.log("\n  Batería 171 · Herramientas del tema 6\n  " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
if (fallos.length) process.exit(1);
