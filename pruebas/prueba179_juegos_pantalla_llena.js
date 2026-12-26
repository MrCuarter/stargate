'use strict';
/**
 * BATERÍA 179 · LOS JUEGOS, A PANTALLA LLENA (26-dic-2026). Un juego ocupa todo el alto que haya y la barra de salir se esconde sola: se
 * asoma al empezar, se va y vuelve con su asa. La pieza es del motor (GamificaPro sdk/barras.js, `GP.barras`, con sus pruebas allí);
 * aquí, por piezas, cómo la usan la Nave (Ruta, Asedio, sala de Joran), la Academia y los juegos en vivo.
 */
const fs = require("fs"), path = require("path");
const R = path.join(__dirname, "..");
const L = (f) => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt); };
const N = L("assets/js/recluta.js"), A = L("assets/js/academia.js"), CSS = L("assets/css/stargate.css"), AS = L("juegos/asedio/index.html"), V = L("juegos/vivo/nucleo.js");
const antes = (html, a, b) => { const i = html.indexOf(a), j = html.indexOf(b); return i > 0 && j > i; };
const fn = (S, n) => { const i = S.indexOf("\n  function " + n + "("); if (i < 0) return ""; let j = S.indexOf("{", i), p = 0, k = j;
  for (; k < S.length; k++) { const ch = S[k]; if (ch === "{") p++; else if (ch === "}" && --p === 0) break; } return S.slice(i, k + 1); };

console.log("\n1 · La pieza llega antes que quien la usa");
c(antes(L("recluta.html"), "assets/js/barras.js", "assets/js/recluta.js"), "🔴 en la Nave");
c(antes(L("academia.html"), "assets/js/barras.js", "assets/js/academia.js"), "🔴 en la Academia");
c(/assets\/js\/barras\.js\?v=/.test(AS), "   en el Asedio, con su huella");
["ashan", "fragmento", "puente"].forEach(f => c(/assets\/js\/barras\.js/.test(L("juegos/vivo/" + f + ".html")), "   en juegos/vivo/" + f + ".html"));

console.log("\n2 · La Nave");
const bj = fn(N, "barraJuego");
c(/arriba:\[cab\]/.test(bj) && /borde:0/.test(bj), "🔴 la barra de salir se esconde y no sale con el ratón en el borde (jugando se va allí sin querer)");
c(/if\(B\)\{/.test(bj) && /cab\.firstChild\.onclick=alSalir/.test(bj), "🔴 sin la pieza, el botón de salir sigue ahí y funciona");
c(/B\.mostrar\('arriba', 5000\)/.test(bj), "   sacada con el asa, se va sola a los 5 s");
c(/barraJuego\(c, 'Volver a la Nave', 'Nave', cerrarJuego\)/.test(fn(N, "abrirJuego")), "   la Ruta y el Asedio la llevan");
c(/ev\.origin===location\.origin&&ev\.source===f\.contentWindow/.test(N), "🔴 solo atiende al juego que tiene abierto");

console.log("\n3 · La sala de Joran: la sala, en la Nave; la máquina, a pantalla llena");
const re = N.match(/return (\/\\\/joran.*?\/)\.test\(cap/), es = re && eval(re[1]);
c(es && ["laberinto", "descenso", "evacuacion", "conquista", "ruta-azul"].every(m => es.test("/juegos/joran/" + m + ".html")), "🔴 reconoce todas las máquinas");
c(es && !es.test("/juegos/joran/index.html") && !es.test("/juegos/joran/") && !es.test("blank"), "🔴 y no toma la sala por una máquina: las pestañas de la Nave no se tapan sin jugar");
c(fs.readdirSync(path.join(R, "juegos/joran")).filter(f => /\.html$/.test(f) && f !== "index.html").every(f => es && es.test("/juegos/joran/" + f)), "   ni se deja ninguna de la carpeta");
c(/simLleno\(cap, false\)/.test(fn(N, "verSimulador")), "🔴 al salir de la pestaña se recoge");
c(/body\.con-juego/.test(CSS), "   la página de debajo no se desplaza");

console.log("\n4 · La Academia y los juegos en vivo");
c(/abajo: \[pie\], raiz: caja, borde: 0/.test(A) && /BAR_J\.quitar\(\); BAR_J = null;/.test(A), "🔴 el pie se esconde y se quita al salir");
c(/\(caja\.requestFullscreen/.test(A), "   la pantalla completa es la de la caja entera: el asa de salir sigue a mano");
c(/abajo: \[mando\], borde: 0/.test(V) && /\^\[hb\]\$/.test(V), "🔴 el mando en vivo, con la B o la H");
c(/ctrlKey \|\| e\.metaKey/.test(V) && /matches\("input,textarea"\)/.test(V), "   no se dispara escribiendo ni con atajos del navegador");
c(/cuando: \(\) => !chica\.matches/.test(V), "   en pantallas pequeñas se queda en su sitio");

console.log("\n5 · El Asedio");
c(/sgJuego: si \? 'dentro' : 'fuera'/.test(AS) && /location\.origin\)/.test(AS), "🔴 avisa a la Nave para que no haya dos barras");
c(/atacando\(false\)/.test(AS) && /overflow = si \? 'hidden' : ''/.test(AS), "   y al volver deja la página como estaba");

console.log(`\n  Batería 179 · ${ok + fallos.length} comprobaciones, ${fallos.length} fallos`);
if (fallos.length) { fallos.forEach(f => console.log("   ✗ " + f)); process.exit(1); }
