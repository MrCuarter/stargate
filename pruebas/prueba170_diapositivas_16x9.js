'use strict';
/**
 * BATERÍA 170 · TODAS LAS DIAPOSITIVAS, 16:9 (7-dic-2026). Norberto: «quiero que las diapositivas siempre tengan la misma proporción,
 * 16:9… ahora hay descuadres». En un ordenador la diapositiva es una caja 16:9 (en la ventana, a pantalla completa, proyectando, con dos
 * pantallas y dentro del Genially, con bandas si la pantalla es de otra proporción); lo que no cabe encoge un poco (hasta el 70 %) y, si
 * ni así, se desplaza dentro; la lección crece desde 1280×720 midiendo la caja. En el móvil y la tableta en vertical, como antes.
 * Medido el 7-dic con la sesión de verdad y datos de mentira (las 14 semanas, 230 diapositivas): 1366×768, todas a 1,778-1,779;
 * proyectando a 1920×1080, todas caben sin encoger; a 360 y 768 de ancho, sin caja y sin desbordes.
 */
const fs = require("fs"), path = require("path");
const R = path.join(__dirname, "..");
const L = (f) => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt); };
const CSS = L("assets/css/stargate.css"), S = L("assets/js/sesion.js");
const fn = n => { const i = S.indexOf("\n  function " + n + "("); if (i < 0) return ""; let j = S.indexOf("{", i), p = 0, k = j;
  for (; k < S.length; k++) { const ch = S[k]; if (ch === "{") p++; else if (ch === "}" && --p === 0) break; } return S.slice(i, k + 1); };

console.log("\n  · La caja 16:9 (stargate.css)");
const iB = CSS.indexOf("7-dic · TODAS LAS DIAPOSITIVAS, 16:9"), B = iB > 0 ? CSS.slice(iB) : "";
c(iB > 0 && iB > CSS.lastIndexOf("body.embed .mazo .lienzo{") && iB > CSS.lastIndexOf("body.ses-mando-on #mazo .lienzo{") && iB > CSS.lastIndexOf(".mazo .lienzo{"), "el bloque va detrás de todas las reglas del lienzo (gana a las de antes)");
c(/@media \(min-width:900px\) and \(min-height:500px\)\{/.test(B), "solo en pantallas de ordenador (≥ 900 × 500): en el móvil y la tableta en vertical, como antes");
c(/#mazo:not\(\.inf\) \.lienzo\{aspect-ratio:16\/9;[^}]*container-type:size;display:grid;place-items:center;overflow:hidden/.test(B), "🔴 en la ventana, el lienzo mide 16:9 y la diapositiva va centrada dentro");
c(/\.lienzo>\.dia\{[^}]*width:calc\(min\(100cqw,177\.78cqh\) \/ var\(--sg-z,1\)\);[^}]*height:calc\(min\(100cqh,56\.25cqw\) \/ var\(--sg-z,1\)\);overflow:hidden auto/.test(B),
  "🔴 la diapositiva, la mayor caja 16:9 que cabe (con bandas si sobra), y lo que no cabe se desplaza dentro");
c(/#mazo:not\(\.inf\):fullscreen \.lienzo,body\.proyectando #mazo:not\(\.inf\) \.lienzo,body\.embed #mazo:not\(\.inf\) \.lienzo\{aspect-ratio:auto;flex:1;min-height:0\}/.test(B) &&
  /#mazo:not\(\.inf\):fullscreen\{display:flex;flex-direction:column\}/.test(B) && /body\.ses-mando-on #mazo:not\(\.inf\) \.lienzo\{aspect-ratio:auto\}/.test(B),
  "   a pantalla completa, proyectando, dentro del Genially y con dos pantallas, el lienzo ocupa lo que hay y la caja se centra");
c(/\.lienzo>\*\{grid-area:1\/1\}/.test(B), "   lo que se pinta encima (capas) va en la misma celda, no debajo");

console.log("\n  · Lo que no cabe (sesion.js → encajar)");
const E = fn("encajar");
c(!!E && /if\(!d\|\|d\.classList\.contains\('leccion'\)\) return;/.test(E), "la lección no se encoge (tiene su propio escalado)");
c(/getComputedStyle\(l\)\.containerType!=='size'\) return;/.test(E), "   sin caja 16:9 (móvil), nada");
c(/Math\.max\(0\.7, /.test(E) && /setProperty\('--sg-z', String\(nz\)\)/.test(E) && /d\.style\.zoom=String\(nz\)/.test(E), "🔴 encoge el contenido hasta el 70 % como mucho, sin encoger la caja (--sg-z)");
c(/escalarLeccion\(\); encajar\(\); encajarLuego\(\);/.test(fn("montar")), "   al montar cada diapositiva, y otra vez cuando llega lo que se pinta después");
c(/addEventListener\('resize', encajarLuego\)/.test(S) && /fullscreenchange', function\(\)\{ setTimeout\(function\(\)\{ altoMazo\(\); escalarLeccion\(\); \}, 60\); encajarLuego\(\); \}/.test(S), "   y al cambiar el tamaño o la pantalla completa");

console.log("\n  · La lección mide la caja");
c(/L\.escala\(w, h, \[1280,720\]\)/.test(fn("escalarLeccion")) && /r\.height\*16\/9/.test(fn("escalarLeccion")), "crece desde 1280×720 midiendo la caja 16:9, no el lienzo entero");

console.log("\n  Batería 170 · Diapositivas 16:9\n  " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
if (fallos.length) process.exit(1);
