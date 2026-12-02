/**
 * BATERÍA 168 · EL ZOCO, ORDENADO (2-dic)
 * ------------------------------------------------------------------------------------------------
 * Norberto (30-nov): «Zoco. Hay mucho desorden! Es una locura. Debemos clasificar por tipo de lo que se vende, precio, etc… Ahora
 * mismo creo que está todo puesto por orden cronológico. Permite filtrar o buscar de forma rápida. Filtrar por usuario, tipo, etc…»
 *
 *  · La pieza es del motor: GamificaPro sdk/escaparate.js (`GP.escaparate`: buscar, filtrar, ordenar y agrupar; su prueba con el
 *    documento de mentira, tests/sdk/escaparate.test.ts). Aquí: que la copia es exacta, que la cargan la Nave y la consola antes de
 *    su JS, y la configuración de STARGATE ejecutada con la pieza de verdad: la Nave (recluta.js → confZoco: qué, rareza, quién lo
 *    pone, «Solo lo que me falta», cuatro órdenes y agrupado por tipo) y el docente (consola.js → confZocoDocente: estado, qué,
 *    recluta que vende o compra, y por créditos).
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const raiz = path.join(__dirname, "..");
const leer = f => fs.readFileSync(path.join(raiz, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato))); };

console.log("▶ 168 · El Zoco, ordenado: buscar, filtrar, ordenar y agrupar (GP.escaparate)");
const PIEZA = leer("assets/js/escaparate.js"), REC = leer("assets/js/recluta.js"), CON = leer("assets/js/consola.js");

// ── 1 · la pieza del motor, copiada tal cual y cargada
console.log("\n  · 1 · la pieza del motor (GP.escaparate), copiada tal cual y cargada en la Nave, la consola y la de ensayo");
const GPDIR = process.env.GAMIFICAPRO_DIR || path.join(raiz, "..", "..", "gamificapro");
const sdk = path.join(GPDIR, "sdk", "escaparate.js");
if (fs.existsSync(sdk)) c(fs.readFileSync(sdk, "utf8") === PIEZA, "🔴 la copia es exacta (GamificaPro sdk/escaparate.js): no se edita aquí");
c(/GB\.copiar_pieza\(HERE, "escaparate\.js"/.test(leer("_build_site.py")), "   el build la copia en cada pasada");
for (const [pag, js] of Object.entries({ "recluta.html": "recluta.js", "consola.html": "consola.js", "ensayo.html": "consola.js" })) {
  const H = leer(pag);
  const a = H.search(/<script src="assets\/js\/escaparate\.js\?v=[0-9a-f]{10}" defer><\/script>/);
  const b = H.search(new RegExp('<script src="assets/js/' + js.replace(".", "\\.") + '\\?v=[0-9a-f]{10}" defer></script>'));
  c(a > 0 && b > a && (H.match(/assets\/js\/escaparate\.js/g) || []).length === 1, "🔴 " + pag + ": escaparate.js (con huella, una vez) antes de " + js, { a, b });
}

/** Una función de un fichero, entera (de «  function nombre(» a su llave de cierre). */
function sacar(SRC, nombre) {
  const i = SRC.indexOf("\n  function " + nombre + "(");
  if (i < 0) throw new Error("no está " + nombre);
  let j = SRC.indexOf("{", i), n = 0;
  for (; j < SRC.length; j++) { if (SRC[j] === "{") n++; else if (SRC[j] === "}" && --n === 0) break; }
  return SRC.slice(i, j + 1);
}
/** Una declaración «  var X = …;» entera (puede ocupar varias líneas). */
function sacarVar(SRC, nombre) {
  const m = SRC.match(new RegExp("\\n  var " + nombre + "\\s*=[\\s\\S]*?;\\n"));
  if (!m) throw new Error("no está var " + nombre);
  return m[0];
}
function conPieza(extra) {
  const W = {};
  const ctx = vm.createContext(Object.assign({ window: W, console, String, Number, Math, Array, Object, JSON }, extra || {}));
  vm.runInContext(PIEZA, ctx);
  return { ctx, E: W.GP.escaparate, W };
}
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));

