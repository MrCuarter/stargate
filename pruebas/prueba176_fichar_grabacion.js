'use strict';
/**
 * BATERÍA 176 · FICHAR VIENDO LA GRABACIÓN (22-dic-2026)
 *
 * Propuesta 7 del balance de la primera promoción. Quién puede, si la respuesta vale y lo que se cobra lo decide el servidor (GamificaPro
 * `modDiferido`, con sus pruebas allí). Aquí, las dos pantallas y lo que no puede pasar: que salga sin que el docente lo haya activado,
 * que estorbe a una llamada en directo, que se vea en el ensayo o el simulacro, o que la respuesta viaje a la web.
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, ".."), L = f => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };
const N = L("assets/js/recluta.js"), CJ = L("assets/js/consola.js"), M = L("assets/js/motor.js");
const trozo = (T, a, b) => { const i = T.indexOf(a), j = T.indexOf(b, i); if (i < 0 || j < 0) throw new Error("no encuentro " + a); return T.slice(i, j); };
const esc = x => String(x == null ? "" : x).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
const T0 = Date.parse("2026-10-14T18:00:00+02:00"), T1 = T0 + 7 * 864e5;
const espera = () => new Promise(r => setTimeout(r, 5));
/** Un documento mínimo: cada #id del último HTML pintado es un objeto con lo que usan las pantallas. */
const paginas = () => { const els = {}; return { els, el: id => els[id] || (els[id] = { id, value: "", textContent: "", innerHTML: "", hidden: false, disabled: false, focus() { this.enfocado = true; }, setAttribute() {}, querySelectorAll: () => [] }) }; };

