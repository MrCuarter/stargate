/**
 * GAMIFICAPRO · EL ESCAPARATE: BUSCAR, FILTRAR, ORDENAR Y AGRUPAR UNA LISTA DE COSAS (30-nov-2026) — pieza del motor para cualquier mod.
 *
 * Norberto, del Zoco Estelar de STARGATE: «Hay mucho desorden! Es una locura. Debemos clasificar por tipo de lo que se vende,
 * precio, etc… Ahora mismo creo que está todo puesto por orden cronológico. Permite filtrar o buscar de forma rápida. Filtrar
 * por usuario, tipo, etc…». Lo mismo le pasa a cualquier lista larga de cosas: el Zoco del recluta, el registro de trueques del
 * docente, una tienda, un inventario, las pujas. La pieza no sabe qué es un héroe ni un cromo: cada web le dice cómo se busca,
 * por qué se filtra y cómo se ordena (`conf`), y pinta cada cosa a su manera (`pintar`).
 *
 * Lo puro (lo prueba tests/sdk/escaparate.test.ts):
 *   GP.escaparate.normalizar(s)                  → sin tildes, en minúsculas y sin espacios de sobra («Épica » → «epica»).
 *   GP.escaparate.estadoInicial(conf, guardado)  → { q, f:{clave:valor}, c:{clave:bool}, orden } (lo guardado que aún valga).
 *   GP.escaparate.aplicar(items, conf, estado)   → lo que pasa la búsqueda, los filtros y las casillas, en el orden elegido.
 *                                                   NO toca `items`. Con el estado vacío y sin orden, la misma lista.
 *   GP.escaparate.cuentas(items, conf, estado, clave) → [{ valor, nombre, n }] de un filtro, contando con LOS DEMÁS filtros puestos
 *                                                   (así cada botón dice cuántas quedarían al pulsarlo). Salen todos los valores
 *                                                   de la lista, también los que se quedan en 0 (se pintan apagados). Los valores en el
 *                                                   orden de `filtro.orden` (si lo hay) y después por nombre.
 *   GP.escaparate.grupos(lista, conf, estado)    → [{ valor, nombre, items }] si `conf.agrupar` nombra un filtro que está en
 *                                                   «todo»; si no, null (se pinta la lista seguida).
 *   GP.escaparate.activo(conf, estado)           → true si hay algo puesto (búsqueda, filtro o casilla).
 *
 * En la página:
 *   GP.escaparate.html({ items, conf, estado, pintar })   → la barra y la lista, en un texto (para las webs que pintan con
 *        innerHTML). `pintar(lista, grupos, estado)` devuelve el HTML de las cosas (grupos: lo de arriba, o null).
 *   GP.escaparate.enganchar(caja, { items, conf, estado, pintar, alCambiar, alPintar })
 *        Sobre lo que dejó `html` dentro de `caja`: escribir, pulsar un botón, elegir en una lista o marcar una casilla cambia
 *        `estado` (EL MISMO objeto, para que la web lo conserve al repintar) y repinta solo los filtros y la lista: el buscador
 *        no se repinta, así que no pierde el foco ni lo escrito. Tras repintar, `alPintar(caja)` (la web vuelve a cablear sus
 *        botones) y `alCambiar(estado)`. → { refrescar(itemsNuevos?), estado }
 *   GP.escaparate.CSS: el estilo, sin piel (variables --gpe-*). Se pone solo la primera vez.
 *
 * conf = {
 *   textos: { buscar, orden, todo, limpiar, cuantas ('{n} de {total}'), nada (nada pasa los filtros), vacio (no hay nada: si falta, `nada`) },
 *   buscarEn(item) → texto donde se busca (nombre, de quién es, la serie…),
 *   filtros: [{ clave, etiqueta, valor(item) → valor o [valores], nombre(valor) → texto, como: 'botones' | 'lista', orden: [valores] }],
 *   casillas: [{ clave, etiqueta, cumple(item) → bool }],
 *   ordenes: [{ clave, etiqueta, cmp(a, b) }] (el primero, el de por defecto),
 *   agrupar: clave de un filtro (se agrupa por él mientras esté en «todo»),
 * }
 * Para móvil: los botones se reparten en varias líneas (nunca una tira que se desliza con la barra oculta), miden 40 px de alto
 * y nada tiene ancho fijo.
 *
 * Cada web la copia en su build (assets/js/escaparate.js, con `guardas.copiar_pieza`) y NO se edita allí: aquí.
 */
