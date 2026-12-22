/**
 * Batería 177 · 22-dic · «Tu ficha»: el título, el fondo y el marco, juntos en el Bazar.
 * Iban sueltos entre sobres y cápsulas. Aquí se ejecuta el Bazar de verdad con un catálogo inventado y se mira
 * que los tres salgan en su bloque, una sola vez, con su botón, y que nada más cambie de sitio.
 */
const fs = require("fs"), path = require("path");
const R = path.join(__dirname, ".."), J = fs.readFileSync(path.join(R, "assets/js/recluta.js"), "utf8");
let n = 0, f = 0;
const c = (ok, t) => { n++; if (!ok) { f++; console.log("  ✗ " + t); } };
const trozo = (a, b) => { const i = J.indexOf(a), j = J.indexOf(b, i); if (i < 0 || j < 0) throw new Error("no encuentro " + a); return J.slice(i, j); };
const ADORNO = trozo("  var ES_ADORNO={", "\n") + "\n";
const FUN = trozo("  function recompensas(){", "  // ================= EL ZOCO ESTELAR");
function bazar(cat, yo, capitulos) {
  const st = { d: { recompensas: cat }, semanas: Array(15).fill(0), yo, estado: "curso", actual: 5 };
  return new Function("st", "esc", "motorNuevo", "porCapitulos", "desdeRecompensa", "vivaOferta", "tarjetaSorteo", "repesSobre", "conRepes",
    "queEs", "resumenDesc", "esCofre", "franjaDeNota", "tarjetaOferta", "fecha", "capsAbiertos", "capsTipo", "semanaCap", "window",
    ADORNO + FUN + "; return recompensas();")(st, x => String(x == null ? "" : x), () => true, () => capitulos, x => x.desde || 1, () => false,
    () => "", () => 3, x => x, t => ["", t, ""], x => x || "", () => false, () => "", () => "", x => x, () => [], () => [], () => 1, {});
}
const CAT = [
  { id: "a", nombre: "Sobre", tipo: "cromo", coste: 45, max: 99 },
  { id: "b", nombre: "Título de recluta", tipo: "titulo", coste: 60, max: 1 },
  { id: "c", nombre: "Cápsula", tipo: "heroe", coste: 180, max: 99 },
  { id: "d", nombre: "Fondo de ficha: tu planeta", tipo: "fondo", coste: 90, max: 1 },
  { id: "e", nombre: "Marco dorado del avatar", tipo: "marco", coste: 120, max: 1, desde: 9 },
];
const h = bazar(CAT, { creditos: 500, canjeados: { "Título de recluta": 1 }, titulo: "X" }, false), i = h.indexOf('id="rec-ficha"');
c(i > 0, "🔴 el Bazar tiene el bloque «Tu ficha»");
const antes = h.slice(0, i), ficha = h.slice(i);
c(antes.includes("Sobre") && antes.includes("Cápsula"), "los sobres y las cápsulas siguen arriba");
c(!/data-tipo="(titulo|fondo|marco)"/.test(antes), "arriba no queda ningún adorno suelto");
c(ficha.includes("Título de recluta") && ficha.includes("Fondo de ficha: tu planeta"), "título y fondo, dentro del bloque");
c(!/data-tipo="(cromo|heroe)"/.test(ficha), "y dentro no se cuela nada más");
c(/data-canje="d"[^>]*data-nombre="Fondo de ficha: tu planeta"/.test(ficha), "el fondo se compra desde el bloque, con su nombre de siempre");
c(/data-ponerse="titulo"[^>]*>Cambiarlo</.test(ficha), "🔴 lo ya comprado se cambia ahí mismo");
c((h.match(/<h3>Título de recluta<\/h3>/g) || []).length === 1, "cada tarjeta sale una vez");
c(ficha.includes("Se desbloquea en la semana 9"), "el que aún no toca, bloqueado en su bloque");
c(!/rec-ficha/.test(bazar(CAT.slice(0, 1), { creditos: 0 }, false)), "sin adornos en el catálogo, no hay bloque vacío");
c(!/rec-ficha/.test(bazar([CAT[0], CAT[4]], { creditos: 0 }, true)), "por capítulos, si aún no toca ninguno, tampoco");
const css = fs.readFileSync(path.join(R, "assets/css/stargate.css"), "utf8");
c(/\.rec-ficha\{/.test(css), "el bloque tiene su aire en la hoja de estilo");
console.log("  Batería 177 · " + n + " comprobaciones, " + f + " fallos");
process.exit(f ? 1 : 0);