// ── 2 · la Nave del recluta
console.log("\n  · 2 · la Nave: qué, rareza, quién lo pone, «Solo lo que me falta», cuatro órdenes y agrupado por tipo");
const HEROES = [["H01_custodio", "Custodio de Fôrge", 3, "épica"], ["H02_ashan", "Ashan", 4, "LEGENDARIA"], ["H03_xeno", "Xeno", 2, "rara"]];
const CROMOS = [["P1_bran", "Bran Okafor", "I", "común", 5], ["P2_tomas", "Tomás Reyer", "I", "común", 5], ["P9_nebula", "Nébula", "II", "épica", 2], ["P8_vaeon", "Vaeon", "III", "LEGENDARIA", 1]];
const P = "per-1";
const A = (id, tipo, clave, alias, creado) => ({ id, pieza: { id: tipo === "participacion" ? P + "__sorteo1" : P + "__" + tipo + "_" + clave, tipo, clave }, vende: { uid: "u-" + alias, alias }, creado });
const ANUNCIOS = [
  A("a1", "cromo", "P1_bran", "Ana López", 10), A("a2", "heroe", "H02_ashan", "Bruno", 20), A("a3", "cromo", "P9_nebula", "Ana López", 30),
  A("a4", "participacion", "sorteo1", "Carla", 40), A("a5", "heroe", "H03_xeno", "Carla", 50), A("a6", "cromo", "P8_vaeon", "Bruno", 60),
  A("a7", "cromo", "P2_tomas", "Dani", 70),
];
const R = { heroes_n: { H03_xeno: 1 }, cromos: { P1_bran: 2, P2_tomas: 0 }, participaciones: {} };
const N = conPieza({ esc });
N.W.SG_HEROES = HEROES; N.W.SG_CROMOS = CROMOS;
N.ctx.datosPieza = (p) => {
  if (p.tipo === "participacion") return { nombre: "Participación · Taza de la nave", rareza: "", img: "x.jpg" };
  const x = (p.tipo === "heroe" ? HEROES : CROMOS).filter(h => h[0] === p.clave)[0];
  return { nombre: x[1], rareza: String(x[3]), img: "y.jpg" };
};
vm.runInContext(sacarVar(REC, "ZOCO_ORDENAR_DESDE") + ["claveRareza", "itemsZoco", "meFaltaZoco", "rangoZoco", "porNombreZoco", "confZoco", "pintarZoco"]
  .map(n => sacar(REC, n)).join("\n") + "\n;this.ZOCO_ORDENAR_DESDE=ZOCO_ORDENAR_DESDE;", N.ctx);
const items = N.ctx.itemsZoco(ANUNCIOS), conf = N.ctx.confZoco(R), E = N.E;
const ids = L => L.map(x => x.a.id).join(",");
let e = E.estadoInicial(conf);
c(N.ctx.ZOCO_ORDENAR_DESDE === 5 && /otros\.length>=ZOCO_ORDENAR_DESDE&&window\.GP&&window\.GP\.escaparate/.test(REC),
  "   la barra sale desde 5 anuncios y solo si la pieza está (si no, la rejilla de siempre)");
c(items.map(x => x.rareza).join(",") === "comun,legendaria,epica,,rara,legendaria,comun", "🔴 rarezas sin tildes ni mayúsculas (LEGENDARIA, épica, común → una sola clave)", items.map(x => x.rareza));
c(items[2].serie === "II" && items[1].serie === "" && items[0].alias === "Ana López", "   la serie de los cromos y quién lo pone");
c(e.orden === "nuevo" && ids(E.aplicar(items, conf, e)) === "a7,a6,a5,a4,a3,a2,a1", "   por defecto, lo último primero (como antes)");
c(JSON.stringify(E.cuentas(items, conf, e, "tipo").map(x => x.nombre + x.n)) === JSON.stringify(["Héroes2", "Cromos4", "Participaciones1"]),
  "🔴 Qué: Héroes, Cromos y Participaciones, cada uno con cuántos", E.cuentas(items, conf, e, "tipo"));
c(JSON.stringify(E.cuentas(items, conf, e, "rareza").map(x => x.nombre + x.n)) === JSON.stringify(["Legendaria2", "Épica1", "Rara1", "Común2"]),
  "   Rareza, de la más rara a la más común (la participación no tiene)", E.cuentas(items, conf, e, "rareza"));
c(conf.filtros[2].como === "lista" && JSON.stringify(E.cuentas(items, conf, e, "quien").map(x => x.valor + x.n)) === JSON.stringify(["Ana López2", "Bruno2", "Carla2", "Dani1"]),
  "   Quién lo pone, en un desplegable (puede haber treinta reclutas), por nombre y con cuántos");
