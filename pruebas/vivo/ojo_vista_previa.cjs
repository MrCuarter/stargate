'use strict';
/**
 * «ASÍ SALDRÁ TU CLASE»: LA VISTA PREVIA DE VERDAD Y EL OJO DE CADA DIAPOSITIVA, CON DOS NAVEGADORES (29-nov)
 * ------------------------------------------------------------------------------------------------
 * Norberto, preparando el tema 5: «las miniaturas son del tema 6… Fíjate en DPG… cada diapo tiene un botón para ver u ocultar la
 * diapo. Solo afecta a cada docente». Las piezas son del motor (GamificaPro sdk/mazo.js → GP.mazo.vistaPrevia, claves, ojo;
 * sdk/notas.js → guardarOcultas). Lo que se mira, en la pantalla de verdad:
 *   1. «Configurar diapositivas» enseña las diapositivas DE VERDAD de la semana que se prepara (miniaturas pintadas, una por
 *      diapositiva y en su orden), y «Preparar» cambia de semana: las miniaturas cambian con ella (y la sesión de detrás también);
 *   2. la miniatura de cada sección es la de esa clase (no la captura fija);
 *   3. el ojo: ocultar una la quita de la clase de la docente y se guarda en SU ficha (mazos.<sesión>.ocultas); la portada, no;
 *   4. en directo, el recluta que la sigue tampoco la tiene; al volver a mostrarla, vuelve para los dos.
 *
 *   NODE_PATH=<carpeta con playwright> node pruebas/vivo/ojo_vista_previa.cjs   (SG_CAPTURAS=<carpeta>: guarda capturas)
 */
const fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const RAIZ = path.resolve(__dirname, "..", "..");
const BASE = "http://sg.lab/";
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato).slice(0, 500))); };
const dormir = ms => new Promise(r => setTimeout(r, ms));
const TIPOS = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".ttf": "font/ttf", ".mp3": "audio/mpeg" };

const TABLERO = { tipo: "REGULAR", nombre: "Lab ojo", inicio: "2026-10-05", pausas: [], reclutas: [{ fid: "f1", alias: "Recluta Uno", profe: "Ana" }],
  sesiones: { Ana: [] }, modOrdenSesion: {}, paneles: { Ana: "about:blank#panel-ana" } };
let GRUPO = { stargate: { sesiones: { Ana: [] }, modOrdenSesion: { Ana: [] } }, joinCode: "ABC123" };
let PERFIL = {};   // mod_profes/stargate__u-ana, de mentira

