'use strict';
/**
 * BATERÍA 164 · LA CÁPSULA DE LA LLAMADA Y LAS REPETIDAS CON SALIDA (2-dic-2026)
 * ------------------------------------------------------------------------------------------------
 * Plan: stargate/ECONOMIA_CROMOS_2026-12.md. GamificaPro hace el trabajo (functions/modCapsula.js, functions/modRepes.js); aquí se
 * comprueba que la web lo enciende bien:
 *  · el selector del regalo de la llamada (SG.regaloLlamada, stargate.js): la cápsula viene marcada, y la llamada suelta y la de la
 *    sesión lo usan (las dos mandan `regalo` al motor, que lo guarda como `stargateRegalo`);
 *  · el motor de la web llama a `modRepes` con su marca `op` (vender y fundir) y devuelve la cápsula de la llamada;
 *  · los precios de venta y cuántas se funden llegan del motor por el build (window.SG_REPES), sin números a mano en la Nave;
 *  · la Nave nunca ofrece vender la última copia (repesPorRareza cuenta n − 1);
 *  · el sobre cuesta lo que dice el catálogo (25 ◈) y ningún texto lo contradice.
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const raiz = path.join(__dirname, "..");
const leer = (f) => fs.readFileSync(path.join(raiz, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };

console.log("▶ 164 · La cápsula de la llamada y las repetidas con salida");
const SGJS = leer("assets/js/stargate.js"), LL = leer("assets/js/llamada.js"), SES = leer("assets/js/sesion.js");
const MOTOR = leer("assets/js/motor.js"), REC = leer("assets/js/recluta.js"), FU = leer("assets/js/fuente.js");
const SOBRE = leer("assets/js/sobre.js"), RH = leer("recluta.html"), FAQ = leer("assets/js/nebula-faq.js");

// ── 1 · el selector del regalo
console.log("\n  · 1 · el selector del regalo de la llamada");
const ctx = { window: {}, console };
vm.createContext(ctx);
const ini = SGJS.indexOf("2-dic · EL REGALO DE LA LLAMADA");
vm.runInContext("/*" + SGJS.slice(ini), ctx);
const R = ctx.window.SG && ctx.window.SG.regaloLlamada;
c(ini > 0 && !!R && typeof R.html === "function" && typeof R.leer === "function", "SG.regaloLlamada existe (html y leer)");
const h = R ? R.html("ll") : "";
c(/value="capsula" checked/.test(h), "la cápsula viene marcada", h.slice(0, 200));
c((h.match(/type="radio"/g) || []).length === 3 && /value="sobre"/.test(h) && /value=""/.test(h), "tres opciones: cápsula, sobre y sin regalo");
c(/class="ll-reg on"/.test(h) && /<legend>/.test(h), "con su leyenda y la marcada resaltada");
c(R && R.leer(null) === "capsula", "si no encuentra el selector, manda la cápsula");
c(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(h), "sin emojis");
c(/SG\.regaloLlamada\.html\("ll"\)/.test(LL) && /SG\.regaloLlamada\.leer\(app\)/.test(LL), "la llamada suelta (llamada.js) lo pinta y lo lee");
c(/SG\.regaloLlamada\.html\('ses-ll'\)/.test(SES) && /SG\.regaloLlamada\.leer\(mando\)/.test(SES), "la llamada de la sesión (sesion.js) también");
c(!/id="ll-sobre"/.test(LL), "fuera la casilla vieja del sobre");
c(/stargateRegalo: String\(o\.regalo \|\| ""\)/.test(MOTOR), "el motor de la web lo guarda en la sesión como stargateRegalo");

// ── 2 · el motor de la web
console.log("\n  · 2 · el motor de la web: cápsula al fichar, vender y fundir");
c(/r\.regalo\.capsula/.test(MOTOR), "ficharLlamada lee la cápsula que devuelve el servidor");
c(/"modRepes",\s*\{[^}]*accion:\s*"vender"/.test(MOTOR), "venderRepes llama a modRepes con accion «vender»");
c(/"modRepes",\s*\{[^}]*accion:\s*"fundir"/.test(MOTOR), "fundirRepes llama a modRepes con accion «fundir»");
c((MOTOR.match(/"modRepes",\s*\{[^}]*\bop\b/g) || []).length === 2, "las dos con su marca op (un doble clic cobra una vez)");
c(/ficharLlamada, venderRepes, fundirRepes,/.test(MOTOR), "las dos, en SG.MOTOR");
c(/venderRepes/.test(FU) && /fundirRepes/.test(FU), "y en el simulacro (fuente.js)");
c(/capsula/.test(SOBRE) && /sb-capsula/.test(SOBRE), "sobre.js sabe abrir la cápsula");
c(/SG\.SOBRE\.capsula\(r\.capsula/.test(REC), "la Nave abre la cápsula al fichar");

// ── 3 · los precios, del motor
console.log("\n  · 3 · los precios de venta, del motor por el build");
const m = RH.match(/window\.SG_REPES=(\{[^;<]*\});/);
let REPES = null; try { REPES = m ? JSON.parse(m[1]) : null; } catch (e) {}
c(!!REPES, "recluta.html trae window.SG_REPES", m && m[1]);
c(REPES && JSON.stringify(REPES.venta) === JSON.stringify({ "común": 2, "rara": 4, "épica": 8, "legendaria": 20 }), "común 2, rara 4, épica 8, legendaria 20", REPES && REPES.venta);
c(REPES && REPES.fundir === 5, "5 repetidas por cápsula", REPES && REPES.fundir);
c(/window\.SG_REPES/.test(REC), "la Nave usa SG_REPES (ningún precio de venta escrito a mano)");

// ── 4 · nunca la última copia
console.log("\n  · 4 · nunca la última copia");
const i = REC.indexOf("function repesPorRareza"), j = REC.indexOf("function precioRepe");
c(i > 0 && j > i, "repesPorRareza está");
const ctx2 = { st: { yo: { cromos: { a: 1, b: 3, c: 2, d: 0 } } }, per: "g", RAR_REPES: [["común"], ["rara"], ["épica"], ["legendaria"]],
  CROMOS: [["a", 0, 0, "común"], ["b", 0, 0, "común"], ["c", 0, 0, "rara"], ["d", 0, 0, "legendaria"]] };
vm.createContext(ctx2);
vm.runInContext(REC.slice(i, j) + "; this.out = repesPorRareza();", ctx2);
const o = ctx2.out || {};
c(o["común"] && o["común"].n === 2 && o["común"].cartas["g__cromo_b"] === 2 && !("g__cromo_a" in o["común"].cartas), "3 copias → 2 a la venta; 1 copia → ninguna", o["común"]);
c(o["rara"] && o["rara"].n === 1 && o["legendaria"].n === 0, "2 copias → 1; 0 copias → nada");

// ── 5 · el precio del sobre
console.log("\n  · 5 · el sobre a 25 ◈ y ningún texto con el precio viejo");
c(/Sobre de cromos 25 ◈/.test(FAQ) && !/Sobre de cromos 15 ◈/.test(FAQ), "NEBULA dice 25 ◈");
c(/<b>venderlas<\/b>/.test(FAQ) && /<b>fundirlas<\/b>/.test(FAQ) && /id: "capsula_azar"/.test(FAQ), "NEBULA sabe vender, fundir y qué trae la cápsula");
c(!/tres cartas al azar por 15 ◈/.test(REC) && /por '\+precioSobre\(\)\+' ◈/.test(REC), "la Nave lo saca del catálogo del grupo (precioSobre)");
c(/únicamente de los sobres<\/b> \(25 ◈/.test(leer("guia.html")), "la guía, 25 ◈");

// ── 6 · las novedades de la sesión (NOVEDADES_SESION, con fecha de caducidad)
console.log("\n  · 6 · las novedades de la sesión y la biblia");
const SH = leer("sesion.html"), mN = SH.match(/window\.SG_NOVEDADES_SESION=(\[.*?\]);window/);
let NOV = null; try { NOV = mN ? JSON.parse(mN[1]) : null; } catch (e) {}
const eco = NOV && NOV.find(n => n.clave === "economia-cromos");
c(!!eco && eco.desde <= eco.hasta, "sesion.html trae la novedad de la economía de cromos, con su fecha", NOV);
c(eco && eco.puedes.some(x => /Vender/.test(x)) && eco.puedes.some(x => /fundir 5/.test(x)) && eco.puedes.some(x => /25 ◈/.test(x)), "dice vender, fundir y el precio nuevo");
c(eco && !/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(JSON.stringify(eco)), "sin emojis");
const a = SES.indexOf("function diapositivasNuevas"), b = SES.indexOf("/**", a);
const pinta = (hoy) => { const cx = { window: { SG_NOVEDADES_SESION: NOV }, esc: (x) => String(x), capitulosDe: () => [], diaSimulacro: () => ({ k: "simulacro" }), Date: function () { return new Date(hoy + "T12:00:00"); } };
  vm.createContext(cx); vm.runInContext(SES.slice(a, b) + "; this.out = diapositivasNuevas({ sem: 8 });", cx); return cx.out || []; };
const dentro = pinta(eco ? eco.desde : "2026-12-02"), fuera = pinta("2027-01-15");
c(dentro.some(d => d.k === "nuevo" && /Novedad en el Bazar/.test(d.html)), "dentro de sus fechas, la sesión la enseña en «Novedades»", dentro.map(d => d.k));
c(!fuera.some(d => d.k === "nuevo"), "pasada la fecha, ya no sale");
// 9-dic · la Encuesta Bitácora, misión con recompensa (cápsula legendaria por enlace, palabra de honor, hasta el 14-dic)
const enc = NOV && NOV.find(n => n.clave === "encuesta-bitacora");
c(!!enc && enc.hasta === "2026-12-14" && enc.mision && /huevo\.html\?h=9tn4da9pe5&c=\w+&t=r$/.test(enc.mision.url), "la Encuesta Bitácora: misión hasta el 14-dic con su premio por enlace", enc);
{ const d = pinta("2026-12-10").find(x => /La Encuesta Bitácora/.test(x.html || ""));
  c(!!d && /class="nn-mision"/.test(d.html) && /Una cápsula legendaria/.test(d.html) && /Ya la he respondido/.test(d.html) && /encuesta-bitacora-qr\.png/.test(d.html), "la diapositiva lleva la misión: recompensa, botón y QR");
  c(!pinta("2026-12-15").some(x => /La Encuesta Bitácora/.test(x.html || "")), "el 15-dic ya no sale (la encuesta cerró)");
  c(d && d.k === "misionespecial", "🔴 11-dic · va en su sección propia («Misión especial»), no en «Novedades»", d && d.k);
  c(pinta(eco ? eco.desde : "2026-12-02").filter(x => /Novedad en el Bazar/.test(x.html || "")).every(x => x.k === "nuevo"), "   la del Bazar (sin misión) sigue en «Novedades»");
  // 11-dic · y en la Nave: ventana ×3 y tarjeta en Mi nave, con el mismo dato
  const RH = leer("recluta.html"), mM = RH.match(/window\.SG_MISIONES=(\[.*?\]);<\/script>/); let MIS = null; try { MIS = mM ? JSON.parse(mM[1]) : null; } catch (e) {}
  c(MIS && MIS.length === 1 && MIS[0].clave === "encuesta-bitacora" && MIS[0].mision.url === enc.mision.url && MIS[0].mision.grupos.includes("per-16450") && /Solo hasta el 14/.test(MIS[0].mision.aviso), "la Nave recibe la misión (SG_MISIONES), con sus grupos y su aviso", MIS);
  const RJ = leer("assets/js/recluta.js");
  c(/veces:3, cada:12/.test(RJ) && /misionAlEntrar\(st\.yo&&st\.yo\.ficha, 0\)/.test(RJ) && /\+tarjetaMision\(\)/.test(RJ), "la Nave la avisa al entrar (GP.anuncio, 3 veces, cada 12 h) y deja la tarjeta en Mi nave");
  c(/m\.grupos\.indexOf\(per\)>=0/.test(RJ) && /n\.desde<=hoy && hoy<=n\.hasta/.test(RJ) && /!DEMO && !SIMULACRO/.test(RJ), "solo en sus fechas, en los grupos con premio, y ni en la demo ni en el simulacro");
  // y se EJECUTA: un recluta de per-16450 el 12-dic ve la ventana y la tarjeta; en otro grupo, el 15-dic o tras reclamarla, nada
  { const ini = RJ.indexOf("  function hoyISO(){"), fin = RJ.indexOf("  document.addEventListener('click', function(ev){\n    var b=ev.target&&ev.target.closest&&ev.target.closest('[data-mision]')");
    const corre = (o) => { const vistos = [], abiertos = [], LS = {};
      const cx = { DEMO: false, SIMULACRO: false, q: { get: () => null }, per: o.per, st: { yo: { ficha: "f1" }, estado: "curso" }, render: () => {},
        esc: (x) => String(x), localStorage: { getItem: (k) => LS[k] || null, setItem: (k, v) => { LS[k] = String(v); } },
        document: { querySelector: () => null }, setTimeout: () => {}, Date: function () { return new Date(o.hoy + "T12:00:00"); },
        window: { SG_MISIONES: MIS, GP: { anuncio: { mostrar: (x) => { vistos.push(x); return true; }, hecho: () => {} } }, open: (u) => abiertos.push(u) } };
      cx.window.top = cx.window; cx.window.self = cx.window;
      vm.createContext(cx); vm.runInContext(RJ.slice(ini, fin) + "; this.tarjeta = tarjetaMision(); misionAlEntrar('f1', 0);" + (o.reclamar ? " reclamarMision(window.SG_MISIONES[0]); this.despues = tarjetaMision();" : ""), cx);
      return { vistos, abiertos, tarjeta: cx.tarjeta, despues: cx.despues }; };
    const r = corre({ per: "per-16450", hoy: "2026-12-12", reclamar: true });
    c(r.vistos.length === 1 && /Misión especial: La Encuesta Bitácora/.test(r.vistos[0].titulo[0]) && r.vistos[0].veces === 3 && /Solo hasta el 14/.test(r.vistos[0].html) && /cápsula legendaria/.test(r.vistos[0].html), "🔴 al entrar en la Nave (per-16450, 12-dic): la ventana de la misión, con el aviso y el premio", r.vistos.map((x) => x.titulo));
    c(/Misión especial · La Encuesta Bitácora/.test(r.tarjeta) && /data-mision="encuesta-bitacora"/.test(r.tarjeta), "   y la tarjeta en Mi nave, con su botón");
    c(r.abiertos[0] === enc.mision.url && r.despues === "", "   al pulsar «Ya la he respondido» abre el premio y la tarjeta se va", r);
    c(corre({ per: "per-99999", hoy: "2026-12-12" }).vistos.length === 0, "   en un grupo sin el premio, nada");
    c(corre({ per: "per-16457", hoy: "2026-12-15" }).tarjeta === "", "   y el 15-dic, nada (la encuesta cerró)"); }
  c(!pinta(eco ? eco.desde : "2026-12-02").filter(x => /Novedad en el Bazar/.test(x.html || "")).some(x => /nn-mision/.test(x.html)), "una novedad sin misión no pinta recuadro"); }
c(fs.existsSync(path.join(__dirname, "..", "assets/img/novedades/encuesta-bitacora-qr.png")) && /9tn4da9pe5/.test(leer("motor/premio_encuesta_bitacora.js")), "el QR y el script del premio existen, con el mismo id");
c(/Vender las cartas repetidas al Bazar/.test(leer("_site_data.py")), "y el capítulo del Mercado lo dice para los grupos que lleguen después");

// ── 7 · «Cambiar 3 repetidos por un sobre», retirado (2-dic, Norberto: «Retirarlo»)
console.log("\n  · 7 · el cambio de 3 repetidos, retirado");
const CATJ = JSON.parse(leer("motor/catalogo.json"));
const iRepes = CATJ.recompensas.findIndex((x) => x.tipo === "cromo_repes");
c((CATJ.retiradas || []).indexOf("cromo_repes") >= 0, "el catálogo lo da por retirado (TIENDA_RETIRADA → motor/catalogo.json)", CATJ.retiradas);
c(iRepes === 1 && CATJ.recompensas[0].tipo === "cromo", "🔴 pero la fila sigue en su sitio (rec2): el id de cada recompensa es su posición", iRepes);
{ const PQ = leer("motor/paquete.js"); c(/\.concat\(cat\.retiradas \|\| \[\]\)/.test(PQ) && /if \(fuera\.indexOf\(r\.tipo\) >= 0\) return null;/.test(PQ), "los grupos nuevos no lo tienen, sin renumerar (paquete.js, como lo que un PUA no tiene)"); }
c(/r\.inStore !== false && !r\.stargateRetirado/.test(leer("motor/tablero.js")), "y en los grupos en marcha, `stargateRetirado` lo saca del Mercado (motor/tablero.js)");
c(!/Tres repetidos se cambian/.test(FAQ) && !/se cambian gratis por sobres/.test(FAQ), "NEBULA ya no lo ofrece");

console.log("\n  " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
if (fallos.length) process.exit(1);
