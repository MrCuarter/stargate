'use strict';
/**
 * BATERÍA 175 · LA VÍA RÁPIDA, TU CLASE EN TRES PASOS Y EL EXAMEN EN LOS RETOS (22-dic-2026)
 *
 * Propuestas 4, 5, 8 y 11 del balance de la primera promoción. Las cuentas son del motor (GP.rampa.tardia, GP.hojaSemana y GP.trozos);
 * aquí se comprueban los datos, las dos pantallas y lo que no puede pasar: enseñar un reto que aún no se ha explicado, tocar a quien
 * llegó a tiempo o filtrar algo del examen que no fuera ya público.
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, ".."), L = f => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };
const N = L("assets/js/recluta.js"), H = L("recluta.html"), K = L("consola.html"), CJ = L("assets/js/consola.js");
const lee = (T, k) => { const i = T.indexOf("window." + k + "="); if (i < 0) return null; const j = i + k.length + 8; let n = 0, q = false, e = false;
  for (let x = j; x < T.length; x++) { const h = T[x]; if (e) { e = false; continue; } if (h === "\\") { e = true; continue; } if (h === '"') q = !q; if (q) continue;
    if (h === "{" || h === "[") n++; if (h === "}" || h === "]") { n--; if (!n) return JSON.parse(T.slice(j, x + 1)); } } return null; };
const V = lee(H, "SG_VIA_RAPIDA"), RET = lee(H, "SG_RETOS"), SEM = lee(H, "SG_SEM_RETO"), EX = lee(H, "SG_EXAMEN_RETOS"), RAMPA = lee(H, "SG_RAMPA");
const cx = { console }; cx.window = cx; vm.createContext(cx);
["assets/js/rampa", "assets/js/trozos", "assets/js/hojaSemana", "motor/semanas"].forEach(f => vm.runInContext(L(f + ".js"), cx));
const trozo = (T, a, b) => { const i = T.indexOf(a), j = T.indexOf(b, i); if (i < 0 || j < 0) throw new Error("no encuentro " + a); return T.slice(i, j); };

console.log("\n▶ 175 · La vía rápida, tu clase en tres pasos y el examen en los retos");
console.log("\n  · La vía rápida: los datos");
["REGULAR", "PUA"].forEach(t => {
  c(V[t].elige.every(id => RET[t].some(x => x[0] === id)), "las elegidas existen en un " + t, V[t].elige);
  c(V[t].elige.every(id => SEM[t][id] < V[t].desde), "🔴   y ya se han explicado cuando llega alguien tarde", V[t].elige.map(id => SEM[t][id]));
  c(V[t].desde > ((RAMPA[t] || {}).semanas || 0), "   no se pisa con la rampa de entrada"); });

console.log("\n  · La vía rápida: la pantalla");
const INI = "2026-10-05", DIA = 864e5;
const enSemana = n => Date.parse(cx.SGSEMANAS.inicioDeSemana(INI, n, []) + "T12:00:00") + DIA;
const nave = (tipo, alta, semana, hechos, op) => { op = op || {}; const m = { window: null, GP: cx.GP, SGSEMANAS: cx.SGSEMANAS, console, document: { addEventListener() {} }, render() {},
    esc: x => String(x == null ? "" : x), SG_RETOS: RET, SG_SEM_RETO: SEM, SG_RAMPA: RAMPA, SG_VIA_RAPIDA: V, SG_EXAMEN_RETOS: EX, SG_ACTIVIDADES: [], tarjetaReto: t => "[TARJETA " + t[0] + "]",
    st: { estado: "en", actual: semana, naveEntera: op.entera, yo: { retos: hechos, alta: alta ? enSemana(alta) : 0 }, d: { tipo, inicio: INI, pausas: [] } } }; m.window = m; vm.createContext(m);
  vm.runInContext("function esPUA(){return st.d.tipo==='PUA';}\n" + trozo(N, "  function semanaDeLanzamiento(id){", "  function retoPorLanzar(") + trozo(N, "  function nombreDeReto(id){", "\n  /**")
    + trozo(N, "  function trozoDeEntrega(id){", "  function actividadDeReto(id){") + trozo(N, "  function rampa(){", "  function personaje(){") + "\n;this.r=enRampa;this.caja=function(){return rampaCaja(enRampa());};this.tr=trozoDeEntrega;", m); return m; };
let e = nave("REGULAR", 7, 7, []).r(), h = nave("REGULAR", 7, 7, []).caja();
c(!!e && e.tardia && e.pasos.length === 3, "🔴 quien se alista en la semana 7 ve tres misiones", e);
c(/Empieza por aquí/.test(h) && /no tienes que ponerte al día con todo/.test(h) && (h.match(/\[TARJETA/g) || []).length === 1, "   con «Empieza por aquí» y una sola tarjeta");
c(/data-nave-entera/.test(h), "🔴 y «Ver toda mi Nave»: a nadie se le encierra");
let malas = []; ["REGULAR", "PUA"].forEach(t => { const total = t === "PUA" ? 8 : 15;
  for (let a = V[t].desde; a <= total; a++) for (let s = a; s <= total; s++) { const x = nave(t, a, s, []).r();
    if (s <= a + V[t].semanas - 1) { if (!x) malas.push([t, a, s, "sin vía"]); else x.pasos.forEach(p => { if (SEM[t][p.id] > a || !/^(A0|[LB]\d)$/.test(p.id)) malas.push([t, a, s, p.id]); }); }
    else if (x) malas.push([t, a, s, "no acaba"]); } });
c(!malas.length, "🔴 en cualquier semana: nunca un reto sin explicar, ni un evento, ni el examen; y se acaba sola", malas.slice(0, 5));
c(!nave("REGULAR", 1, 7, []).r() && !nave("REGULAR", V.REGULAR.desde - 1, 7, []).r(), "🔴 quien llegó a tiempo no nota nada, aunque no haya hecho nada");
c(!nave("REGULAR", 0, 7, []).r(), "   y si no se sabe cuándo se dio de alta, tampoco");
c(!nave("REGULAR", 7, 7, ["A0", "B1", "L2"]).r(), "   con tres misiones hechas, la Nave entera");
c(!nave("REGULAR", 7, 7, [], { entera: true }).r(), "   y también si la abre");
e = nave("PUA", 1, 1, []).r(); c(!!e && !e.tardia, "   en un PUA que empieza, la rampa de siempre", e);
c(/capsPendientes\(\)\{[\s\S]{0,400}solo\|\|c\.clave==='c1'|!solo\|\|c\.clave==='c1'/.test(N), "   NEBULA no suelta diez capítulos seguidos el primer día");
{ // 22-dic (noche) · fuera ya de la vía rápida: un capítulo al día, con la función de verdad
  const cuerpo = N.slice(N.indexOf("function capsPendientes(){"), N.indexOf("function marcarCap("));
  const pend = (vistos, tarde) => new Function("capsVistos", "enRampa", "capsAbiertos", "PASOS_CAP", "llegoTarde", cuerpo + "; return capsPendientes().map(function(x){return x.clave});")(
    () => vistos, () => null, () => ["c1", "c2", "c3", "c4"].map(k => ({ clave: k })), { c2: 1, c3: 1, c4: 1 }, () => tarde);
  const hoy = { estado: "hecho", fecha: Date.now() }, ayer = { estado: "hecho", fecha: Date.now() - 864e5 };
  c(JSON.stringify([pend({ c1: ayer }, true), pend({ c1: ayer, c2: hoy }, true), pend({ c1: ayer, c2: ayer }, true)]) === '[["c2"],[],["c3"]]', "🔴 quien llegó tarde: un capítulo al día, aunque recargue la Nave");
  c(pend({ c1: hoy }, false).length === 3, "   y quien llegó a tiempo, los que le tocan, como siempre");
}
c(/yo_\.alta = /.test(L("assets/js/fuente.js")), "   la Nave recibe la fecha de alta");

console.log("\n  · El examen, en los retos");
const pub = JSON.stringify(lee(H, "SG_AYUDA_RETOS") || H);
c(EX.every(x => RET.REGULAR.some(t => t[0] === x[0])) && new Set(EX.map(x => x[0])).size === EX.length, "cada fila es un reto que existe, sin repetir");
c(EX.every(x => x[1].length <= 90 && !/rúbrica|criterio|puntua|nota/i.test(x[1])), "🔴 en corto y sin nada de la rúbrica", EX.filter(x => x[1].length > 90 || /rúbrica|criterio|puntua|nota/i.test(x[1])));
c(["logo", "portada", "producto", "enlace"].every(p => new RegExp(p, "i").test(pub)), "🔴 las piezas que nombra ya estaban en la ficha pública del examen");
let m = nave("REGULAR", 1, 3, []);
c(/Te prepara para el examen:/.test(m.tr("L1")) && m.tr("XS") === "" && m.tr("A0") === "", "   sale en la ficha del reto, y no en el propio examen", m.tr("L1"));
c(!/examen/.test(nave("PUA", 1, 3, []).tr("L1")), "🔴 en un PUA no hay examen: no se nombra");

console.log("\n  · Tu clase en tres pasos");
const HER = lee(K, "SG_HERRAMIENTA_CLASE"), SEMS = lee(K, "SG_SEMANAS"), CAT = JSON.parse(L("motor/catalogo.json")), SR = lee(K, "SG_SEM_RETO");
c(!!HER && SEMS.every((x, i) => HER.REGULAR[i + 1] !== undefined) && [1, 2, 3, 4, 5, 6, 7, 8].every(i => HER.PUA[i] !== undefined), "todas las semanas dicen su herramienta (o que no hay)");
c(Object.values(HER.REGULAR).concat(Object.values(HER.PUA)).every(t => !/ y |\+/.test(t)), "🔴 una sola por clase", HER);
c(/hojaSemana\.js[^>]*><\/script>[\s\S]*?consola\.js/.test(K), "   la pieza del motor se carga antes que la consola");
const hoja = (tipo, sem) => { const k = { window: null, GP: cx.GP, console, SG_SEMANAS: SEMS, SG_HERRAMIENTA_CLASE: HER, SG_CIERRE_CLASE: 60, esc: x => String(x == null ? "" : x), ico: x => "[" + x + "]",
    semanaDe: (S, s) => S.tipo === "PUA" ? SEMS.filter(x => x.tema_n === Math.min(s, 8))[0] : SEMS[s - 1] }; k.window = k; vm.createContext(k);
  vm.runInContext(trozo(CJ, "  function hojaDeLaSemana(", "  /** Y si esta semana") + trozo(CJ, "  function temasDelCurso(", "  function temaPorDefecto(") + ";this.h=hojaDeLaSemana;", k);
  const estos = CAT.retos[tipo].filter(r => (SR[tipo] || {})[r.id] === sem); return { h: k.h({ tipo }, sem, estos, tipo), estos }; };
malas = []; const tickets = { REGULAR: 0, PUA: 0 };
[["REGULAR", 15], ["PUA", 8]].forEach(([t, n]) => { for (let s = 1; s <= n; s++) { const x = hoja(t, s); if ((x.h.match(/<li data-hs/g) || []).length !== 3) malas.push([t, s, "pasos"]);
  if (/undefined|null|NaN|\[object/.test(x.h)) malas.push([t, s, "hueco"]); const corto = r => r.titulo.replace(/\s*\([^()]*\)\s*$/, "").replace(/^Reto/, "reto");
  if (!x.estos.every(r => x.h.includes(corto(r)) === !/^[XS]\d/.test(r.id))) malas.push([t, s, "reto"]); if (/ticket de salida/.test(x.h)) tickets[t]++; } });
c(!malas.length, "🔴 cada semana, tres pasos y el reto que toca, sin huecos", malas.slice(0, 5));
c(tickets.REGULAR === new Set(SEMS.map(x => x.tema_n)).size && tickets.PUA === 8, "🔴 el ticket, una vez por tema: la semana en la que acaba", tickets);
c(/data-copiar="Mi clase de la semana 1 en tres pasos/.test(hoja("REGULAR", 1).h), "   se copia con un botón");
c(/bloqueHoyToca/.test(CJ) && CJ.indexOf("hs-caja") < CJ.indexOf("card pt-hoy") && /ENSAYA \|\| !MOTOR\.historialLlamadas/.test(CJ), "   va encima de «Hoy toca», y en el ensayo no pregunta al servidor");
c(/historialLlamadas/.test(L("assets/js/motor.js").split("presentesDeHoy, ")[1].slice(0, 40)), "   la consola puede preguntar si ya se pasó lista");
c(!/Actividad \d|Escape UNI/.test(Array.from({ length: 15 }, (_, i) => hoja("REGULAR", i + 1).h).join("")), "🔴 ni «lanza» una actividad de la UNIR (se entrega) ni destapa el reto secreto");
c(/@media \(max-width:820px\)\{\.hs-pasos/.test(L("assets/css/stargate.css")), "   en el móvil, uno debajo de otro");

console.log("\n  Batería 175 · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
process.exit(fallos.length ? 1 : 0);