function motorDoble(quien) {
  return `(() => {
    const QUIEN = ${JSON.stringify(quien)}, TABLERO = ${JSON.stringify(TABLERO)};
    const vigilantes = [], perfil = [];
    try { localStorage.setItem("gpPresentador:sg-sesion", "simple"); } catch (e) {}   // («Una pantalla», recordado: sin la pregunta al emitir)
    window.__envivo = (d) => { vigilantes.forEach(f => f(JSON.parse(JSON.stringify(d || {})))); };
    window.__perfil = (d) => { perfil.forEach(f => f({ exists: () => true, data: () => JSON.parse(JSON.stringify(d || {})) })); };
    const M = {
      db: {}, doc: (db, col, id) => ({ col, id }),
      getDoc: (ref) => window.__nodoGrupo().then(g => ({ exists: () => true, data: () => g })),
      getDocs: () => Promise.resolve({ docs: [], forEach() {} }), collection() {}, query() {}, where() {},
      sesion: () => Promise.resolve(QUIEN === "docente" ? { uid: "u-ana", correo: "ana@lab.test" } : { uid: "u-rec", correo: "rec@lab.test" }),
      misPERs: () => Promise.resolve(QUIEN === "docente" ? [{ id: "g1", miNombre: "Ana", estado: "en marcha" }] : []),
      misGruposDeAlumno: () => Promise.resolve(QUIEN === "recluta" ? [{ per: "g1", ficha: "f1", profe: "Ana" }] : []),
      vigilarEnVivo: (per, f) => { vigilantes.push(f); window.__nodoLeer().then(d => f(d || {})); return () => {}; },
      publicarEnVivo: (per, cambios) => window.__nodoPublicar(cambios),
      apuntarFallo: () => true,
      vigilarVotaciones: (per, f) => { f([]); return () => {}; }, votaciones: () => Promise.resolve([]),
      miRespuesta: () => Promise.resolve(null), miPapeleta: () => Promise.resolve({}),
      reflexionesDe: () => Promise.resolve([]), marcasTicket: () => Promise.resolve({}),
      llamadaAbierta: () => Promise.resolve(null), fichajesDe: () => Promise.resolve([]),
      updateDoc: (ref, cambios) => window.__nodoGuardar(cambios), invitacion: () => "", codigoGenially: () => "", plantilla: () => "",
    };
    window.SG = window.SG || {};
    const poner = () => { window.SG.MOTOR = M; window.SG.FUENTE = { nombre: "firestore", tablero: () => Promise.resolve(JSON.parse(JSON.stringify(TABLERO))) }; };
    poner();
    let sg = window.SG; Object.defineProperty(window, "SG", { configurable: true, get: () => sg, set: (v) => { sg = v; poner(); } });
    // la ficha del docente (lo que hace motor.js al entrar: GP.notas.conectarFirestore), contra este proceso
    const BORRA = { __borra: true };
    const conectar = () => { if (QUIEN !== "docente" || !window.GP || !window.GP.notas) return;
      window.GP.notas.conectarFirestore({ db: {}, doc: (db, col, id) => ({ col, id }), serverTimestamp: () => 0, deleteField: () => BORRA,
        setDoc: (ref, d, op) => window.__nodoPerfil(ref.col + "/" + ref.id, JSON.parse(JSON.stringify(d, (k, v) => v === BORRA ? "__borra" : v))),
        onSnapshot: (ref, fn) => { perfil.push(fn); window.__nodoLeerPerfil().then(d => fn({ exists: () => true, data: () => d })); return () => {}; },
        uid: "u-ana", correo: "ana@lab.test", mod: "stargate" }); };
    addEventListener("DOMContentLoaded", () => setTimeout(() => { poner(); conectar(); document.dispatchEvent(new Event("sg:motor")); }, 50));
  })();`;
}
// como `setDoc(…, { merge: true })`: mezcla en hondo; "__borra" quita el campo
function mezclar(a, b) {
  const r = Object.assign({}, a || {});
  for (const k of Object.keys(b || {})) {
    if (b[k] === "__borra") delete r[k];
    else if (b[k] && typeof b[k] === "object" && !Array.isArray(b[k])) r[k] = mezclar(r[k], b[k]);
    else r[k] = b[k];
  }
  return r;
}

