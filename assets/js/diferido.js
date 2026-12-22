/**
 * GAMIFICAPRO · FICHAR VIENDO LA GRABACIÓN (22-dic-2026) — pieza del motor para los mods.
 *
 * Quien trabaja a la hora de clase también puede fichar: el docente pone una pregunta que solo se contesta viendo la grabación, y
 * quien la responde bien cobra lo mismo que en directo. Apagado hasta que el docente pone la pregunta de ESA clase. Quién puede, si
 * la respuesta vale, los intentos y lo que se cobra, en el servidor (`modDiferido`); la respuesta no llega nunca a la web. Aquí, las
 * lecturas y qué clase enseñar; las palabras y la pantalla las pone cada web.
 *
 *   D = GP.diferido.crear({ fs: { db, collection, query, where, getDocs }, llamar })
 *   D.pendientes(grupo, uid, { mia(llamada), tz? }) → [{ id, inicio, hasta, pregunta }]  las que esa persona puede fichar hoy
 *   D.clases(grupo, { mia?, dias? })                → [{ id, inicio, abierta, pregunta, hasta }]  las cerradas y recientes, para el docente
 *   D.abrir(grupo, llamada, { respuesta, pregunta?, dias? }) · D.cerrar(grupo, llamada) · D.fichar(grupo, llamada, ficha, respuesta)
 *   Puras: GP.diferido.pendientesDe(llamadas, registros, { ahora, mia, tz }) y GP.diferido.clasesDe(llamadas, { ahora, mia, dias })
 */
(function (raiz, fabrica) {
  var P = fabrica();
  if (typeof module === "object" && module.exports) module.exports = P;
  if (raiz) { raiz.GP = raiz.GP || {}; raiz.GP.diferido = P; }
})(typeof window !== "undefined" ? window : null, function () {
  var LLAMADAS = "attendance_sessions", FICHAJES = "attendance_records", TZ = "Europe/Madrid";

  function ms(t) { var n = !t ? 0 : t.toMillis ? t.toMillis() : new Date(t).getTime(); return isNaN(n) ? 0 : n; }
  function dia(n, tz) { return n ? new Intl.DateTimeFormat("en-CA", { timeZone: tz || TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(n)) : ""; }
  /** El día de clase de un fichaje: el que apunta el servidor si fue viendo la grabación; si no, el día en que se fichó. */
  function diaDe(r, tz) { return r.diferido ? String(r.dia || "") : dia(ms(r.registeredAt), tz); }
  /** ¿Sigue en directo? (activa y sin caducar) */
  function enDirecto(s, ahora) { return s.active === true && ms(s.endTime) > ahora; }
  function porFecha(a, b) { return b.inicio - a.inicio; }

  function pendientesDe(llamadas, registros, o) {
    o = o || {};
    var ahora = o.ahora || Date.now(), regs = registros || [];
    return (llamadas || []).filter(function (s) {
      var q = s.modDiferido || {};
      if (s.modDiferidoAbierto !== true || ms(q.hasta) <= ahora || enDirecto(s, ahora)) return false;
      if (o.mia && !o.mia(s)) return false;
      var d = dia(ms(s.startTime), o.tz);
      return !regs.some(function (r) { return r.sessionId === s.id || diaDe(r, o.tz) === d; });   // una por día de clase, como en directo
    }).map(function (s) { return { id: s.id, inicio: ms(s.startTime), hasta: ms(s.modDiferido.hasta), pregunta: String(s.modDiferido.pregunta || "") }; })
      .sort(porFecha);
  }

  function clasesDe(llamadas, o) {
    o = o || {};
    var ahora = o.ahora || Date.now(), desde = ahora - (o.dias || 21) * 864e5;
    return (llamadas || []).filter(function (s) { return ms(s.startTime) >= desde && !enDirecto(s, ahora) && (!o.mia || o.mia(s)); })
      .map(function (s) {
        var q = s.modDiferido || {}, abierta = s.modDiferidoAbierto === true && ms(q.hasta) > ahora;
        return { id: s.id, inicio: ms(s.startTime), abierta: abierta, pregunta: abierta ? String(q.pregunta || "") : "", hasta: abierta ? ms(q.hasta) : 0 };
      }).sort(porFecha);
  }

  function crear(ctx) {
    var fs = ctx.fs, llamar = ctx.llamar;
    function lee(col, filtros) {
      return fs.getDocs(fs.query.apply(null, [fs.collection(fs.db, col)].concat(filtros.map(function (f) { return fs.where(f[0], "==", f[1]); }))))
        .then(function (r) { return r.docs.map(function (d) { return Object.assign({ id: d.id }, d.data()); }); });
    }
    return {
      /** Si no hay ninguna abierta (lo normal), es una sola lectura: los fichajes solo se piden cuando hay algo que enseñar. */
      pendientes: function (grupo, uid, o) {
        if (!grupo || !uid) return Promise.resolve([]);
        return lee(LLAMADAS, [["projectId", grupo], ["modDiferidoAbierto", true]]).then(function (L) {
          if (!pendientesDe(L, [], o).length) return [];
          return lee(FICHAJES, [["projectId", grupo], ["userId", uid]]).then(function (R) { return pendientesDe(L, R, o); });
        });
      },
      clases: function (grupo, o) { return lee(LLAMADAS, [["projectId", grupo]]).then(function (L) { return clasesDe(L, o); }); },
      abrir: function (grupo, id, o) {
        o = o || {};
        var d = { accion: "abrir", projectId: grupo, sessionId: id, respuesta: String(o.respuesta || "") };
        if (o.pregunta) d.pregunta = String(o.pregunta);
        if (o.dias) d.dias = Number(o.dias);
        return llamar("modDiferido", d);
      },
      cerrar: function (grupo, id) { return llamar("modDiferido", { accion: "cerrar", projectId: grupo, sessionId: id }); },
      fichar: function (grupo, id, ficha, respuesta) {
        return llamar("modDiferido", { accion: "fichar", projectId: grupo, sessionId: id, studentProfileId: ficha, respuesta: String(respuesta || "") });
      },
    };
  }

  return { crear: crear, pendientesDe: pendientesDe, clasesDe: clasesDe };
});
