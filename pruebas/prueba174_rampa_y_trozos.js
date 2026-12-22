'use strict';
/**
 * BATERÍA 174 · LA RAMPA DE ENTRADA Y CADA RETO, UN TROZO DE LA ENTREGA (22-dic-2026)
 *
 * Propuestas 1 y 2 del balance de la primera promoción. Solo para los grupos PUA: los REGULAR en marcha no cambian.
 * La cuenta la hace el motor (GP.rampa y GP.trozos); aquí se comprueba el dato, la pantalla y que a nadie se le encierra.
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, ".."), L = f => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };
const N = L("assets/js/recluta.js"), H = L("recluta.html"), CSS = L("assets/css/stargate.css");
const dato = k => { const i = H.indexOf("window." + k + "="); if (i < 0) return null; const j = i + k.length + 8; let n = 0, q = false, e = false;
  for (let x = j; x < H.length; x++) { const h = H[x]; if (e) { e = false; continue; } if (h === "\\") { e = true; continue; } if (h === '"') q = !q; if (q) continue;
    if (h === "{" || h === "[") n++; if (h === "}" || h === "]") { n--; if (!n) return JSON.parse(H.slice(j, x + 1)); } } return null; };
const RAMPA = dato("SG_RAMPA"), RET = dato("SG_RETOS"), SEM = dato("SG_SEM_RETO"), ACT = dato("SG_ACTIVIDADES");
const cx = { console }; cx.window = cx; vm.createContext(cx);
["rampa", "trozos"].forEach(f => vm.runInContext(L("assets/js/" + f + ".js"), cx));

console.log("\n▶ 174 · La rampa de entrada y los retos que son trozos de la entrega");
console.log("\n  · Los datos");
c(!!RAMPA && !!RET && !!SEM && !!ACT, "la Nave recibe los cuatro datos");
c(Object.keys(RAMPA).join() === "PUA", "🔴 solo los PUA tienen rampa: los REGULAR en marcha siguen igual", RAMPA);
c(RAMPA.PUA.pasos.length === 3 && RAMPA.PUA.pasos.every(id => RET.PUA.some(t => t[0] === id)), "   tres misiones, y las tres existen en un PUA", RAMPA.PUA.pasos);
c(RAMPA.PUA.pasos.every(id => SEM.PUA[id] >= 1 && SEM.PUA[id] <= RAMPA.PUA.semanas), "🔴 las tres se explican dentro de la rampa", RAMPA.PUA.pasos.map(id => SEM.PUA[id]));
const pua = ACT.map(a => Object.assign({}, a, a.pua));
const ids = Object.keys(SEM.PUA).filter(id => /^[LB]\d/.test(id) && RET.PUA.some(t => t[0] === id));
c(cx.GP.trozos.sueltos(pua, ids).length === 0, "🔴 en un PUA, todo reto toca una entrega", cx.GP.trozos.sueltos(pua, ids));
pua.forEach(a => { const n = pua.indexOf(a) + 1;
  c(a.retos.every(r => SEM.PUA[r[0]] <= a.entrega), "   los que adelantan la " + n + " salen antes de entregarla", a.retos.map(r => [r[0], SEM.PUA[r[0]], a.entrega]));
  c(a.despues.length > 0 && a.despues.every(r => SEM.PUA[r[0]] >= a.entrega), "   y los que la reutilizan, al entregarla o después", a.despues.map(r => [r[0], SEM.PUA[r[0]], a.entrega]));
  c(a.retos.concat(a.despues).every(r => r[1].length <= 110 && !/\*\*/.test(r[1])), "   dicho en corto, sin asteriscos", a.retos.concat(a.despues).map(r => r[1].length)); });
c(ACT.every(a => !a.despues), "🔴 REGULAR no recibe nada nuevo");

console.log("\n  · La pantalla");
const trozo = (a, b) => N.slice(N.indexOf(a), N.indexOf(b, N.indexOf(a)));
const nave = (tipo, semana, hechos, op) => { op = op || {}; const m = { window: null, GP: cx.GP, console, document: { addEventListener() {} }, render() {},
    esc: x => String(x == null ? "" : x), SG_RETOS: RET, SG_SEM_RETO: SEM, SG_RAMPA: RAMPA, SG_ACTIVIDADES: tipo === "PUA" ? pua : ACT, tarjetaReto: t => "[TARJETA " + t[0] + "]",
    st: { estado: op.estado || "en", actual: semana, naveEntera: op.entera, yo: { retos: hechos }, d: { tipo } } }; m.window = m; vm.createContext(m);
  vm.runInContext("function esPUA(){return st.d.tipo==='PUA';}\n" + trozo("  function semanaDeLanzamiento(id){", "  function retoPorLanzar(") + trozo("  function nombreDeReto(id){", "\n  /**")
    + trozo("  function trozoDeEntrega(id){", "  function actividadDeReto(id){") + trozo("  function rampa(){", "  function personaje(){") + "\n;this.r=enRampa;this.caja=function(){return rampaCaja(enRampa());};this.tr=trozoDeEntrega;", m); return m; };