(async () => {
  const navegador = await chromium.launch({ executablePath: process.env.SG_CHROME || undefined, args: ["--no-sandbox"] });
  let envivo = {}; const alRecluta = [], alDocente = [];
  async function abrir(quien, url) {
    const ANCHO = Number(process.env.SG_ANCHO) || 1280, ALTO = Number(process.env.SG_ALTO) || 860;   // (SG_ANCHO=360: en un Android)
    const ctx = await navegador.newContext({ viewport: { width: ANCHO, height: ALTO } });
    await ctx.route("**/*", (ruta) => {
      const u = new URL(ruta.request().url());
      if (u.host !== "sg.lab") return ruta.abort();
      let f = path.join(RAIZ, decodeURIComponent(u.pathname));
      if (/\/(assets\/js\/motor\.js|motor\/(paquete|tablero)\.js|assets\/js\/fuente\.js)$/.test(u.pathname)) return ruta.fulfill({ status: 200, contentType: "text/javascript", body: "" });
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return ruta.fulfill({ status: 404, body: "" });
      ruta.fulfill({ status: 200, contentType: TIPOS[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) });
    });
    await ctx.exposeFunction("__nodoGrupo", () => GRUPO);
    await ctx.exposeFunction("__nodoLeer", () => envivo);
    await ctx.exposeFunction("__nodoLeerPerfil", () => PERFIL);
    await ctx.exposeFunction("__nodoPerfil", (ruta, d) => {
      if (ruta !== "mod_profes/stargate__u-ana") throw new Error("otra ficha: " + ruta);
      PERFIL = mezclar(PERFIL, d);
      alDocente.forEach(p => p.evaluate(x => window.__perfil && window.__perfil(x), PERFIL).catch(() => {}));
    });
    await ctx.exposeFunction("__nodoGuardar", (cambios) => { if (cambios["stargate.sesiones"]) GRUPO = Object.assign({}, GRUPO, { stargate: Object.assign({}, GRUPO.stargate, { sesiones: cambios["stargate.sesiones"] }) }); });
    await ctx.exposeFunction("__nodoPublicar", async (cambios) => {
      for (const k of Object.keys(cambios)) envivo[k] = Object.assign({}, envivo[k] || {}, cambios[k]);
      alRecluta.forEach(p => p.evaluate(d => window.__envivo && window.__envivo(d), envivo).catch(() => {}));
    });
    await ctx.addInitScript(motorDoble(quien));
    const p = await ctx.newPage();
    p.on("pageerror", e => console.log("      [" + quien + " · error] " + e.message.slice(0, 200)));
    await p.goto(BASE + url);
    return p;
  }
  const mazo = p => p.evaluate(() => Array.from(document.querySelectorAll(".barra-pasos .p")).map(b => b.getAttribute("title")));
  const enCual = p => p.evaluate(() => { const b = document.querySelector(".barra-pasos .p.on"); return b ? b.getAttribute("title") : null; });
  const hasta = async (p, fn, arg, s = 10) => { for (let i = 0; i < s * 5; i++) { try { if (await p.evaluate(fn, arg)) return true; } catch (e) {} await dormir(200); } return false; };
  const tiles = p => p.evaluate(() => Array.from(document.querySelectorAll(".m-vista .gpm-dia")).map(t => ({ k: t.getAttribute("data-k"), t: t.querySelector(".gpm-txt b").textContent,
    no: t.classList.contains("gpm-vp-no"), ojo: !!t.querySelector("[data-gpm-ojo]"), fijo: (t.querySelector(".gpm-vp-fijo") || {}).textContent || "" })));
  const CAP = process.env.SG_CAPTURAS;

  console.log("▶ «Así saldrá tu clase»: la vista previa de verdad y el ojo");
  const doc = await abrir("docente", "sesion.html?per=g1&sem=9");
  alDocente.push(doc);
  c(await hasta(doc, () => document.querySelectorAll(".barra-pasos .p").length > 3 && !!document.querySelector("#prep-cfg"), null, 20), "la sesión de la docente (semana 9) arranca con «Configurar diapositivas»");
  const deck9 = await mazo(doc);

  // 1 · las diapositivas de verdad de esa semana
  await doc.click("#prep-cfg");
  c(await hasta(doc, () => document.querySelectorAll(".m-vista .gpm-dia").length > 3), "🔴 la rueda enseña «Así saldrá tu clase», con una miniatura por diapositiva");
  let T = await tiles(doc);
  c(JSON.stringify(T.map(x => x.t)) === JSON.stringify(deck9), "   las de la semana 9, todas y en su orden (= la clase de detrás)", { rueda: T.map(x => x.t), clase: deck9 });
  c(await doc.evaluate(() => document.querySelector("[data-cfg-sem]").value) === "9" && /Semana 9 · Tema \d/.test(await doc.evaluate(() => { const s = document.querySelector("[data-cfg-sem]"); return s.options[s.selectedIndex].text; })),
    "   «Preparar: Semana 9 · Tema …» arriba");
  c(await hasta(doc, () => { const t = document.querySelector(".m-vista .gpm-dia .gpm-mini .sgm-escala .lienzo .dia"); return !!t && t.getBoundingClientRect().width > 100; }),
    "🔴 la miniatura es la diapositiva de verdad, pintada y encogida");
  c(await doc.evaluate(() => { const e = document.querySelector(".m-vista .sgm-escala"), m = e.parentNode; const r = e.getBoundingClientRect(), q = m.getBoundingClientRect(); return Math.abs(r.width - q.width) < 2 && Math.abs(r.height - q.height) < 2; }),
    "   y cabe justa en su recuadro 16:9");
  c(await doc.evaluate(() => !document.querySelector(".m-vista .sgm-escala [id]") && !document.querySelector(".m-vista .sgm-escala iframe")), "   (sin ids repetidos ni vídeos incrustados dentro)");
  c(T[0].fijo === "La portada va siempre" && !T[0].ojo && T.slice(1).every(x => x.ojo && !x.no), "   la portada, sin ojo («La portada va siempre»); las demás, con su ojo verde", T.slice(0, 3));
  // 2 · las secciones, con la miniatura de esta clase
  c(await doc.evaluate(() => !!document.querySelector('[data-mini-sec="portada"] .sgm-escala') && !document.querySelector(".m-sesion img.m-sec-img")),
    "🔴 la miniatura de cada sección es la de esta clase (ya no la captura fija)");
  c(await doc.evaluate(() => Array.from(document.querySelectorAll("[data-mini-sec].sin")).every(x => /No sale en esta clase/.test(x.textContent))),
    "   y la sección que esta semana no sale lo dice");
  c(await doc.evaluate(() => { const W = document.documentElement.clientWidth, caja = document.querySelector(".cfg-caja").getBoundingClientRect();
      return document.documentElement.scrollWidth <= W + 1 && caja.right <= W + 1 && Array.from(document.querySelectorAll(".m-vista .gpm-dia, .m-vista-sem select")).every(x => x.getBoundingClientRect().right <= caja.right + 1); }),
    "   nada se sale de la ventana ni de la pantalla (" + (Number(process.env.SG_ANCHO) || 1280) + " px)");
  if (CAP) await doc.screenshot({ path: path.join(CAP, "rueda-semana9-" + (Number(process.env.SG_ANCHO) || 1280) + ".png") });

  // «Preparar» otra semana
  await doc.selectOption("[data-cfg-sem]", "13");
  c(await hasta(doc, () => /Semana 13/.test(document.querySelector("#mazo .lienzo").textContent + document.querySelector(".sem-tira .s.on").textContent) || document.querySelector(".sem-tira .s.on").textContent === "13"),
    "🔴 «Preparar: Semana 13»: la sesión de detrás pasa a la 13");
  const deck13 = await mazo(doc); T = await tiles(doc);
  c(JSON.stringify(T.map(x => x.t)) === JSON.stringify(deck13) && JSON.stringify(deck13) !== JSON.stringify(deck9), "   y las miniaturas son las de la 13", { rueda: T.map(x => x.t), clase: deck13 });

  // 3 · el ojo
  const i = T.findIndex((x, j) => j > 1 && x.ojo && deck13.filter(t => t === x.t).length === 1);
  const quien = T[i];
  await doc.evaluate((n) => document.querySelectorAll(".m-vista .gpm-dia")[n].querySelector("[data-gpm-ojo]").click(), i);
  c(await hasta(doc, (n) => document.querySelectorAll(".m-vista .gpm-dia")[n].classList.contains("gpm-vp-no"), i), "🔴 al pulsar el ojo, la miniatura queda oculta («Oculta en tu clase en directo»)");
  c(await hasta(doc, () => /Solo cambia para ti/.test(document.querySelector(".gpm-vp-msg").textContent)), "   y lo dice: «Oculta: no saldrá… Solo cambia para ti.»");
  c(JSON.stringify((((PERFIL.mazos || {}).s13) || {}).ocultas) === JSON.stringify([quien.k]) && PERFIL.uid === "u-ana" && PERFIL.mod === "stargate",
    "🔴 se guarda en SU ficha: mod_profes/stargate__u-ana · mazos.s13.ocultas", PERFIL);
  c(await hasta(doc, (t) => !Array.from(document.querySelectorAll(".barra-pasos .p")).some(b => b.getAttribute("title") === t), quien.t), "🔴 y sale de su clase (la barra de pasos ya no la tiene)", await mazo(doc));
  c((await mazo(doc)).length === deck13.length - 1, "   solo esa");
  c((await tiles(doc)).length === deck13.length, "   (en la rueda sigue, apagada: para poder volver a ponerla)");
  c(!GRUPO.stargate.sesiones.Ana.length, "   el grupo no se toca (lo de los demás docentes, igual)");
  if (CAP) await doc.screenshot({ path: path.join(CAP, "rueda-ojo.png") });

  // la ampliada
  await doc.evaluate((n) => document.querySelectorAll(".m-vista .gpm-dia")[n].querySelector(".gpm-ver").click(), i);
  c(await hasta(doc, () => { const v = document.querySelector(".gpm-vp-grande"); return v && /oculta en tu clase/.test(v.querySelector(".gpm-g-cab small").textContent) && !!v.querySelector(".gpm-g-caja .sgm-escala") && !!v.querySelector(".gpm-g-cab [data-gpm-ojo].gpm-ojo-no"); }),
    "🔴 pulsarla la abre en grande, con su ojo rojo y «oculta en tu clase»");
  if (CAP) await doc.screenshot({ path: path.join(CAP, "ampliada.png") });
  await doc.keyboard.press("Escape");
  c(await hasta(doc, () => !document.querySelector(".gpm-vp-grande") && !!document.querySelector(".cfg-capa")), "   Esc cierra la ampliada (y la rueda sigue abierta)");
  await doc.evaluate(() => document.querySelector("[data-cfg-x]").click());

  // 4 · en directo, el recluta tampoco la tiene
  await doc.evaluate(() => { const b = document.querySelectorAll(".barra-pasos .p")[0]; b && b.click(); });
  const rec = await abrir("recluta", "sesion.html?per=g1&embed=1&seguir=1");
  alRecluta.push(rec);
  c(await hasta(rec, () => document.querySelectorAll(".barra-pasos .p").length > 3, null, 20), "la sesión del recluta arranca");
  await doc.click("#ses-directo");
  let igual = false;
  for (let n = 0; n < 40 && !igual; n++) { igual = JSON.stringify(await mazo(doc)) === JSON.stringify(await mazo(rec)); if (!igual) await dormir(250); }
  c(igual && !(await mazo(rec)).includes(quien.t), "🔴 en directo, el recluta tiene el mismo mazo: sin la que ella ha ocultado", { docente: await mazo(doc), recluta: await mazo(rec) });
  c(JSON.stringify(envivo.sesion.mazo.ojo) === JSON.stringify([quien.k]), "   (va en el mazo que emite: `ojo`)", envivo.sesion.mazo);

  // y vuelve a ponerla
  await doc.click("#prep-cfg");
  await hasta(doc, () => document.querySelectorAll(".m-vista .gpm-dia").length > 3);
  await doc.evaluate((n) => document.querySelectorAll(".m-vista .gpm-dia")[n].querySelector("[data-gpm-ojo]").click(), i);
  c(await hasta(doc, (t) => Array.from(document.querySelectorAll(".barra-pasos .p")).some(b => b.getAttribute("title") === t), quien.t), "🔴 con el ojo otra vez verde, vuelve a su clase");
  c(!((PERFIL.mazos || {}).s13 || {}).ocultas, "   y su lista se quita de la ficha", PERFIL.mazos);
  igual = false;
  for (let n = 0; n < 40 && !igual; n++) { igual = JSON.stringify(await mazo(doc)) === JSON.stringify(await mazo(rec)); if (!igual) await dormir(250); }
  c(igual && (await mazo(rec)).includes(quien.t), "   y al recluta, también", { docente: await mazo(doc), recluta: await mazo(rec) });
  const errores = await doc.evaluate(() => window.__errores || 0);
  c(!errores, "   sin errores");

  // 5 · 30-nov · LA RUEDA DEL PANEL TRAE AQUÍ (Norberto: «debería verse siempre, no quiero rastros de cosas viejas»): con
  // ?configurar=1 la sesión abre sola esta ventana (la buena, con el ojo); al cerrarla, el parámetro se va
  console.log("▶ Desde la rueda del panel: sesion.html?…&configurar=1");
  const cfg = await abrir("docente", "sesion.html?per=g1&configurar=1");
  c(await hasta(cfg, () => document.querySelectorAll(".m-vista .gpm-dia").length > 3, null, 20), "🔴 se abre sola «Configurar las diapositivas», con las de verdad y su ojo");
  c(await cfg.evaluate(() => document.querySelectorAll(".m-vista .gpm-dia [data-gpm-ojo]").length > 2), "   (con el ojo en cada una)");
  c(await cfg.evaluate(() => !document.querySelector(".m-notas-r")), "   y nada de la ventana vieja de secciones");
  await cfg.evaluate(() => document.querySelector("[data-cfg-x]").click());
  c(await hasta(cfg, () => !/configurar=1/.test(location.search)), "   al cerrarla, el ?configurar=1 se va (recargar no la vuelve a abrir)");
  const consola = fs.readFileSync(path.join(RAIZ, "assets/js/consola.js"), "utf8");
  c(/function abrirCfgSesion\(per\) \{[\s\S]{0,1600}?configurar=1/.test(consola), "🔴 y la rueda del panel (consola) lleva a la sesión con ?configurar=1");

  await navegador.close();
  console.log("\n  «Así saldrá tu clase» · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
  if (fallos.length) process.exit(1);
})().catch(e => { console.error(e); process.exit(1); });