(function () {
  if (window.GP && window.GP.escaparate) return;   // (copiada en dos sitios de la misma página: una sola vez)

  var CSS = ".gpe-barra{display:flex;flex-direction:column;gap:.5rem;margin:.4rem 0 .8rem;min-width:0}" +
    ".gpe-fila{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;min-width:0}" +
    ".gpe-q{flex:1 1 12rem;min-width:0;min-height:40px;padding:.45rem .7rem;border-radius:10px;font:inherit;" +
    "border:1px solid var(--gpe-borde,rgba(127,127,127,.45));background:var(--gpe-fondo,transparent);color:inherit}" +
    ".gpe-sel{display:inline-flex;align-items:center;gap:.35rem;min-width:0;max-width:100%;font-size:.92em}" +
    ".gpe-sel select{min-height:40px;min-width:0;max-width:100%;padding:.3rem .5rem;border-radius:10px;font:inherit;" +
    "border:1px solid var(--gpe-borde,rgba(127,127,127,.45));background:var(--gpe-fondo,transparent);color:inherit}" +
    ".gpe-grupo{display:flex;flex-wrap:wrap;gap:.35rem;align-items:center;min-width:0;border:0;margin:0;padding:0}" +
    ".gpe-et{font-size:.85em;opacity:.8;margin-right:.15rem}" +
    ".gpe-b{min-height:40px;padding:.3rem .75rem;border-radius:999px;font:inherit;font-size:.92em;cursor:pointer;" +
    "border:1px solid var(--gpe-borde,rgba(127,127,127,.45));background:var(--gpe-fondo,transparent);color:inherit;" +
    "display:inline-flex;align-items:center;gap:.35rem;max-width:100%;white-space:normal;text-align:left}" +
    ".gpe-b[aria-pressed=true]{background:var(--gpe-activo,#5b4bd6);border-color:var(--gpe-activo,#5b4bd6);color:var(--gpe-activo-texto,#fff)}" +
    ".gpe-b[disabled]{opacity:.45;cursor:default}" +
    ".gpe-n{font-size:.82em;opacity:.75;font-variant-numeric:tabular-nums}" +
    ".gpe-b[aria-pressed=true] .gpe-n{opacity:.95}" +
    ".gpe-pie{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;font-size:.9em;opacity:.9}" +
    ".gpe-limpiar{min-height:40px;padding:.2rem .6rem;border:0;background:transparent;color:inherit;text-decoration:underline;cursor:pointer;font:inherit}" +
    ".gpe-grupo-t{margin:1rem 0 .45rem;font-size:1rem;display:flex;gap:.4rem;align-items:baseline}" +
    ".gpe-nada{opacity:.8;margin:.6rem 0}";

  function ponerCSS() {
    if (typeof document === "undefined" || !document.head || document.getElementById("gpe-css")) return;
    var s = document.createElement("style"); s.id = "gpe-css"; s.textContent = CSS; document.head.appendChild(s);
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }
  var TEXTOS = { buscar: "Buscar…", orden: "Ordenar", todo: "Todo", limpiar: "Quitar filtros", cuantas: "{n} de {total}", nada: "Nada coincide con lo que buscas.", vacio: "" };
  function textos(conf) { var t = {}, k; for (k in TEXTOS) t[k] = TEXTOS[k]; var o = (conf && conf.textos) || {}; for (k in o) if (o[k] != null) t[k] = o[k]; return t; }

  // ───────────────────────────────────────────────────────────────────────────────── lo puro
  function normalizar(s) {
    var t = String(s == null ? "" : s).toLowerCase();
    if (t.normalize) t = t.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    return t.replace(/\s+/g, " ").trim();
  }
  function filtrosDe(conf) { return (conf && conf.filtros) || []; }
  function casillasDe(conf) { return (conf && conf.casillas) || []; }
  function ordenesDe(conf) { return (conf && conf.ordenes) || []; }
  function valores(f, item) { var v = f.valor(item); return (Array.isArray(v) ? v : [v]).filter(function (x) { return x != null && x !== ""; }).map(String); }

  function estadoInicial(conf, guardado) {
    var g = guardado || {}, e = { q: typeof g.q === "string" ? g.q : "", f: {}, c: {}, orden: "" };
    filtrosDe(conf).forEach(function (f) { e.f[f.clave] = (g.f && typeof g.f[f.clave] === "string") ? g.f[f.clave] : ""; });
    casillasDe(conf).forEach(function (c) { e.c[c.clave] = !!(g.c && g.c[c.clave]); });
    var O = ordenesDe(conf);
    e.orden = O.some(function (o) { return o.clave === g.orden; }) ? g.orden : (O[0] ? O[0].clave : "");
    return e;
  }
  /** ¿Pasa `item` lo puesto en `estado`? `sin`: la clave de un filtro que no se mira (para contar sus botones). */
  function pasa(item, conf, estado, sin) {
    var e = estado || {}, q = normalizar(e.q);
    if (q && conf.buscarEn) {
      var hay = normalizar(conf.buscarEn(item));
      var palabras = q.split(" ");
      for (var i = 0; i < palabras.length; i++) if (hay.indexOf(palabras[i]) < 0) return false;
    }
    var F = filtrosDe(conf);
    for (var j = 0; j < F.length; j++) {
      var f = F[j], v = e.f && e.f[f.clave];
      if (!v || f.clave === sin) continue;
      if (valores(f, item).indexOf(v) < 0) return false;
    }
    var C = casillasDe(conf);
    for (var k = 0; k < C.length; k++) if (e.c && e.c[C[k].clave] && !C[k].cumple(item)) return false;
    return true;
  }
  function aplicar(items, conf, estado) {
    var L = (items || []).filter(function (x) { return pasa(x, conf, estado); });
    var o = ordenesDe(conf).filter(function (x) { return x.clave === (estado && estado.orden); })[0];
    if (o && o.cmp) {   // (estable: a igualdad, el orden de antes)
      L = L.map(function (x, i) { return [x, i]; }).sort(function (a, b) { return o.cmp(a[0], b[0]) || a[1] - b[1]; }).map(function (p) { return p[0]; });
    }
    return L;
  }
  function nombreDe(f, v) { return f.nombre ? f.nombre(v) : v; }
  function ordenarValores(f, vals) {
    var O = f.orden || [];
    return vals.sort(function (a, b) {
      var ia = O.indexOf(a), ib = O.indexOf(b);
      if (ia >= 0 || ib >= 0) return (ia < 0 ? 1e9 : ia) - (ib < 0 ? 1e9 : ib);
      return normalizar(nombreDe(f, a)).localeCompare(normalizar(nombreDe(f, b)), "es");
    });
  }
  function cuentas(items, conf, estado, clave) {
    var f = filtrosDe(conf).filter(function (x) { return x.clave === clave; })[0]; if (!f) return [];
    var n = {};
    // todos los valores que hay en la lista, también los que con lo puesto se quedan en 0 (el botón sigue en su sitio, apagado:
    // la barra no salta al filtrar)
    (items || []).forEach(function (x) {
      var dentro = pasa(x, conf, estado, clave);
      valores(f, x).forEach(function (v) { n[v] = (n[v] || 0) + (dentro ? 1 : 0); });
    });
    // lo elegido sale siempre, aunque ya no quede nada (para poder quitarlo)
    var elegido = estado && estado.f && estado.f[clave]; if (elegido && !(elegido in n)) n[elegido] = 0;
    return ordenarValores(f, Object.keys(n)).map(function (v) { return { valor: v, nombre: nombreDe(f, v), n: n[v] }; });
  }
  function grupos(lista, conf, estado) {
    var clave = conf && conf.agrupar; if (!clave) return null;
    var f = filtrosDe(conf).filter(function (x) { return x.clave === clave; })[0];
    if (!f || (estado && estado.f && estado.f[clave])) return null;
    var por = {}, orden = [];
    (lista || []).forEach(function (x) {
      var v = valores(f, x)[0] || "";
      if (!por[v]) { por[v] = []; orden.push(v); }
      por[v].push(x);
    });
    return ordenarValores(f, orden).map(function (v) { return { valor: v, nombre: nombreDe(f, v), items: por[v] }; });
  }
  function conCasilla(estado, clave) {
    var e = estado || {}, c = {}, k; for (k in (e.c || {})) c[k] = e.c[k]; c[clave] = true;
    return { q: e.q, f: e.f, c: c, orden: e.orden };
  }
  function activo(conf, estado) {
    var e = estado || {};
    if (normalizar(e.q)) return true;
    if (filtrosDe(conf).some(function (f) { return e.f && e.f[f.clave]; })) return true;
    return casillasDe(conf).some(function (c) { return e.c && e.c[c.clave]; });
  }

  // ───────────────────────────────────────────────────────────────────────────────── el HTML
  function htmlFiltros(items, conf, estado) {
    var T = textos(conf), out = "";
    filtrosDe(conf).forEach(function (f) {
      var C = cuentas(items, conf, estado, f.clave), elegido = (estado.f && estado.f[f.clave]) || "";
      // (un filtro con un solo valor en toda la lista no filtra nada: no se enseña. Se decide con la lista entera, no con lo
      // puesto, para que la barra no cambie de forma al filtrar)
      if (C.length < 2 && !elegido) return;
      var total = (items || []).filter(function (x) { return pasa(x, conf, estado, f.clave); }).length;
      if (f.como === "lista") {
        out += '<label class="gpe-sel"><span class="gpe-et">' + esc(f.etiqueta) + '</span><select data-gpe-f="' + esc(f.clave) + '" aria-label="' + esc(f.etiqueta) + '">' +
          '<option value="">' + esc(T.todo) + ' (' + total + ')</option>' +
          C.map(function (c) { return '<option value="' + esc(c.valor) + '"' + (c.valor === elegido ? " selected" : "") + (c.n === 0 && c.valor !== elegido ? " disabled" : "") + ">" + esc(c.nombre) + " (" + c.n + ")</option>"; }).join("") +
          "</select></label>";
      } else {
        out += '<div class="gpe-grupo" role="group" aria-label="' + esc(f.etiqueta) + '"><span class="gpe-et">' + esc(f.etiqueta) + "</span>" +
          '<button type="button" class="gpe-b" data-gpe-f="' + esc(f.clave) + '" data-gpe-v="" aria-pressed="' + (!elegido) + '">' + esc(T.todo) + ' <span class="gpe-n">' + total + "</span></button>" +
          C.map(function (c) {
            return '<button type="button" class="gpe-b" data-gpe-f="' + esc(f.clave) + '" data-gpe-v="' + esc(c.valor) + '" aria-pressed="' + (c.valor === elegido) + '"' +
              (c.n === 0 && c.valor !== elegido ? " disabled" : "") + ">" + esc(c.nombre) + ' <span class="gpe-n">' + c.n + "</span></button>";
          }).join("") + "</div>";
      }
    });
    var cas = casillasDe(conf);
    if (cas.length) {
      out += '<div class="gpe-grupo">' + cas.map(function (c) {
        var on = !!(estado.c && estado.c[c.clave]);
        var n = (items || []).filter(function (x) { return pasa(x, conf, conCasilla(estado, c.clave)); }).length;   // (las que quedarían con ella puesta)
        return '<button type="button" class="gpe-b" data-gpe-c="' + esc(c.clave) + '" aria-pressed="' + on + '">' + esc(c.etiqueta) + ' <span class="gpe-n">' + n + "</span></button>";
      }).join("") + "</div>";
    }
    var lista = aplicar(items, conf, estado);
    out += '<div class="gpe-pie" aria-live="polite"><span>' + esc(T.cuantas.replace("{n}", lista.length).replace("{total}", (items || []).length)) + "</span>" +
      (activo(conf, estado) ? '<button type="button" class="gpe-limpiar" data-gpe-limpiar>' + esc(T.limpiar) + "</button>" : "") + "</div>";
    return out;
  }
  function htmlLista(items, conf, estado, pintar) {
    var T = textos(conf), lista = aplicar(items, conf, estado);
    if (!lista.length) return '<p class="gpe-nada">' + esc((!(items || []).length && T.vacio) || T.nada) + "</p>";
    return pintar(lista, grupos(lista, conf, estado), estado);
  }
  function html(o) {
    ponerCSS();
    var conf = o.conf, e = o.estado, T = textos(conf), O = ordenesDe(conf);
    return '<div class="gpe-barra"><div class="gpe-fila">' +
      (conf.buscarEn ? '<input type="search" class="gpe-q" data-gpe-q placeholder="' + esc(T.buscar) + '" aria-label="' + esc(T.buscar) + '" value="' + esc(e.q) + '" autocomplete="off">' : "") +
      (O.length > 1 ? '<label class="gpe-sel"><span class="gpe-et">' + esc(T.orden) + '</span><select data-gpe-orden aria-label="' + esc(T.orden) + '">' +
        O.map(function (x) { return '<option value="' + esc(x.clave) + '"' + (x.clave === e.orden ? " selected" : "") + ">" + esc(x.etiqueta) + "</option>"; }).join("") +
        "</select></label>" : "") +
      '</div><div class="gpe-filtros">' + htmlFiltros(o.items, conf, e) + "</div></div>" +
      '<div class="gpe-lista">' + htmlLista(o.items, conf, e, o.pintar) + "</div>";
  }

  // ───────────────────────────────────────────────────────────────────────────────── en la página
  function enganchar(caja, o) {
    if (!caja) return null;
    ponerCSS();
    var items = o.items, conf = o.conf, e = o.estado, espera = null;
    if (!e.f) e.f = {}; if (!e.c) e.c = {};
    function repintar() {
      var fil = caja.querySelector(".gpe-filtros"), lis = caja.querySelector(".gpe-lista");
      // el foco, donde estaba: el botón o la lista de los filtros se repintan y se busca el mismo (por sus atributos, sin montar
      // un selector con los valores, que pueden traer comillas)
      // (una web que cambia el <select> por un desplegable suyo deja el foco en su botón, al lado: se mira su hermano)
      var a = document.activeElement, marca = null;
      if (a && fil && fil.contains(a) && a.getAttribute) {
        var nodo = a.hasAttribute("data-gpe-f") || a.hasAttribute("data-gpe-c") || a.hasAttribute("data-gpe-limpiar") ? a
          : (a.parentElement && a.parentElement.querySelector ? a.parentElement.querySelector("[data-gpe-f],[data-gpe-c]") : null);
        if (nodo && nodo.hasAttribute("data-gpe-limpiar")) marca = caja.querySelector("[data-gpe-q]");
        else if (nodo) marca = [nodo.getAttribute("data-gpe-f"), nodo.getAttribute("data-gpe-v"), nodo.getAttribute("data-gpe-c")];
      }
      if (fil) fil.innerHTML = htmlFiltros(items, conf, e);
      if (lis) lis.innerHTML = htmlLista(items, conf, e, o.pintar);
      if (marca && marca.focus) marca.focus();
      else if (marca && fil) {
        var cand = fil.querySelectorAll("[data-gpe-f],[data-gpe-c]");
        for (var i = 0; i < cand.length; i++) {
          var b = cand[i];
          if (b.getAttribute("data-gpe-f") === marca[0] && b.getAttribute("data-gpe-v") === marca[1] && b.getAttribute("data-gpe-c") === marca[2]) {
            // (un <select> recién pintado, en la vuelta siguiente: la web que lo cambia por el suyo ya lo ha hecho)
            if (b.tagName === "SELECT") setTimeout(function (x) { return function () { if (x.focus) x.focus(); }; }(b), 0); else if (b.focus) b.focus();
            break;
          }
        }
      }
      if (o.alPintar) o.alPintar(caja);
      if (o.alCambiar) o.alCambiar(e);
    }
    caja.addEventListener("input", function (ev) {
      var t = ev.target; if (!t || !t.hasAttribute || !t.hasAttribute("data-gpe-q")) return;
      e.q = t.value;
      clearTimeout(espera); espera = setTimeout(repintar, 150);
    });
    caja.addEventListener("change", function (ev) {
      var t = ev.target; if (!t || !t.getAttribute) return;
      if (t.hasAttribute("data-gpe-orden")) { e.orden = t.value; repintar(); }
      else if (t.tagName === "SELECT" && t.getAttribute("data-gpe-f")) {
        var clave = t.getAttribute("data-gpe-f");
        e.f[clave] = t.value; repintar();
        // quien acaba de elegir en esta lista sigue en ella (repintada); también si la web la cambió por un desplegable suyo, que
        // devuelve el foco a su botón viejo, ya fuera de la página: en la vuelta siguiente, a la nueva
        setTimeout(function () {
          var L = caja.querySelectorAll("select[data-gpe-f]");
          for (var i = 0; i < L.length; i++) if (L[i].getAttribute("data-gpe-f") === clave) { if (L[i].focus) L[i].focus(); break; }
        }, 0);
      }
    });
    caja.addEventListener("click", function (ev) {
      var t = ev.target && ev.target.closest ? ev.target.closest("[data-gpe-f],[data-gpe-c],[data-gpe-limpiar]") : null;
      if (!t || !caja.contains(t) || t.tagName === "SELECT") return;
      if (t.hasAttribute("data-gpe-limpiar")) {
        var q = caja.querySelector("[data-gpe-q]");
        e.q = ""; if (q) q.value = "";
        Object.keys(e.f).forEach(function (k) { e.f[k] = ""; });
        Object.keys(e.c).forEach(function (k) { e.c[k] = false; });
      } else if (t.hasAttribute("data-gpe-c")) { var k = t.getAttribute("data-gpe-c"); e.c[k] = !e.c[k]; }
      else { e.f[t.getAttribute("data-gpe-f")] = t.getAttribute("data-gpe-v") || ""; }
      repintar();
    });
    return { estado: e, refrescar: function (nuevos) { if (nuevos) items = nuevos; repintar(); } };
  }

  window.GP = window.GP || {};
  window.GP.escaparate = { normalizar: normalizar, estadoInicial: estadoInicial, aplicar: aplicar, cuentas: cuentas, grupos: grupos,
    activo: activo, html: html, enganchar: enganchar, CSS: CSS };
})();
