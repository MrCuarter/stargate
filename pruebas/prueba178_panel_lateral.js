'use strict';
/**
 * BATERÍA 178 · EL PANEL LATERAL QUE SE ESCONDE SOLO Y «MÁS» (23-dic-2026). Norberto: «Las clases en directo tienen muchos botones,
 * podrías ocultarlos. La barra lateral para responder […] podría ocultarse automáticamente cuando no se necesite […] y salir
 * automáticamente cuando haya que responder una pregunta. Así […] que se vea más grande la presentación. También quiero que los
 * estudiantes, incluso el docente, pueda con una pestaña ocultarla o desocultarla». La pieza es del motor (sdk/lateral.js, con sus
 * pruebas allí); aquí, por piezas, cómo la usa STARGATE. Con navegador, en 8 tamaños: `pruebas/vivo/panel_lateral.cjs`.
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, "..");
const L = (f) => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, d) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || d === undefined ? "" : " · " + JSON.stringify(d))); };
const S = L("assets/js/sesion.js"), CSS = L("assets/css/stargate.css"), B = L("_build_site.py"), SH = L("sesion.html");
const fn = n => { const i = S.indexOf("\n  function " + n + "("); if (i < 0) return ""; let j = S.indexOf("{", i), p = 0, k = j;
  for (; k < S.length; k++) { const ch = S[k]; if (ch === "{") p++; else if (ch === "}" && --p === 0) break; } return S.slice(i, k + 1); };

console.log("\n1 · La pieza es la del motor");
c(/copiar_pieza\([^)]*lateral\.js/.test(B) && /assets\/js\/lateral\.js\?v=/.test(SH), "🔴 el build la copia de GamificaPro y la sesión la carga");
c(/GP\.lateral=|GP\.lateral =/.test(L("assets/js/lateral.js")), "   y es la pieza");
c(/if\(L\) return L\.poner\(o\);/.test(fn("lateral")) && /o\.pestana\.onclick=x\.alternar/.test(fn("lateral")), "   si no llegara a cargar, la pestaña sigue abriendo y cerrando");

console.log("\n2 · Menos botones");
const ctl = fn("controles"), trozo = ctl.slice(ctl.indexOf("return '<div class=\"ses-ctl\">'"));
const fuera = trozo.slice(0, trozo.indexOf("ses-mas"));
c(/ses-directo/.test(fuera) && /ses-lupa/.test(fuera) && /ses-pantalla/.test(fuera), "🔴 a la vista: emitir, la lupa y la pantalla completa");
c(!/data-notas-ventana|ses-son|ses-guia|presBoton|ses-aula-b/.test(fuera), "   y nada más");
const mas = ctl.slice(ctl.indexOf("var mas="), ctl.indexOf("return '<div class"));
c(/var mas=st\.alumno\?''/.test(mas) && ["ventana", "presBoton()", "data-notas-ventana", 'id="ses-son"', 'id="ses-guia"'].every(x => mas.includes(x)), "🔴 en «Más», los cinco de una sola vez, con su nombre (el recluta no lo necesita)");
c(/<span>Notas en otra ventana<\/span>/.test(mas) && /Quitar el sonido/.test(mas) && /<span>Guíame otra vez<\/span>/.test(mas), "   con letras, no solo iconos");
c(/aria-expanded=/.test(ctl) && /e\.key==='Escape'&&MAS/.test(S), "   se cierra con Escape y lo dice a los lectores de pantalla");
c(/if\(enPantalla\(\)\) QUIETO=setTimeout/.test(fn("despierta")) && /xy===RATON/.test(fn("despierta")) && /'focusin'/.test(S), "🔴 a pantalla completa los mandos se van solos, y vuelven con el ratón, el dedo o el tabulador");
c(/sg-quieto/.test(CSS), "   (con su estilo)");

console.log("\n3 · Las herramientas del docente, en su pestaña");
const au = fn("ponerAula");
c(/!st\.alumno&&st\.per&&st\.yo/.test(au), "🔴 solo para el docente de ese grupo");
c(!/necesita\(true/.test(au), "   nunca se abre sola: que no le encoja la diapositiva sin pedirlo");
c(/data-src="aula\.html/.test(au) && /if\(si&&!marco\.getAttribute\('src'\)\)/.test(au), "   las herramientas no se cargan hasta abrirlas");
c(/estado\(\)\.abierto\) A\.panel/.test(au), "   y si llegan datos con ellas abiertas, siguen abiertas");

console.log("\n4 · El panel del recluta sale cuando hay que contestar");
const mundo = { SEG: null, esPractica: p => !!p.practica, estadoPractica: t => ({ k: t }), clearTimeout() {}, setTimeout(f) { mundo.luego = f; return 1; } };
vm.createContext(mundo); vm.runInContext(fn("panelAlumno") + "\nthis.f=panelAlumno;", mundo);
const P = () => { const o = { falta: false, vacio: null, panel: { classList: { toggle: (_, v) => { o.vacio = v; } } }, pest: { hidden: false } };
  o.lat = { av: "", nec: null, aviso: t => { o.lat.av = t; }, necesita: (v, k) => { o.lat.nec = v; o.lat.k = k; }, estado: () => ({ abierto: false, plegable: true }), cerrar() {} }; return o; };
const prueba = (seg, vivo = true, p = P()) => { mundo.luego = null; mundo.SEG = Object.assign({ d: {} }, seg); mundo.f(p, vivo); return p; };
const preg = { id: "p1", abierta: true };
let p = prueba({});
c(p.lat.nec === false && p.lat.av === "" && !p.pest.hidden && p.vacio === true, "sin nada que contestar: escondido, con la pestaña a mano");
c(prueba({}, false).pest.hidden === true, "   y fuera de una clase en directo, ni la pestaña");
p = prueba({ d: { pregunta: preg } });
c(p.lat.nec === false, "   una pregunta que aún no se sabe si contestó no lo abre (al recargar salía y se iba)");
p = prueba({ d: { pregunta: preg }, miaSabe: "p1" });
c(p.lat.nec === true && p.lat.k === "p:p1" && p.lat.av === "Responde", "🔴 pregunta en directo sin contestar: sale solo", p.lat);
prueba({ d: { pregunta: preg }, miaSabe: "p1", mia: { texto: "x" } }, true, p);
c(p.lat.nec === true && typeof mundo.luego === "function", "   al contestar, se ve un momento que ha llegado…");
mundo.luego();
c(p.lat.nec === false && p.falta === false, "🔴 …y se esconde solo");
p = prueba({ voto: { id: "v1" }, votoSabe: "v1" });
c(p.lat.nec === true && p.lat.k === "v:v1", "🔴 una votación en clase: también sale sola");
p = prueba({ voto: { id: "v1", stargateModo: "diferido" }, votoSabe: "v1" });
c(p.lat.nec === false && p.lat.av === "Vota", "   la que dura días no interrumpe: solo lo dice la pestaña");
p = prueba({ perdido: { rot: "La Ruta" } });
c(p.lat.nec === true, "   y si no tiene la diapositiva de su Comandante, sale a decírselo");
const pa = fn("ponerPanelAlumno");
c(/cuando:'\(min-width:721px\)', fuera:'abierto'/.test(pa), "🔴 en el móvil en vertical no se esconde: va debajo de la diapositiva, como siempre");
c(/ses-al-fijo/.test(pa), "   el tiempo y a quién sigue van fuera del panel: siempre a la vista");

console.log("\n5 · Al repintar no se pierde lo que la persona ha cerrado");
c(/var LAT=\{ aula:null, al:null \}/.test(S) && /if\(!P\)\{/.test(pa) && /if\(!A\)\{/.test(au), "🔴 los paneles se guardan y se recolocan, no se crean otra vez");
c(/--sg-hueco/.test(CSS) && /prefers-reduced-motion/.test(CSS.slice(CSS.indexOf("EL PANEL LATERAL Y «MÁS»"))), "   la diapositiva se aparta y crece; sin movimiento para quien lo tiene quitado");

console.log("\n6 · La barra de pasos se esconde al presentar");
c(/copiar_pieza\([^)]*barras\.js/.test(B) && /assets\/js\/barras\.js\?v=/.test(SH) && /GP\.barras =/.test(L("assets/js/barras.js")), "🔴 la pieza es la del motor (sdk/barras.js), y la sesión la carga");
const recoge = (o) => { const m = Object.assign({ PRES: false, PZ: { on: false }, EMBED: false, innerWidth: 1366, innerHeight: 768, st: { i: 3 }, pc: false, window: {} }, o); m.enPantalla = () => m.pc; vm.createContext(m); vm.runInContext(fn("barRecoge") + "\nthis.r=barRecoge();", m); return m.r; };
c(recoge({ pc: true, st: { i: 0 } }) === true, "🔴 a pantalla completa, siempre");
c(recoge({ EMBED: true }) === true && recoge({ EMBED: true, st: { i: 0 } }) === false, "🔴 dentro del Genially, desde la segunda diapositiva");
c(recoge({}) === false && recoge({ pc: true, innerWidth: 390 }) === false && recoge({ EMBED: true, innerWidth: 800 }) === false, "   en la página normal y en pequeño, en su sitio");
c(recoge({ pc: true, PZ: { on: true } }) === false && recoge({ pc: true, PRES: true }) === false && recoge({ pc: true, window: {}, SG: {} }) === true, "   con dos pantallas, también");
c(/barPoner\(\)/.test(fn("pintar")) && /BAR\.quitar\(\)/.test(fn("barPoner")) && /gracia:BAR_ANTES\?0:1600/.test(fn("barPoner")), "   al repintar se pone de nuevo sin volver a asomarse");

console.log(`\n  Batería 178 · ${ok + fallos.length} comprobaciones, ${fallos.length} fallos`);
if (fallos.length) { fallos.forEach(f => console.log("   ✗ " + f)); process.exit(1); }