(async () => {
  console.log("\n▶ 176 · Fichar viendo la grabación");
  console.log("\n  · La pieza llega a las tres páginas");
  ["recluta.html", "consola.html", "ensayo.html"].forEach(p => c((L(p).match(/assets\/js\/diferido\.js/g) || []).length === 1, p + " la carga una vez"));
  c(!/respuesta/.test(trozo(L("assets/js/diferido.js"), "function pendientesDe", "crear")), "🔴 y lo que se lee del grupo no trae la respuesta");
  c(/diferidosPendientes/.test(M) && /SDK\.llamador/.test(M) && /diferido\(\)\.fichar\(perId, sesionId, fichaId, respuesta\)/.test(M), "el motor de la web pasa por la función del servidor");

  console.log("\n  · La Nave");
  const nave = (op) => { op = op || {}; const P = paginas(), dichos = [], llamadas = []; let pintadas = 0;
    const m = { console, setTimeout, SIMULACRO: !!op.simulacro, per: "G1", esc, motorNuevo: () => op.nuevo !== false, enDemo: () => !!op.demo, puntoDe: () => ({}), aviso: t => dichos.push(t), render: () => { pintadas++; },
      refrescarYCelebrar: () => dichos.push("CELEBRA"), document: { getElementById: id => P.el(id) },
      st: Object.assign({ yo: { ficha: "F1", profe: "P1", xp: 0 }, d: { escuadrones: [{ id: "E1", comandante: "P1" }, { id: "E2", comandante: "P2" }] } }, op.st || {}),
      SG: { MOTOR: { diferidosPendientes: (g, mia) => { llamadas.push(["lee", g]); m.mia = mia; return Promise.resolve(op.lista || []); }, ficharDiferido: (...a) => { llamadas.push(a); return op.falla ? Promise.reject(new Error(op.falla)) : Promise.resolve(op.r || { ok: true, xp: 10 }); } } } };
    m.window = m; vm.createContext(m); vm.runInContext(trozo(N, "  function fechaLarga(t){", "  function reloj(seg){") + "\n;this.caja=avisoDiferido;this.mira=mirarDiferidos;this.ficha=ficharGrabacion;", m);
    return { m, P, dichos, llamadas, pintadas: () => pintadas }; };
  const UNA = [{ id: "S1", inicio: T0, hasta: T1, pregunta: "¿Qué <b>palabra</b> se dice?" }];
  let n = nave(); n.m.mira(); await espera();
  c(n.m.caja() === "" && n.pintadas() === 0, "🔴 si su docente no la ha puesto, no sale nada ni se repinta");
  n.m.mira(); await espera(); c(n.llamadas.length === 1, "   y se pregunta una vez por visita", n.llamadas);
  n = nave({ lista: UNA }); n.m.mira(); await espera(); let h = n.m.caja();
  c(/miércoles, 14 de octubre/.test(h) && /miércoles, 21 de octubre/.test(h) && n.pintadas() === 1, "con ella: el día de la clase y hasta cuándo", h);
  c(!/<b>palabra/.test(h) && /&lt;b>palabra/.test(h), "🔴   lo que escribe el docente no se cuela como HTML");
  c(/<label for="dif-in">/.test(h) && /id="dif-in"/.test(h) && !/undefined|null|NaN/.test(h), "   el campo tiene su etiqueta");
  n.m.st.llamada = { id: "X" }; c(n.m.caja() === "", "🔴 con una llamada en directo abierta, primero va la llamada");
  n.m.st.fichado = true; c(n.m.caja() !== "", "   y vuelve cuando ya ha fichado");
  n.m.st.yo.congelado = true; c(n.m.caja() === "", "   quien está congelado no la ve");
  c(n.m.mia({}) && n.m.mia({ restrictedFactionId: "E1" }) && !n.m.mia({ restrictedFactionId: "E2" }), "🔴 la de otro escuadrón no sale, como en la llamada");
  for (const op of [{ simulacro: true }, { demo: true }, { nuevo: false }]) { const x = nave(Object.assign({ lista: UNA }, op)); x.m.mira(); await espera(); c(!x.llamadas.length, "   ni se pregunta en " + JSON.stringify(op)); }
  n = nave({ lista: UNA }); n.m.mira(); await espera(); n.m.ficha(); c(n.llamadas.length === 1 && /Escribe la respuesta/.test(n.P.el("dif-msg").textContent), "sin escribir nada, no se envía");
  n.P.el("dif-in").value = "  faro "; n.m.ficha(); n.m.ficha; await espera();
  c(JSON.stringify(n.llamadas[1]) === JSON.stringify(["G1", "S1", "F1", "faro"]) && n.dichos.includes("CELEBRA") && n.m.caja() === "", "🔴 al acertar: ficha, se celebra y la tarjeta se va", [n.llamadas, n.dichos]);
  n = nave({ lista: UNA, falla: "No es esa. Te quedan 4 intentos hoy." }); n.m.mira(); await espera(); n.P.el("dif-in").value = "gato"; n.m.ficha(); await espera();
  c(/Te quedan 4/.test(n.P.el("dif-msg").textContent) && n.P.el("dif-ok").disabled === false && n.m.caja() !== "", "🔴 al fallar: lo dice con las palabras del servidor y puede probar otra vez");
  n = nave({ lista: UNA, r: { ok: true, repetido: true } }); n.m.mira(); await espera(); n.P.el("dif-in").value = "faro"; n.m.ficha(); await espera();
  c(!n.dichos.includes("CELEBRA") && /Ya constabas/.test(n.dichos[0]), "   si ya constaba, no se celebra dos veces", n.dichos);
  c(/avisoPase\(\)\+avisoDiferido\(\)/.test(N) && /st\.difTexto=di\.value/.test(N), "   va detrás de la llamada, y al repintar no se pierde lo escrito");

  console.log("\n  · La portada del docente");
  const consola = (L_, op) => { op = op || {}; const P = paginas(), llamadas = []; const m = { console, esc, PER: "G1", ENSAYA: !!op.ensaya, $: s => P.el(s.slice(1)), Array, Promise,
      MOTOR: { misClasesGrabadas: g => { llamadas.push(["lee", g]); return Promise.resolve(L_); }, abrirDiferido: (...a) => { llamadas.push(a); return op.falla ? Promise.reject(new Error(op.falla)) : Promise.resolve({ ok: true }); }, cerrarDiferido: (...a) => { llamadas.push(a); return Promise.resolve({ ok: true }); } } };
    vm.createContext(m); vm.runInContext(trozo(CJ, "  function grabacionHtml(", "  function bloqueHoyToca(") + "\n;this.html=grabacionHtml;this.pinta=pintarGrabacion;", m); return { m, P, llamadas }; };
  const LIB = { id: "S1", inicio: T0, abierta: false }, PUE = { id: "S2", inicio: T0 - 7 * 864e5, abierta: true, pregunta: "¿Qué <i>x</i>?", hasta: T1 };
  let k = consola([]); c(k.m.html([]) === "", "🔴 sin ninguna clase dada, no sale nada: cero ruido");
  h = k.m.html([LIB]); c(/Poner la palabra clave/.test(h) && /id="hs-dif-caja" hidden/.test(h) && !/data-dif-cerrar/.test(h), "con una clase dada: el botón, y el formulario plegado", h);
  h = k.m.html([PUE]); c(/data-dif-cerrar="S2"/.test(h) && !/hs-dif-ed/.test(h) && /&lt;i>/.test(h) && !/undefined|null|NaN/.test(h), "con la pregunta puesta: hasta cuándo, y «Cerrar»", h);
  k = consola([LIB], { ensaya: true }); k.m.pinta(); await espera(); c(!k.llamadas.length, "   en la consola de ensayo no llama a nada");
  k = consola([LIB]); k.m.pinta(); await espera(); k.P.el("hs-dif-ok").onclick(); c(k.llamadas.length === 1 && /Escribe la palabra clave/.test(k.P.el("hs-dif-msg").textContent), "sin palabra clave no se guarda");
  k.P.el("hs-dif-r").value = " Faro "; k.P.el("hs-dif-clase").value = "S1"; k.P.el("hs-dif-p").value = "¿Qué palabra?"; k.P.el("hs-dif-ok").onclick(); await espera(); await espera();
  c(JSON.stringify(k.llamadas[1]) === JSON.stringify(["G1", "S1", { respuesta: "Faro", pregunta: "¿Qué palabra?" }]) && /ya les sale/.test(k.P.el("hs-dif-msg").textContent), "🔴 se guarda y lo dice", k.llamadas);
  k = consola([LIB], { falla: "Aún está en directo." }); k.m.pinta(); await espera(); k.P.el("hs-dif-r").value = "faro"; k.P.el("hs-dif-ok").onclick(); await espera();
  c(/Aún está en directo/.test(k.P.el("hs-dif-msg").textContent) && k.P.el("hs-dif-ok").disabled === false, "   si el servidor dice que no, se ve por qué y puede repetir");
  c(/teacherId === yo\.uid/.test(M), "🔴 cada docente ve solo las clases en las que pasó lista");

  console.log("\n  · Los textos");
  const EC = L("en-claro.html");
  c(!/solo está abierta en clase/.test(EC) && /Poner la palabra clave/.test(EC), "🔴 «En claro» ya no dice que solo se ficha en directo");
  c(/id: "fichar_grabada"/.test(L("assets/js/nebula-faq.js")), "   y NEBULA sabe contestarlo");
  const css = L("assets/css/stargate.css"); c(/\.dif-fila input\{[^}]*min-height:44px[^}]*text-transform:none/.test(css), "   el campo se toca bien en el móvil y no sale en mayúsculas");

  console.log("\n  Batería 176 · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
  process.exit(fallos.length ? 1 : 0);
})();
