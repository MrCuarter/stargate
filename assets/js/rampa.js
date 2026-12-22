/**
 * GAMIFICAPRO · LA RAMPA DE ENTRADA (22-dic-2026) — pieza del motor para los mods.
 *
 * Al entrar por primera vez, la pantalla del estudiante enseñaba una docena de bloques a la vez. En la primera promoción de STARGATE,
 * quien hizo tres misiones en las dos primeras semanas siguió casi siempre; quien no hizo ninguna, la mitad. La rampa enseña UNA
 * cosa («haz esto ahora») hasta completar las primeras misiones o hasta que se acaba el plazo: a nadie se le cierra nada para siempre.
 * Sin red ni pantalla: qué misiones, en qué semana se explica cada una y las palabras las pone cada web.
 *
 *   var e = GP.rampa.estado({ pasos: ["L1","B1","B2"], hechos: ["L1"], semana: 1, semanas: 2, lanza: { L1:1, B1:1, B2:2 } });
 *   → null si no hay rampa (sin pasos, el curso no ha empezado o ya pasó el plazo), o
 *     { pasos: [{ id, n, hecho, ahora, espera }], de, hechos, quedan, ahora, espera, completa }
 *     `ahora`: la misión que toca ("" si no hay ninguna que se pueda hacer hoy) · `espera`: la semana en que llega la siguiente
 *     (0 si ya hay una que hacer) · `completa`: están todas (la web lo abre todo y puede celebrarlo).
 *   GP.rampa.activa(e) → ¿se enseña una sola cosa? (hay rampa y no está completa)
 *
 * LA VÍA RÁPIDA (22-dic) · quien llega con el curso en marcha veía de golpe todo lo atrasado, y casi la mitad no llegó a hacer nada.
 *   var e = GP.rampa.tardia({ alta: 7, desde: 5, semana: 7, semanas: 3, hechos: [], elige: ["A0","B1"], resto: ["L4","B3"…],
 *                             max: 3, lanza: { … } });
 *   → null si no llegó tarde (`alta` < `desde`), si ya lleva `max` misiones (de las que sean) o si pasaron sus `semanas` desde que
 *     llegó; si no, lo mismo que `estado`, más `tardia: true` y `alta`. Las misiones: las de `elige`, en su orden, y las que falten
 *     hasta `max`, de `resto`, la última que se lanzó al llegar (a igual semana, la que vaya antes en la lista). Salen de la semana en
 *     que llegó, así que no cambian de una semana a otra.
 */
(function (raiz, fabrica) {
  var P = fabrica();
  if (typeof module === "object" && module.exports) module.exports = P;
  if (raiz) { raiz.GP = raiz.GP || {}; raiz.GP.rampa = P; }
})(typeof window !== "undefined" ? window : null, function () {
  function num(x) { x = Number(x); return isFinite(x) ? x : 0; }

  function estado(o) {
    o = o || {};
    var ids = (o.pasos || []).filter(function (id, i, L) { return id && L.indexOf(id) === i; });
    var semana = num(o.semana), plazo = num(o.semanas), lanza = o.lanza || {}, hechos = o.hechos || [];
    if (!ids.length || semana < 1 || (plazo > 0 && semana > plazo)) return null;
    var pasos = ids.map(function (id, i) {
      var hecho = hechos.indexOf(id) >= 0, sem = num(lanza[id]);
      return { id: id, n: i + 1, hecho: hecho, ahora: false, espera: !hecho && sem > semana ? sem : 0 };
    });
    var n = pasos.filter(function (p) { return p.hecho; }).length;
    // la primera sin hacer que ya se puede hacer; si ninguna, cuándo llega la más cercana
    var toca = pasos.filter(function (p) { return !p.hecho && !p.espera; })[0] || null;
    if (toca) toca.ahora = true;
    var esperas = pasos.filter(function (p) { return p.espera; }).map(function (p) { return p.espera; });
    return {
      pasos: pasos, de: pasos.length, hechos: n, quedan: pasos.length - n, ahora: toca ? toca.id : "",
      espera: toca || !esperas.length ? 0 : Math.min.apply(null, esperas), completa: n === pasos.length,
    };
  }

  function activa(e) { return !!e && !e.completa; }

  function tardia(o) {
    o = o || {};
    var alta = num(o.alta), max = num(o.max) || 3, plazo = num(o.semanas), lanza = o.lanza || {}, hechos = o.hechos || [];
    var semana = Math.max(num(o.semana), alta);
    if (alta < 1 || alta < num(o.desde) || hechos.length >= max || (plazo > 0 && semana > alta + plazo - 1)) return null;
    var lanzada = function (id) { var s = num(lanza[id]); return s > 0 && s <= alta; };
    var ids = (o.elige || []).filter(lanzada).slice(0, max);
    var resto = (o.resto || []).filter(function (id) { return lanzada(id) && ids.indexOf(id) < 0; })
      .map(function (id, i) { return { id: id, i: i, sem: num(lanza[id]) }; })
      .sort(function (a, b) { return b.sem - a.sem || a.i - b.i; });
    while (ids.length < max && resto.length) ids.push(resto.shift().id);
    var e = estado({ pasos: ids, hechos: hechos, semana: semana, lanza: lanza });
    if (e) { e.tardia = true; e.alta = alta; }
    return e;
  }

  return { estado: estado, activa: activa, tardia: tardia };
});