c(ids(E.aplicar(items, conf, Object.assign({}, e, { q: "nebula" }))) === "a3" && ids(E.aplicar(items, conf, Object.assign({}, e, { q: "ANA" }))) === "a3,a1"
  && ids(E.aplicar(items, conf, Object.assign({}, e, { q: "serie i" }))) === "a7,a6,a3,a1" && ids(E.aplicar(items, conf, Object.assign({}, e, { q: "legendaria bruno" }))) === "a6,a2",
  "🔴 el buscador: nombre sin tildes, recluta, serie y rareza, todas las palabras");
c(ids(E.aplicar(items, conf, Object.assign({}, e, { c: { falta: true } }))) === "a7,a6,a4,a3,a2",
  "🔴 «Solo lo que me falta»: fuera el héroe y el cromo que ya tengo (con 0 copias sí me falta)");
c(ids(E.aplicar(items, conf, Object.assign({}, e, { orden: "raro" }))) === "a2,a6,a3,a5,a1,a7,a4", "   más raro primero (a igualdad, por nombre; la participación al final)");
c(E.aplicar(items, conf, Object.assign({}, e, { orden: "az" })).map(x => x.nombre)[0] === "Ashan", "   A–Z");
c(ids(E.aplicar(items, conf, Object.assign({}, e, { orden: "recluta" }))) === "a1,a3,a2,a6,a4,a5,a7", "   por recluta (y dentro, por nombre)");
const G = E.grupos(E.aplicar(items, conf, e), conf, e);
c(G.map(g => g.nombre + ":" + ids(g.items)).join(" | ") === "Héroes:a5,a2 | Cromos:a7,a6,a3,a1 | Participaciones:a4", "🔴 con «Qué» en Todo, agrupado por tipo", G.map(g => g.nombre));
c(E.grupos(items, conf, Object.assign({}, e, { f: Object.assign({}, e.f, { tipo: "cromo" }) })) === null, "   con un tipo elegido, la lista seguida");
const pintadas = [];
const pintar = N.ctx.pintarZoco((a, mio) => { pintadas.push(a.id + (mio ? "*" : "")); return '<div class="card zc">' + a.id + "</div>"; });
const htmlG = pintar([], G);
c(/<h4 class="z-grupo gpe-grupo-t"><img class=ico src=assets\/img\/iconos\/p\/escudo\.png alt> Héroes <span class="small muted">2<\/span><\/h4><div class="zc-grid">/.test(htmlG)
  && /iconos\/p\/estrella\.png alt> Cromos/.test(htmlG) && /iconos\/p\/ticket\.png alt> Participaciones/.test(htmlG) && pintadas.join(",") === "a5,a2,a7,a6,a3,a1,a4",
  "   cada grupo, su título con icono propio y cuántos, y su rejilla de tarjetas (las de siempre)");
c(pintar(items.slice(0, 2), null) === '<div class="zc-grid"><div class="card zc">a1</div><div class="card zc">a2</div></div>', "   sin grupos, una sola rejilla");
const H = E.html({ items, conf, estado: e, pintar });
c(/data-gpe-q placeholder="Nombre, recluta o serie"/.test(H) && /Solo lo que me falta <span class="gpe-n">5<\/span>/.test(H) && /7 de 7 en el Zoco/.test(H)
  && /<option value="raro">Más raro primero<\/option>/.test(H) && /<option value="recluta">Por recluta<\/option>/.test(H),
  "   la barra entera: buscador, casilla con cuántas quedarían, «N de M en el Zoco» y los cuatro órdenes");

// ── 3 · dónde se engancha en la Nave
console.log("\n  · 3 · en la Nave: el estado en st (sobrevive a render) y los botones, cableados otra vez al filtrar");
const VISTA = sacar(REC, "zocoVista"), CAB = sacar(REC, "cablearZoco");
c(/st\.zocoFiltro=esc_\.estadoInicial\(zocoEsc\.conf, st\.zocoFiltro\)/.test(VISTA), "🔴 el filtro se guarda en st.zocoFiltro (lo puesto sigue al repintar la Nave)");
c(/<div id="z-escaparate" class="z-esc">'\+esc_\.html\(\{ items:zocoEsc\.items, conf:zocoEsc\.conf, estado:st\.zocoFiltro, pintar:zocoEsc\.pintar \}\)/.test(VISTA),
  "   «En el Zoco ahora» lo pinta la pieza, con las tarjetas de siempre");
