/**
 * GAMIFICAPRO · CADA RETO, UN TROZO DE LA ENTREGA (22-dic-2026) — pieza del motor para los mods.
 *
 * En la primera promoción de STARGATE la gente se descolgaba al acercarse a cada entrega: los retos parecían trabajo de más. Esta
 * pieza dice, de un reto, qué parte de una entrega deja hecha (antes de entregarla) o qué entrega reutiliza (después). Sin red ni
 * pantalla: las entregas, qué aporta cada reto y las palabras las pone cada web.
 *
 *   entregas: [{ clave, n, retos: [[id, aporta]], despues: [[id, aporta]] }]   (`retos`: los que la adelantan; `despues`: los que la usan)
 *   GP.trozos.de(entregas, id) → [{ clave, n, cuando: "antes" | "despues", aporta }]  ([] si el reto no toca ninguna)
 *   GP.trozos.sueltos(entregas, ids) → los que no tocan ninguna entrega (para las pruebas de cada web)
 */
(function (raiz, fabrica) {
  var P = fabrica();
  if (typeof module === "object" && module.exports) module.exports = P;
  if (raiz) { raiz.GP = raiz.GP || {}; raiz.GP.trozos = P; }
})(typeof window !== "undefined" ? window : null, function () {
  function de(entregas, id) {
    var out = [];
    (entregas || []).forEach(function (e) {
      if (!e) return;
      [["antes", e.retos], ["despues", e.despues]].forEach(function (par) {
        (par[1] || []).forEach(function (r) {
          if (r && r[0] === id) out.push({ clave: e.clave || "", n: e.n || 0, cuando: par[0], aporta: String(r[1] || "") });
        });
      });
    });
    return out;
  }

  function sueltos(entregas, ids) { return (ids || []).filter(function (id) { return !de(entregas, id).length; }); }

  return { de: de, sueltos: sueltos };
});
