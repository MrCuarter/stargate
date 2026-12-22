/**
 * GAMIFICAPRO · LA HOJA DE LA SEMANA (22-dic-2026) — pieza del motor para los mods.
 *
 * El mínimo común del equipo docente, de un vistazo: pasar lista, el reto que toca y cerrar la clase. En la primera promoción de
 * STARGATE unos escuadrones pasaron lista y otros no, y cada docente llevaba su ritmo. Sin red ni pantalla: qué pasos y las
 * palabras los pone cada web; aquí, cuál está hecho, cuál toca, y el texto para copiar o imprimir.
 *
 *   GP.hojaSemana.estado({ pasos: [{ id, titulo, hecho?, texto }] }) →
 *     { pasos: [{ …, n, hecho, ahora }], de, hechos, completa }   (`ahora`: el primero sin hacer)
 *   GP.hojaSemana.llamadaDe(llamadas, desde, hasta) → la última llamada que empezó en esos días ({ id, inicio, n } o null).
 *     `llamadas`: [{ id, inicio (ms) }] · `desde` y `hasta`: "AAAA-MM-DD", los dos dentro · `n`: cuántas hubo.
 *   GP.hojaSemana.texto({ titulo, pasos, notas }) → la hoja en texto plano (sin etiquetas), una línea por paso.
 */
(function (raiz, fabrica) {
  var P = fabrica();
  if (typeof module === "object" && module.exports) module.exports = P;
  if (raiz) { raiz.GP = raiz.GP || {}; raiz.GP.hojaSemana = P; }
})(typeof window !== "undefined" ? window : null, function () {
  function estado(o) {
    var toca = false;
    var pasos = ((o && o.pasos) || []).filter(Boolean).map(function (p, i) {
      var x = {}; Object.keys(p).forEach(function (k) { x[k] = p[k]; });
      x.n = i + 1; x.hecho = !!p.hecho; x.ahora = !x.hecho && !toca; if (x.ahora) toca = true;
      return x;
    });
    var n = pasos.filter(function (p) { return p.hecho; }).length;
    return { pasos: pasos, de: pasos.length, hechos: n, completa: pasos.length > 0 && n === pasos.length };
  }

  function dia(ms) {
    var d = new Date(Number(ms)), dos = function (x) { return (x < 10 ? "0" : "") + x; };
    return isNaN(d) ? "" : d.getFullYear() + "-" + dos(d.getMonth() + 1) + "-" + dos(d.getDate());
  }

  function llamadaDe(llamadas, desde, hasta) {
    var L = (llamadas || []).filter(function (l) { var d = l && Number(l.inicio) > 0 ? dia(l.inicio) : ""; return d && d >= desde && d <= hasta; })
      .sort(function (a, b) { return Number(b.inicio) - Number(a.inicio); });
    return L.length ? { id: L[0].id, inicio: Number(L[0].inicio), n: L.length } : null;
  }

  function limpio(t) {
    return String(t == null ? "" : t).replace(/<[^>]*>/g, "").replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
      .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&").replace(/\*\*/g, "").replace(/\s+/g, " ").trim();
  }

  function texto(o) {
    o = o || {};
    return [limpio(o.titulo), ""].concat((o.pasos || []).filter(Boolean).map(function (p, i) {
      return (i + 1) + ". " + limpio(p.titulo) + (p.texto ? ": " + limpio(p.texto) : "");
    }), o.notas && o.notas.length ? [""] : [], (o.notas || []).map(function (n) { return "- " + limpio(n); })).join("\n").trim();
  }

  return { estado: estado, llamadaDe: llamadaDe, texto: texto };
});