c(/Todavía nadie ha puesto nada/.test(VISTA) && /'<div class="zc-grid">'\+otros\.map\(function\(a\)\{ return tarjeta\(a,false\); \}\)/.test(VISTA), "   con pocos anuncios (o sin pieza), como antes");
c(/window\.GP\.escaparate\.enganchar\(caja, \{ items:zocoEsc\.items, conf:zocoEsc\.conf, estado:st\.zocoFiltro, pintar:zocoEsc\.pintar,\s*alPintar:function\(\)\{ cablearZocoBotones\(z\); \} \}\)/.test(CAB),
  "🔴 enganchar con alPintar: tras filtrar, «Hacer una oferta» vuelve a funcionar");
c(/cablearZocoBotones\(z\);/.test(CAB) && /function cablearZocoBotones\(z\)\{\n\s*Array\.prototype\.forEach\.call\(root\.querySelectorAll\('\[data-zofertar\]'\)/.test(REC),
  "   los botones (ofertar, retirar, los tratos) en su propia función");
c(/st\.zocoFocoQ/.test(CAB) && /q\.focus\(\{preventScroll:true\}\)/.test(CAB), "   si llegan datos y la Nave se repinta mientras escribe, el foco vuelve al buscador");

// ── 4 · la consola del docente
console.log("\n  · 4 · el docente: estado, qué, recluta (vende o compra) y por créditos");
const D = conPieza({ esc });
D.W.SG_CATALOGO = { heroes: [{ clave: "H02_ashan", nombre: "Ashan" }], cromos: [{ clave: "P1_bran", nombre: "Bran Okafor" }, { clave: "P9_nebula", nombre: "Nébula" }] };
D.ctx.SG_CATALOGO = D.W.SG_CATALOGO;
D.ctx.DATOS = { recompensas: [{ docId: P + "__sorteo1", stargateSorteo: { premio: "Taza de la nave" } }] };
vm.runInContext([sacarVar(CON, "ZOCO_FILTRO"), sacarVar(CON, "TXT_ESTADO_ZOCO"), sacarVar(CON, "TIPO_ZOCO")].join("\n")
  + ["tipoPiezaZoco", "nombrePiezaZoco", "pagoZoco", "itemsZocoDocente", "confZocoDocente"].map(n => sacar(CON, n)).join("\n"), D.ctx);
const T = (id, estado, piezaId, vende, compra, ofrece, extra) => Object.assign({ id, estado, pieza: { id: piezaId }, vende: { alias: vende }, compra: { alias: compra }, ofrece, actualizado: Number(id.slice(1)) }, extra || {});
const TRATOS = [
  T("t1", "aceptado", P + "__cromo_P1_bran", "Ana López", "Bruno", { creditos: 5 }, { pagado: { creditos: 12 } }),
  T("t2", "abierto", P + "__heroe_H02_ashan", "Bruno", "Carla", { creditos: 30 }, { mensajes: [{ de: "comprador", texto: "¿Te vale una MITO?" }] }),
  T("t3", "rechazado", P + "__sorteo1", "Carla", "Dani", { creditos: 8 }),
  T("t4", "abierto", P + "__cromo_P9_nebula", "Dani", "Ana López", { creditos: 2 }, { pide: { creditos: 20 } }),
  T("t5", "deshecho", P + "__cromo_P9_nebula", "Ana López", "Carla", { piezas: [P + "__cromo_P1_bran"] }),
];
const di = D.ctx.itemsZocoDocente(TRATOS), dc = D.ctx.confZocoDocente(), DE = D.E;
const de = DE.estadoInicial(dc), tid = L => L.map(i => i.x.id).join(",");
c(di.map(i => i.tipo + ":" + i.nombre).join(" | ") === "cromo:Bran Okafor | heroe:Ashan | participacion:Participación · Taza de la nave | cromo:Nébula | cromo:Nébula",
  "   cada trato, su tipo y el nombre de la pieza en texto (del catálogo, o el premio del sorteo)", di.map(i => i.tipo + ":" + i.nombre));
c(di.map(i => i.creditos).join(",") === "12,30,8,20,0", "🔴 el «precio»: lo pagado si se cerró, lo pedido u ofrecido si sigue en marcha", di.map(i => i.creditos));
c(tid(DE.aplicar(di, dc, de)) === "t5,t4,t3,t2,t1", "   por defecto, lo más reciente primero (como antes)");
c(tid(DE.aplicar(di, dc, Object.assign({}, de, { orden: "creditos" }))) === "t2,t4,t1,t3,t5", "🔴 por créditos pagados u ofrecidos, de más a menos");
c(tid(DE.aplicar(di, dc, Object.assign({}, de, { orden: "recluta" }))) === "t1,t5,t2,t3,t4", "   por recluta (quien vende, y después quien compra)");
c(tid(DE.aplicar(di, dc, Object.assign({}, de, { f: Object.assign({}, de.f, { recluta: "Ana López" }) }))) === "t5,t4,t1",
  "🔴 Recluta: los tratos donde vende O compra");
c(tid(DE.aplicar(di, dc, Object.assign({}, de, { f: Object.assign({}, de.f, { estado: "abierto", tipo: "cromo" }) }))) === "t4", "   Estado y Qué a la vez");
c(tid(DE.aplicar(di, dc, Object.assign({}, de, { q: "mito" }))) === "t2" && tid(DE.aplicar(di, dc, Object.assign({}, de, { q: "taza" }))) === "t3",
  "   el buscador mira también los mensajes y la pieza");
c(JSON.stringify(DE.cuentas(di, dc, de, "estado").map(x => x.nombre + x.n)) === JSON.stringify(["En marcha2", "Cambiado1", "Rechazado1", "Deshecho1"]), "   los estados, en texto y en su orden");
const VZ = sacar(CON, "verZoco");
c(/lista\.length >= ZOCO_ORDENAR_DESDE && window\.GP && window\.GP\.escaparate/.test(VZ) && /ZOCO_FILTRO = E\.estadoInicial\(esq\.conf, ZOCO_FILTRO\)/.test(VZ),
  "   la barra desde 5 tratos; el filtro sigue puesto al volver o tras deshacer un trueque");
c(/E\.enganchar\(\$\("#zoco-esc"\), \{[^}]*alPintar: cablearDeshacer \}\)/.test(VZ) && /function cablearDeshacer\(\)/.test(VZ), "🔴 tras filtrar, «Deshacer» sigue funcionando (alPintar)");
c(/: tabla\(lista\)\) \+ '<\/div>'/.test(VZ) && /Todavía no ha habido ningún trueque/.test(VZ), "   con pocos tratos (o sin pieza), la tabla de siempre");

