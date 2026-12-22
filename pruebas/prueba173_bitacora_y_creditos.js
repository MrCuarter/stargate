'use strict';
/**
 * BATERÍA 173 · LO DE LA PAUSA DE NAVIDAD (22-dic-2026)
 *
 * Tres cambios que salieron del balance de la primera promoción: la Bitácora explicada una vez y bien (bitacora.html, con una terminada),
 * decir que los créditos también valen nota ANTES de gastarlos, y que el enlace del correo abra el reto que propone (#reto-L3).
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const R = path.join(__dirname, ".."), L = f => fs.readFileSync(path.join(R, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };
const B = L("bitacora.html"), N = L("assets/js/recluta.js"), RH = L("recluta.html"), F = L("assets/js/nebula-faq.js"), S = L("assets/js/sesion.js"), G = L("guia-recluta.html");

console.log("\n▶ 173 · La Bitácora, los créditos y el enlace a un reto");
console.log("\n  · La página de la Bitácora");
const hojas = [...B.matchAll(/<section class="bt-hoja" role="tabpanel" id="(\w+)"/g)].map(m => m[1]);
c(JSON.stringify(hojas) === '["quien","a1","a2","video","micro","reto"]', "🔴 una Bitácora terminada, con sus seis páginas", hojas);
c(hojas.every(h => B.includes('aria-controls="' + h + '"') && B.includes('id="t-' + h + '"')), "   cada página, con su pestaña");
const P = JSON.parse(L("actividades.html").match(/"puntos": ?"(\d,\d)"/)?.[1] ? '"' + L("actividades.html").match(/"puntos": ?"(\d,\d)"/)[1] + '"' : '"4,3"');
const bit = (Number(P.replace(",", ".")) * 0.2).toFixed(2).replace(".", ",");
c(B.split(bit + " puntos").length === 3 && F.includes("<b>" + bit + " puntos en cada una</b>"), "🔴 lo que vale, igual aquí que en NEBULA (" + bit + ")");
c(["evidencia", "contexto", "reflexión", "autoevaluación"].every(t => (B.match(new RegExp("<h4>L[ao]s? " + t + "|<h4>El " + t, "g")) || []).length === 3), "   los tres retos, con el mismo orden");
[...B.matchAll(/(?:href|src)="((?!https?:|#)[^"#?]+)/g)].map(m => m[1]).filter((x, i, a) => a.indexOf(x) === i)
  .forEach(x => c(fs.existsSync(path.join(R, x)), "   existe " + x));
c(!/%%/.test(B), "   sin restos de plantilla («%%»)");
c(!/rubrica|rúbrica/i.test(B), "   sin enlazar nada reservado");
c(!/\b(usted|reclutas?)\b/i.test(B.replace(/<[^>]+>/g, " ")) && !/Claude/.test(B), "   de tú, en claro y sin nombrar a Claude");
c(!/data-puerta|puerta\.js/.test(B), "   abierta: no pide cuenta");

console.log("\n  · Se llega desde donde se pregunta");
const D = JSON.parse((RH.match(/window\.SG_BITACORA_DE=(\{.*?\});/) || [])[1] || "{}");
c(D.X1 === "a1" && D.X2 === "a2" && D.B2 === "video" && D.B7 === "micro" && D.S7 === null, "🔴 cada reto lleva a su página del ejemplo", D);
c(Object.values(D).filter(Boolean).every(h => hojas.includes(h)), "   y esas páginas existen");
c(/\+enBitacora\(t\[0\]\)/.test(N) && /class="nb-bit-pl" href="bitacora\.html"/.test(N), "   en cada reto de la Nave y junto a «Añadir mi Bitácora»");
c(/href="bitacora\.html"/.test(G) && /bitacora\.html#ejemplo/.test(S), "   en la guía y en la clase del primer día");
["bitacora_que", "bitacora_ejemplo", "bitacora_o_pdf", "bitacora_retos", "bitacora_plantilla"].forEach(id => {
  const i = F.indexOf('id: "' + id + '"'); c(i > 0 && F.slice(i, F.indexOf("\n  {", i)).includes("bitacora.html"), "   NEBULA · " + id); });

console.log("\n  · Los créditos también valen nota");
const cx = { console }; cx.window = cx; vm.createContext(cx); vm.runInContext(L("assets/js/antesDeGastar.js"), cx);
c(RH.indexOf("assets/js/antesDeGastar.js?v=") > 0 && RH.indexOf("assets/js/antesDeGastar.js") < RH.indexOf("assets/js/recluta.js"), "la pieza del motor, antes que la Nave");
const trozo = (a, b) => N.slice(N.indexOf(a), N.indexOf(b, N.indexOf(a)));
const nave = saldo => { const m = { window: cx, GP: cx.GP, SIMULACRO: false, motorNuevo: () => true, capsTipo: () => [],
  st: { estado: "en", actual: 10, semanas: [], yo: { creditos: saldo, canjeados: {} }, d: { tipo: "REGULAR", recompensas: [
    { nombre: "Sube 0,5", tipo: "nota", coste: 550, desde: 15 }, { nombre: "Sube 1", tipo: "nota", coste: 850, desde: 15 }, { nombre: "Sobre", tipo: "sobre", coste: 20, desde: 1 }] } } };
  vm.createContext(m); vm.runInContext(trozo("  function desdeRecompensa(x){", "\n  function recompensas(){") + "\n;this.aviso=avisoDeNota;this.franja=franjaDeNota;", m); return m; };
let m = nave(560);
c(/semana 15/.test(m.aviso(20, "sobre")) && /550 ◈/.test(m.aviso(20, "sobre")) && /540 ◈/.test(m.aviso(20, "sobre")), "🔴 al comprar: desde cuándo, cuánto cuesta y cuánto te queda", m.aviso(20, "sobre"));
c(/neb-antes fuerte/.test(m.aviso(20, "sobre")), "   más fuerte si deja de llegarte");
c(!/fuerte/.test(nave(900).aviso(20, "sobre")), "   y sin asustar si te sigue llegando");
c((L("assets/css/stargate.css").match(/^\.neb-antes,/gm) || []).length === 1 && !/<p class="neb-aviso/.test(N), "🔴 con su propia clase («neb-aviso» es la burbuja de respuestas: salía una barra sin texto)");
c(m.aviso(550, "nota") === "", "   al pedir nota, no");
c(/semana 15/.test(m.franja()) && /550 ◈/.test(m.franja()), "   arriba del Bazar, antes de elegir");
c(/precio \+ avisoDeNota\(coste, tipo\)/.test(N) && /\+franjaDeNota\(\)/.test(N), "   puestos los dos");
c(/id: "gastar_o_guardar"/.test(F) && /id: "canje_deshacer"/.test(F), "   y NEBULA lo contesta");

console.log("\n  · El correo abre su reto");
const h = { st: {} }; vm.createContext(h); vm.runInContext(trozo("  function deHash(h){", "  function abrirRetoPendiente(){") + ";this.d=deHash;", h);
c(h.d("#reto-L3") === "retos" && h.st.retoPend === "L3", "🔴 #reto-L3 va a «Mis retos» y guarda cuál abrir");
c(h.d("#mercado") === "mercado", "   lo demás, como siempre");

c(/data-rid'\); if\(rid\) return 'reto::'\+rid/.test(N), "🔴 y no se cierra solo al llegar los datos");

console.log("\n  Batería 173 · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
process.exit(fallos.length ? 1 : 0);
