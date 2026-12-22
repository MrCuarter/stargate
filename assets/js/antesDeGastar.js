/**
 * GAMIFICAPRO · ANTES DE GASTAR (22-dic-2026) — pieza del motor para los mods (STARGATE y DPG).
 *
 * En los dos mods la moneda (créditos, oro) se canjea al final por subidas de nota, pero esas recompensas no se ven hasta que se
 * abren. En la primera promoción hubo quien se lo gastó todo antes y lo supo tarde: «no sabía que se canjeaban por nota». Esta pieza
 * hace la cuenta que falta en la ventana de «¿Lo canjeo?»: desde cuándo se canjea por nota, cuál es la más barata y cuánto queda
 * después de este gasto. Sin red ni pantalla: lo que cuesta, desde qué semana y las palabras las pone cada web.
 *
 *   var c = GP.antesDeGastar.cuenta({ coste, saldo, esNota, notas: [{ nombre, coste, desde, agotada }], semana });
 *   → null si no hay nada que avisar (gratis, ya es una subida de nota, el grupo no las tiene o ya las ha usado todas), o
 *     { abierto, desde, minimo, nombre, quedan, llega, dejaDeLlegar }
 *   GP.antesDeGastar.frase(c, { cerrado, abierto, dejaDeLlegar }) → la frase, con {desde} {minimo} {nombre} {quedan} cambiados.
 *     `dejaDeLlegar` se añade al final cuando con este gasto ya no alcanza y antes sí.
 */
(function (raiz, fabrica) {
  var P = fabrica();
  if (typeof module === "object" && module.exports) module.exports = P;
  if (raiz) { raiz.GP = raiz.GP || {}; raiz.GP.antesDeGastar = P; }
})(typeof window !== "undefined" ? window : null, function () {
  function num(x) { x = Number(x); return isFinite(x) ? x : 0; }

  function cuenta(o) {
    o = o || {};
    var coste = num(o.coste), saldo = num(o.saldo);
    if (coste <= 0 || o.esNota) return null;
    var notas = (o.notas || []).filter(function (x) { return x && !x.agotada && num(x.coste) > 0; });
    if (!notas.length) return null;
    var barata = notas.reduce(function (a, b) { return num(b.coste) < num(a.coste) ? b : a; });
    var desde = Math.min.apply(null, notas.map(function (x) { return num(x.desde); })), quedan = Math.max(0, saldo - coste), minimo = num(barata.coste);
    return {
      abierto: num(o.semana) >= desde, desde: desde, minimo: minimo, nombre: String(barata.nombre || ""), quedan: quedan,
      llega: quedan >= minimo, dejaDeLlegar: saldo >= minimo && quedan < minimo,
    };
  }

  function frase(c, textos) {
    if (!c) return "";
    var t = textos || {}, base = (c.abierto ? t.abierto : t.cerrado) || "";
    if (c.dejaDeLlegar && t.dejaDeLlegar) base += (base ? " " : "") + t.dejaDeLlegar;
    return base.replace(/\{(desde|minimo|nombre|quedan)\}/g, function (_, k) { return String(c[k]); });
  }

  return { cuenta: cuenta, frase: frase };
});