// ── 5 · piel, iconos y simulacro
console.log("\n  · 5 · la piel, sin emojis, y un simulacro con bastante dentro");
const CSS = leer("assets/css/stargate.css");
c(/\.z-esc\{--gpe-borde:[^}]*--gpe-activo:var\(--teal/.test(CSS) && /@media\(max-width:560px\)\{\.z-esc \.gpe-barra/.test(CSS), "   la barra vestida de Nave (--gpe-*) y, en el móvil, buscador y orden a todo el ancho");
c(/min-height:40px/.test(PIEZA) && /flex-wrap:wrap/.test(PIEZA) && !/overflow-x/.test(PIEZA), "🔴 botones de 40 px que se reparten en varias líneas (nunca una tira que se desliza)");
const NUEVO = sacarVar(REC, "ZOCO_ORDENAR_DESDE") + ["claveRareza", "itemsZoco", "meFaltaZoco", "confZoco", "pintarZoco"].map(n => sacar(REC, n)).join("")
  + ["tipoPiezaZoco", "nombrePiezaZoco", "itemsZocoDocente", "confZocoDocente"].map(n => sacar(CON, n)).join("") + PIEZA;
c(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(NUEVO), "🔴 sin emojis en lo nuevo");
c(["escudo", "estrella", "ticket", "zoco"].every(n => fs.existsSync(path.join(raiz, "assets/img/iconos/p/" + n + ".png"))), "   los iconos de los grupos existen (assets/img/iconos/p/)");
c(/\[carta\(\), carta\(\), carta\(\), carta\(\), carta\(\), carta\(\), s >= 3 \? heroe\(\) : carta\(\)/.test(leer("assets/js/fuente.js")), "   el simulacro siembra 9 anuncios: se ve el Zoco ordenado");

console.log("\n  " + ok + " comprobaciones, " + fallos.length + " fallos");
if (fallos.length) process.exit(1);
