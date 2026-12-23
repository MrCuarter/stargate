'use strict';
/**
 * EL PANEL LATERAL DE LA CLASE Y «MÁS», CON NAVEGADOR (23-dic · la batería 178 lo prueba por piezas)
 * ---------------------------------------------------------------------------------------------------
 * Motor doble (sin Firebase), como en directo_mismo_mazo.cjs. Docente: pocos botones a la vista, «Más», la pestaña de «Herramientas»
 * (clic, arrastre, Esc) y la diapositiva que se aparta. Recluta: el panel sale solo con una pregunta o una votación, se esconde al contestar,
 * obedece a la pestaña, sobrevive a un repintado y en el móvil va debajo. En cada tamaño: nada desborda y la pestaña no tapa los mandos.
 *
 *   NODE_PATH=$(npm root -g) node pruebas/vivo/panel_lateral.cjs     (SG_CAPTURAS=<carpeta>: guarda las capturas)
 */
const fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const RAIZ = path.resolve(__dirname, "..", "..");
const BASE = "http://sg.lab/";
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato).slice(0, 500))); };
const dormir = ms => new Promise(r => setTimeout(r, ms));
const TIPOS = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2" };

// el tablero que reciben los dos al cargar: Ana NO tenía nada apagado (el recluta se queda con esto)
const TABLERO = { tipo: "REGULAR", nombre: "Lab directo", inicio: "2026-10-05", pausas: [], reclutas: [{ fid: "f1", alias: "Recluta Uno", profe: "Ana" }],
  sesiones: { Ana: [] }, modOrdenSesion: {}, paneles: { Ana: "about:blank#panel-ana" } };
// lo que lee la docente al entrar (configFresca): ya ha apagado «Novedades» (el recluta cargó antes y aún la tiene)
let GRUPO = { stargate: { sesiones: { Ana: ["novedades"] }, modOrdenSesion: { Ana: [] } }, joinCode: "ABC123" };

function motorDoble(quien) {
  // se inyecta antes que nada: window.__nodo* son puentes a este proceso
  return `(() => {
    const QUIEN = ${JSON.stringify(quien)}, TABLERO = ${JSON.stringify(TABLERO)};
    const vigilantes = [];
    window.__envivo = (d) => { vigilantes.forEach(f => f(JSON.parse(JSON.stringify(d || {})))); };
    const M = {
      db: {}, doc: (db, col, id) => ({ col, id }),
      getDoc: (ref) => window.__nodoGrupo().then(g => ({ exists: () => true, data: () => g })),
      getDocs: () => Promise.resolve({ docs: [], forEach() {} }), collection() {}, query() {}, where() {},
      sesion: () => Promise.resolve(QUIEN === "docente" ? { uid: "u-ana", correo: "ana@lab.test" } : { uid: "u-rec", correo: "rec@lab.test" }),
      misPERs: () => Promise.resolve(QUIEN === "docente" ? [{ id: "g1", miNombre: "Ana", estado: "en marcha" }] : []),
      misGruposDeAlumno: () => Promise.resolve(QUIEN === "recluta" ? [{ per: "g1", ficha: "f1", profe: "Ana" }] : []),
      vigilarEnVivo: (per, f) => { vigilantes.push(f); window.__nodoLeer().then(d => f(d || {})); return () => {}; },
      publicarEnVivo: (per, cambios) => window.__nodoPublicar(cambios),
      apuntarFallo: (e, p) => { window.__apuntados = (window.__apuntados || []).concat([p + ":" + (e && e.code)]); return true; },
      vigilarVotaciones: (per, f) => { window.__votos = f; f([]); return () => {}; }, votaciones: () => Promise.resolve([]),
      miRespuesta: () => Promise.resolve(window.__yaRespondi || null), responderPregunta: (per, id, f, a, txt) => { window.__enviado = txt; return Promise.resolve(); }, miPapeleta: () => Promise.resolve({}),
      reflexionesDe: () => Promise.resolve([]), marcasTicket: () => Promise.resolve({}),
      llamadaAbierta: () => Promise.resolve(null), fichajesDe: () => Promise.resolve([]),
      updateDoc: (ref, cambios) => window.__nodoGuardar(cambios), invitacion: () => "", codigoGenially: () => "", plantilla: () => "",
    };
    window.SG = window.SG || {};
    const poner = () => { window.SG.MOTOR = M; window.SG.FUENTE = { nombre: "firestore", tablero: () => Promise.resolve(JSON.parse(JSON.stringify(TABLERO))) }; };
    poner();
    let sg = window.SG; Object.defineProperty(window, "SG", { configurable: true, get: () => sg, set: (v) => { sg = v; poner(); } });
    addEventListener("DOMContentLoaded", () => setTimeout(() => { poner(); document.dispatchEvent(new Event("sg:motor")); }, 50));
  })();`;
}