let m = nave("PUA", 1, []), h = m.caja();
c(/Haz esto ahora/.test(h) && /Misión 1 de 3/.test(h) && (h.match(/\[TARJETA/g) || []).length === 1 && h.includes("[TARJETA L1]"), "🔴 al entrar: una sola misión, la primera", h);
c((h.match(/<li /g) || []).length === 3 && (h.match(/aria-current/g) || []).length === 1, "   con las tres a la vista y una marcada");
c(/data-nave-entera/.test(h), "🔴 y «Ver toda mi Nave»: a nadie se le encierra");
h = nave("PUA", 1, ["L1"]).caja(); c(h.includes("[TARJETA B1]") && /Misión 2 de 3/.test(h), "   hecha la primera, la segunda");
h = nave("PUA", 1, ["B1"]).caja(); c(h.includes("[TARJETA L1]"), "   si empieza por la segunda, le queda la primera");
h = nave("PUA", 1, ["L1", "B1"]).caja(); c(!/\[TARJETA/.test(h) && /semana 2/.test(h) && /Llevas 2 de 3/.test(h), "🔴 si la siguiente aún no se ha explicado, no se pide: se dice cuándo llega", h);
h = nave("PUA", 2, ["L1", "B1"]).caja(); c(h.includes("[TARJETA B2]") && /Misión 3 de 3/.test(h), "   en la semana 2, la tercera");
c(!nave("PUA", 2, ["L1", "B1", "B2"]).r(), "🔴 con las tres hechas, la Nave entera");
c(!nave("PUA", 3, []).r(), "🔴 en la semana 3, la Nave entera aunque falten");
c(!nave("PUA", 1, [], { entera: true }).r() && !nave("PUA", 1, [], { estado: "antes" }).r(), "   y también si la abre, o si el curso no ha empezado");
c(!nave("REGULAR", 1, []).r(), "🔴 un REGULAR no la ve nunca");
m = nave("PUA", 3, []);
c(/Un trozo de la Actividad 2:/.test(m.tr("B3")) && /Reutiliza tu Actividad 1:/.test(m.tr("B4")), "🔴 cada reto dice de qué entrega es un trozo", [m.tr("B3"), m.tr("B4")]);
c(!/\.\./.test(m.tr("B2") + m.tr("B5") + m.tr("L1")), "   sin puntos dobles");
c(nave("REGULAR", 3, []).tr("B3") === "", "🔴 y en un REGULAR en marcha, nada");
c(/\(ra\?votacionCaja\(\)\+rampaCaja\(ra\)\+directoCaja\(\):naveEntera\(\)\)/.test(N) && /#nave-app section\.rampa\{padding:/.test(require('fs').readFileSync(require('path').join(__dirname,'..','assets/css/stargate.css'),'utf8')), "🔴 lo urgente (votación, clase en directo) sale también en la rampa");
c(/ticketDelTema\(\)/.test(trozo("  function personaje(){", "  function nebulaDice(")), "   y el ticket");
c(/var ra=enRampa\(\);\s*if\(ra\) return/.test(trozo("  function nebulaDice(", "  function guiaDe")), "   NEBULA dice lo mismo que la tarjeta");
["rampa", "trozos"].forEach(f => c(H.indexOf("assets/js/" + f + ".js?v=") > 0 && H.indexOf("assets/js/" + f + ".js") < H.indexOf("assets/js/recluta.js"), "   " + f + ".js, antes que la Nave"));
c(/\.rampa-pasos\{/.test(CSS) && /\.rs-trozo\{/.test(CSS), "   con su CSS");

console.log("\n  · La clase, con los retos de su tipo de grupo");
{ const S = L("assets/js/sesion.js"), i = S.indexOf("  function catReto(){"), j = S.indexOf("  /** En qué semana se lanza un reto", i);
  const f = tipo => new Function("RET", "st", S.slice(i, j) + "; return {catReto, filaReto, nombreReto};")(RET, { tipo });
  const P = f("PUA"), G = f("REGULAR"), n = (T, id) => (RET[T].find(r => r[0] === id) || [])[1];
  c(P.nombreReto("B5") === n("PUA", "B5") && G.nombreReto("B5") === n("REGULAR", "B5") && n("PUA", "B5") !== n("REGULAR", "B5"), "🔴 cada grupo, el nombre de su reto", [P.nombreReto("B5"), G.nombreReto("B5")]);
  c(P.filaReto("L2", true) === null && !!G.filaReto("L2", true), "🔴 en un PUA no se anuncia un reto que no tiene");
  c(P.catReto().length === RET.PUA.length && G.catReto().length === RET.REGULAR.length, "   y la lista del tema es la suya");
  c(/var ids=catReto\(\)\.map/.test(S) && /var r=filaReto\(id, true\); if\(!r\) return ''/.test(S), "   y las dos pantallas la usan"); }

console.log("\n  Batería 174 · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
process.exit(fallos.length ? 1 : 0);