(async () => {
  const navegador = await chromium.launch({ executablePath: process.env.SG_CHROME || undefined, args: ["--no-sandbox"] });
  const CAP = process.env.SG_CAPTURAS; if (CAP) fs.mkdirSync(CAP, { recursive: true });
  async function abrir(quien, url, w, h, tactil) {
    const est = { envivo: {} };
    const ctx = await navegador.newContext({ viewport: { width: w, height: h }, isMobile: !!tactil, hasTouch: !!tactil });
    await ctx.route("**/*", (ruta) => {
      const u = new URL(ruta.request().url());
      if (u.host !== "sg.lab") return ruta.abort();
      const f = path.join(RAIZ, decodeURIComponent(u.pathname));
      if (/\/(assets\/js\/motor\.js|motor\/(paquete|tablero)\.js|assets\/js\/fuente\.js)$/.test(u.pathname)) return ruta.fulfill({ status: 200, contentType: "text/javascript", body: "" });
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return ruta.fulfill({ status: 404, body: "" });
      ruta.fulfill({ status: 200, contentType: TIPOS[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) });
    });
    await ctx.exposeFunction("__nodoGrupo", () => GRUPO);
    await ctx.exposeFunction("__nodoLeer", () => est.envivo);
    await ctx.exposeFunction("__nodoGuardar", () => {});
    await ctx.exposeFunction("__nodoPublicar", (c2) => { for (const k of Object.keys(c2)) est.envivo[k] = Object.assign({}, est.envivo[k] || {}, c2[k]); });
    await ctx.addInitScript(motorDoble(quien));
    const p = await ctx.newPage(); p.est = est;
    p.on("pageerror", e => { fallos.push("error de página"); console.log("      [" + quien + " · error] " + e.message.slice(0, 200)); });
    await p.goto(BASE + url);
    await p.waitForFunction(() => document.querySelectorAll(".barra-pasos .p").length > 3, null, { timeout: 20000 });
    await p.evaluate(() => { if (window.SG && SG.GUIA) SG.GUIA.recorrido = () => {}; });   // (la guía de NEBULA tapa lo que aquí se pulsa)
    await dormir(500);
    p.pon = async (d) => { Object.assign(est.envivo, d); await p.evaluate(x => window.__envivo(x), est.envivo); };
    return p;
  }
  const foto = async (p, n) => { if (CAP) await p.screenshot({ path: path.join(CAP, n + ".png") }); };
  /** Las medidas que importan: la diapositiva, el panel, la pestaña, y si la pestaña pisa algún mando. */
  const mide = (p) => p.evaluate(() => {
    const q = s => document.querySelector(s), r = e => { if (!e || e.hidden || getComputedStyle(e).display === "none") return null; const b = e.getBoundingClientRect(); return b.width ? { x: b.x, y: b.y, w: b.width, h: b.height, d: b.right, b: b.bottom } : null; };
    const pest = r(q("#ses-aula-b") || q("#ses-al-b")), pisa = (a, b) => a && b && a.x < b.d - 1 && b.x < a.d - 1 && a.y < b.b - 1 && b.y < a.b - 1;
    return { mazo: r(q("#mazo")), lienzo: r(q("#mazo .lienzo")), panel: r(q("#ses-aula") || q("#ses-al")), pest,
      pisa: Array.from(document.querySelectorAll(".ses-ctl>*,.mazo .nav,.barra-pasos .p,.ses-al-fijo>*")).filter(e => pisa(pest, r(e))).map(e => e.id || e.className),
      ctl: Array.from(document.querySelectorAll(".ses-ctl button")).filter(e => r(e)).length,
      ancho: document.documentElement.scrollWidth - innerWidth, abierto: document.body.classList.contains("gplt-abierto") };
  });
  // (con el Chrome sin pantalla los fotogramas van a tirones: se espera a que lo que se desliza esté quieto)
  const quieto = async (p) => { let a = ""; for (let i = 0; i < 25; i++) { await dormir(150); const m = await mide(p), b = JSON.stringify([m.lienzo, m.panel, m.pest]); if (b === a) return; a = b; } };
  const arrastra = async (p, sel, dx) => { await p.evaluate(s => document.querySelector(s).scrollIntoView({ block: "center", behavior: "instant" }), sel); await dormir(200); const b = await p.locator(sel).boundingBox(), x = b.x + b.width / 2, y = b.y + b.height / 2;
    await p.mouse.move(x, y); await p.mouse.down(); for (let i = 1; i <= 6; i++) await p.mouse.move(x + dx * i / 6, y); await p.mouse.up(); await dormir(450); await quieto(p); };
  const TAM = [[320, 640, 1], [390, 844, 1], [844, 390, 1], [768, 1024, 1], [1024, 700], [1280, 800], [1366, 768], [1920, 1080]];

  console.log("▶ La docente");
  for (const [w, h, t] of TAM) for (const embed of [0, 1]) {
    const n = w + "×" + h + (embed ? " (dentro del Genially)" : ""), p = await abrir("docente", "sesion.html?per=g1&sem=2" + (embed ? "&embed=1" : ""), w, h, t);
    const a = await mide(p); await foto(p, "docente-" + w + (embed ? "e" : "") + "-1");
    c(a.pest && !a.panel && !a.pisa.length, n + ": cerrado, con su pestaña y sin pisar nada", a);
    c(a.ctl <= 4, "   " + a.ctl + " botones arriba (eran 9)", a.ctl);
    await p.click("#ses-aula-b"); await dormir(450); await quieto(p);
    const b = await mide(p); await foto(p, "docente-" + w + (embed ? "e" : "") + "-2");
    c(b.abierto && b.panel && Math.abs(b.panel.d - b.mazo.d) < 3 && b.pest && b.pest.x >= 0 && b.pest.d <= b.panel.x + 3, "   se abre a la derecha, con la pestaña pegada a su borde", b);
    if (w >= 900 && h >= 500) c(b.lienzo.d <= b.panel.x + 2 && Math.abs(embed ? b.mazo.h - a.mazo.h : b.lienzo.h - a.lienzo.h) < 3 && !b.pisa.length, "   la diapositiva se aparta, nada tapado y sin salto de alto", { a: a.mazo, b });
    c(b.ancho <= 0, "   nada desborda a lo ancho", b.ancho);
    c(await p.evaluate(() => /aula\.html/.test(document.querySelector("#ses-aula iframe").src)), "   el aula se carga al abrirlo");
    await p.click("#ses-aula-x"); await dormir(450); await quieto(p);
    const d = await mide(p); c(!d.panel && Math.abs(d.lienzo.w - a.lienzo.w) < 2, "   «Cerrar»: vuelve a su tamaño", d);
    await p.click("#ses-mas-b"); await dormir(100); await foto(p, "docente-" + w + (embed ? "e" : "") + "-3");
    const m = await p.evaluate(() => { const b = document.querySelector("#ses-mas-m").getBoundingClientRect(), z = document.querySelector("#mazo").getBoundingClientRect(); return { x: b.x, b: b.bottom, mb: z.bottom, l: Array.from(document.querySelectorAll("#ses-mas-m button span")).map(s => s.textContent) }; });
    c(m.x >= 0 && m.b <= m.mb && m.l.length >= 2 && m.l.every(Boolean), "   «Más»: " + m.l.join(" · "), m);
    if (w === 1280 && !embed) {
      await p.click("#ses-son"); c(await p.evaluate(() => !document.querySelector("#ses-mas-m").hidden && /Poner el sonido/.test(document.querySelector("#ses-son").textContent)), "   el sonido cambia su nombre y el menú se queda");
      await p.keyboard.press("Escape"); c(await p.evaluate(() => document.querySelector("#ses-mas-m").hidden), "   Esc cierra «Más»");
      await arrastra(p, "#ses-aula-b", -200); c((await mide(p)).abierto, "🔴 arrastrar la pestaña a la izquierda: se abre");
      const i0 = await p.evaluate(() => document.querySelector(".cuenta").textContent);
      await p.click(".mazo .nav.sig"); await dormir(300); c((await mide(p)).abierto && i0 !== await p.evaluate(() => document.querySelector(".cuenta").textContent), "   al pasar de diapositiva, sigue abierto");
      await arrastra(p, "#ses-aula-b", 200); c(!(await mide(p)).abierto, "🔴 arrastrarla a la derecha: se cierra");
      await p.click("#ses-aula-b"); await dormir(400); await p.keyboard.press("Escape"); await dormir(450); await quieto(p); c(!(await mide(p)).abierto, "   Esc también lo cierra");
      await p.click("#ses-pantalla"); await dormir(4300);
      const op = () => p.evaluate(() => getComputedStyle(document.querySelector("#ses-pantalla")).opacity);
      for (let i = 0; i < 25 && await op() !== "0"; i++) await dormir(200);
      c(await op() === "0", "🔴 a pantalla completa y quieta, los mandos se van", await op()); await foto(p, "docente-completa");
      await p.mouse.move(300, 300); await p.mouse.move(340, 330); await dormir(400); c(await op() !== "0", "   al mover el ratón, vuelven");
    }
    await p.context().close();
  }

  console.log("▶ La barra de pasos, que se esconde al presentar (GP.barras)");
  const barra = (p) => p.evaluate(() => { const b = document.querySelector(".barra-pasos"), a = document.querySelector(".gpba-asa-abajo"), l = document.querySelector("#mazo .lienzo").getBoundingClientRect(), r = b.getBoundingClientRect();
    return { fija: b.classList.contains("gpba-fija"), ida: b.classList.contains("gpba-ida"), y: r.y, h: r.height, asa: !!a && !a.hidden, letrero: a ? a.textContent : "", lienzo: l.height, abajo: l.bottom, alto: innerHeight, ancho: document.documentElement.scrollWidth - innerWidth, i: document.querySelector(".cuenta").textContent, asas: document.querySelectorAll(".gpba-asa").length }; });
  const seVa = async (p) => { for (let i = 0; i < 30; i++) { const b = await barra(p); if (b.ida) return b; await dormir(200); } return barra(p); };
  for (const [w, h, t] of TAM) {
    const n = w + "×" + h, p = await abrir("docente", "sesion.html?per=g1&sem=2&embed=1", w, h, t), pc = w >= 900 && h >= 500;
    const a = await barra(p); c(!a.fija && !a.asa, n + ": en la primera diapositiva, la barra en su sitio", a);
    await p.evaluate(() => document.querySelector("#sig").click()); await dormir(300);
    if (!pc) { const b = await barra(p); c(!b.fija, "   dentro del Genially y en pequeño, se queda", b); }
    else {
      const b = await seVa(p); await foto(p, "barra-" + w + "-ida");
      c(b.fija && b.ida && b.asa && b.lienzo > a.lienzo + 20 && b.abajo <= b.alto + 1, "🔴 desde la segunda se recoge y la diapositiva gana " + Math.round(b.lienzo - a.lienzo) + " px de alto", { a, b });
      c(b.letrero === b.i && b.asas === 1, "   el asa dice por dónde va: " + b.letrero, b);
      await p.mouse.move(w / 2 - 200, h / 2); await p.mouse.move(w / 2 - 200, h - 2); await dormir(700); const d = await barra(p); await foto(p, "barra-" + w + "-vista");
      c(!d.ida && d.y + d.h <= h + 1 && d.y > h / 2 && Math.abs(d.lienzo - b.lienzo) < 2 && d.ancho <= 0, "🔴 con el ratón en el borde sale encima, sin mover la diapositiva", d);
      await p.locator(".barra-pasos .p").nth(3).click(); await dormir(300); c(/^4 \//.test((await barra(p)).i), "   se pulsa un paso y va", await barra(p));
      await p.mouse.move(w / 2, h / 3); await p.mouse.move(w / 2, h / 3 + 5); c((await seVa(p)).ida, "   al apartarse, se va sola");
      await p.keyboard.press("b"); await dormir(400); c(!(await barra(p)).ida, "   con la B, sale"); await p.keyboard.press("b"); await dormir(400); c((await barra(p)).ida, "   y con la B, se va");
      await p.click("#ses-aula-b"); await dormir(450); await quieto(p); const z = await barra(p); c(z.ida && z.abajo <= h + 1 && z.ancho <= 0, "   con las Herramientas abiertas, sigue recogida y nada desborda", z);
      await p.evaluate(() => document.querySelector("#ant").click()); await p.evaluate(() => document.querySelector("#ant").click()); await p.evaluate(() => document.querySelector("#ant").click()); await dormir(400);
      c(!(await barra(p)).fija, "   de vuelta en la primera, en su sitio", await barra(p));
    }
    await p.context().close();
  }
  for (const [w, h] of [[1366, 768], [1920, 1080]]) {
    const n = w + "×" + h, p = await abrir("docente", "sesion.html?per=g1&sem=2", w, h);
    await p.evaluate(() => document.querySelector("#sig").click()); await dormir(300); c(!(await barra(p)).fija, n + ": en la página normal, la barra se queda", await barra(p));
    await p.click("#ses-pantalla"); await dormir(600); const b = await seVa(p); await foto(p, "barra-" + w + "-completa");
    c(b.ida && b.asa && Math.abs(b.lienzo - b.alto) < 3, "🔴 a pantalla completa, la diapositiva llega de borde a borde", b);
    await p.locator(".gpba-asa-abajo>span").click(); await dormir(400); c(!(await barra(p)).ida, "   el asa la saca");
    await p.mouse.click(w / 2, h / 4); await dormir(400); c((await barra(p)).ida, "   y al pulsar fuera se va", await barra(p));
    await p.evaluate(() => document.exitFullscreen()); await dormir(700); const d = await barra(p); c(!d.fija && !d.asa, "   al salir, vuelve a su sitio", d);
    await p.context().close();
  }

  console.log("▶ El recluta");
  const ses = (x) => ({ sesion: Object.assign({ activa: true, sem: 2, k: "", n: 0, i: 0, t: Date.now() }, x || {}) });
  for (const [w, h, t] of TAM) {
    const n = w + "×" + h, p = await abrir("recluta", "sesion.html?per=g1&embed=1&seguir=1", w, h, t), lado = w >= 900 && h >= 500, abajo = w <= 720;
    await p.pon(ses({ k: await p.evaluate(() => "nada"), rot: "" })); await dormir(300);
    await p.pon({ sesion: null }); await dormir(1200);
    const a = await mide(p); c(!a.panel, n + ": sin nada que contestar, no hay panel", a);
    await p.pon({ pregunta: { id: "q1", abierta: true, texto: "¿Qué te llevas de la clase de hoy?" } }); await dormir(700);
    const b = await mide(p); await foto(p, "recluta-" + w + "-1");
    c(b.panel && (abajo ? b.panel.y >= b.lienzo.b - 2 : b.abierto && !b.pisa.length), "🔴 llega una pregunta: el panel sale solo" + (abajo ? ", debajo de la diapositiva" : ""), b);
    if (lado) c(b.lienzo.d <= b.panel.x + 2, "   la diapositiva se aparta", b);
    c(b.ancho <= 0, "   nada desborda", b.ancho);
    if (!abajo) {
      await p.click("#ses-al-b"); await dormir(450); await quieto(p); const d = await mide(p); await foto(p, "recluta-" + w + "-2");
      c(!d.abierto && d.pest && await p.evaluate(() => /Responde/.test(document.querySelector("#ses-al-b").textContent)), "   lo cierra con la pestaña, que avisa de que falta responder", d);
      await p.pon({ pregunta: { id: "q1", abierta: true, texto: "¿Qué te llevas de la clase de hoy?" } }); await dormir(450); await quieto(p);
      c(!(await mide(p)).abierto, "   y no se le vuelve a abrir solo");
      await p.click("#ses-al-b"); await dormir(450); await quieto(p);
    }
    await p.fill("#ses-al-resp", "Una idea"); await p.click("#ses-al-enviar"); await dormir(450); await quieto(p);
    c(await p.evaluate(() => /Tu respuesta: «Una idea»/.test(document.querySelector("#ses-al").textContent) && window.__enviado === "Una idea"), "   contesta y ve que ha llegado");
    if (!abajo) { await dormir(2300); const e = await mide(p); c(!e.abierto && Math.abs(e.lienzo.w - a.lienzo.w) < 2, "🔴 al contestar se esconde solo y la diapositiva vuelve a crecer", e); }
    await p.pon({ pregunta: { id: "q2", abierta: true, texto: "¿Qué te llevas de la clase de hoy?" } }); await dormir(700);
    c((abajo || (await mide(p)).abierto) && await p.evaluate(() => !!document.querySelector("#ses-al-resp")), "   otra pregunta con el mismo texto: sale otra vez, por contestar");
    await p.pon({ pregunta: { id: "q2", abierta: false, texto: "" } }); await dormir(1200);
    c(abajo ? !(await mide(p)).panel : !(await mide(p)).abierto, "   se cierra sin contestar: se esconde");
    await p.evaluate(() => window.__votos([{ id: "v1", isActive: true, title: "¿A qué planeta vamos?", options: [{ id: "a", title: "Kepler" }, { id: "b", title: "Ashan" }] }])); await dormir(700);
    const v = await mide(p); await foto(p, "recluta-" + w + "-3"); c(v.panel && (abajo || v.abierto), "🔴 una votación: también sale sola", v);
    if (w === 1280) {
      await p.pon({ sesion: { activa: true, sem: 2, k: "no-la-tiene", rot: "Otra", n: 0, i: 0, t: Date.now(), crono: { hasta: Date.now() + 90000 } } }); await dormir(700);
      const z = await mide(p); await foto(p, "recluta-" + w + "-4"); c(!z.pisa.length && await p.evaluate(() => /Siguiendo/.test(document.querySelector(".ses-al-fijo").textContent) && /\d:\d\d/.test(document.querySelector("#ses-al-reloj").textContent)), "   el rótulo y el tiempo, siempre a la vista", z);
    }
    await p.context().close();
  }
  await navegador.close();
  console.log("\n  " + ok + " bien, " + fallos.length + " mal" + (fallos.length ? "\n   ✗ " + fallos.join("\n   ✗ ") : ""));
  process.exit(fallos.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
