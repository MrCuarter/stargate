/**
 * GAMIFICAPRO · LAS BARRAS QUE SE ESCONDEN SOLAS (23-dic-2026) — pieza del motor para cualquier mod.
 *
 * Norberto, sobre la clase en directo y los juegos: «¿No habíamos hecho la barra desplegable y más inteligente? Que se oculte durante la
 * presentación o el juego y aparezca cuando haya que usarse». Es la hermana de `lateral.js` (el panel de al lado), para lo de arriba y
 * lo de abajo: la cabecera con los botones, la línea de tiempo, el pie.
 *
 *   - Mientras NO se presenta ni se juega, las barras están en su sitio, como siempre.
 *   - Al empezar, se recogen: dejan su hueco a lo principal, que crece, y queda un ASA pequeña en el borde.
 *   - Vuelven a salir ENCIMA, sin mover nada de sitio: al llevar el ratón al borde, al pulsar el asa (o Intro sobre ella) o cuando lo
 *     pide la web (`mostrar`). Y se van solas al apartarse, al tocar fuera o con Esc, salvo que haya un menú abierto (`o.ocupado`).
 *   - Al parar (`cuando` deja de cumplirse), vuelven a su sitio.
 *
 *   GP.barras.poner(o) → { alDia(), mostrar(lado, ms), ocultar(lado), texto(lado, t), estado(), quitar() }
 *       o.arriba     [elementos] que forman la barra de arriba, en su orden
 *       o.abajo      [elementos] que forman la de abajo
 *       o.raiz       dónde van las clases y las asas (por defecto, document.body)
 *       o.cuando(lado)   → true si ahora se deben recoger («arriba» o «abajo»). Se vuelve a preguntar con `alDia()` y al cambiar el tamaño
 *       o.ocupado(lado)  → true si ahora no se deben ir solas (un menú abierto)
 *       o.borde      px del borde en los que el ratón las saca (6). 0: solo con el asa
 *       o.ms         lo que tardan en irse al apartarse (700)
 *       o.gracia     lo que se quedan a la vista al recogerse, para que se vea dónde van (1600)
 *       o.textos     { arriba: { mostrar, ocultar }, abajo: { mostrar, ocultar } } — el nombre accesible de cada asa
 *       o.alCambiar(lado, recogida)   al recogerse o volver a su sitio (para volver a medir lo principal)
 *
 * QUÉ PONE Y QUÉ HACE LA WEB. En la raíz: `gpba-arriba` / `gpba-abajo` (recogida) y `gpba-ve-arriba` / `gpba-ve-abajo` (a la vista, encima).
 * En cada elemento recogido, la clase `gpba-fija`. La web pone los colores: el fondo de `.gpba-fija` y las variables `--gpba-fondo`,
 * `--gpba-tinta`, `--gpba-linea` (el asa) y `--gpba-capa` (el z-index, 60). Sin textos ni colores de ningún mod.
 * Cada web la copia en su build y NO se edita allí: aquí. Pruebas: tests/sdk/barras.test.ts.
 */
(function () {
  "use strict";
  var LADOS = ["arriba", "abajo"];
  var CSS = ".gpba-fija{position:fixed!important;left:0!important;right:0!important;width:auto!important;margin:0!important;z-index:var(--gpba-capa,60)!important;box-sizing:border-box;transition:transform .26s cubic-bezier(.2,.8,.2,1),visibility 0s}" +
    ".gpba-fija.gpba-de-arriba{top:var(--gpba-y,0px)!important;bottom:auto!important}.gpba-fija.gpba-de-abajo{bottom:var(--gpba-y,0px)!important;top:auto!important}" +
    ".gpba-fija.gpba-ida{visibility:hidden;pointer-events:none;transition:transform .26s cubic-bezier(.4,0,.8,.4),visibility 0s .26s}" +
    ".gpba-fija.gpba-ida.gpba-de-arriba{transform:translateY(calc(-1 * var(--gpba-alto,100px) - 8px))}.gpba-fija.gpba-ida.gpba-de-abajo{transform:translateY(calc(var(--gpba-alto,100px) + 8px))}" +
    // el asa: se ve poco y se toca bien (el botón mide 44 px de alto o más; lo pintado, 20)
    ".gpba-asa{position:fixed;left:50%;z-index:calc(var(--gpba-capa,60) + 1);display:flex;justify-content:center;min-width:96px;height:44px;margin:0;padding:0;border:0;background:none;transform:translateX(-50%);cursor:pointer;-webkit-tap-highlight-color:transparent;pointer-events:none;transition:top .26s cubic-bezier(.2,.8,.2,1),bottom .26s cubic-bezier(.2,.8,.2,1)}" +
    ".gpba-asa[hidden]{display:none}.gpba-asa-arriba{top:var(--gpba-asa-y,0px);align-items:flex-start}.gpba-asa-abajo{bottom:var(--gpba-asa-y,0px);align-items:flex-end}" +
    ".gpba-asa>span{pointer-events:auto;display:inline-flex;align-items:center;gap:8px;min-width:64px;height:20px;padding:0 12px;justify-content:center;box-sizing:border-box;background:var(--gpba-fondo,rgba(18,18,22,.82));color:var(--gpba-tinta,#fff);border:1px solid var(--gpba-linea,rgba(255,255,255,.28));font:700 12px/1 system-ui,sans-serif;white-space:nowrap;opacity:.62;transition:opacity .15s,height .15s}" +
    ".gpba-asa-arriba>span{border-top:0;border-radius:0 0 10px 10px}.gpba-asa-abajo>span{border-bottom:0;border-radius:10px 10px 0 0}" +
    ".gpba-asa:hover>span,.gpba-asa:focus-visible>span,.gpba-ve>span{opacity:1;height:26px}.gpba-asa:focus-visible{outline:none}.gpba-asa:focus-visible>span{outline:2px solid currentColor;outline-offset:2px}" +
    ".gpba-asa i{width:7px;height:7px;flex:none;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-2px) rotate(45deg)}.gpba-asa-abajo i,.gpba-asa-arriba.gpba-ve i{transform:translateY(2px) rotate(225deg)}.gpba-asa-abajo.gpba-ve i{transform:translateY(-2px) rotate(45deg)}" +
    ".gpba-asa b{font:inherit}.gpba-asa b:empty{display:none}" +
    "@media (pointer:coarse){.gpba-asa{pointer-events:auto}.gpba-asa>span{height:24px;opacity:.8}}" +
    "@media (prefers-reduced-motion:reduce){.gpba-fija,.gpba-asa{transition:none!important}}@media print{.gpba-asa{display:none}}";

  function ponerCss() {
    if (document.getElementById("gpba-css")) return;
    var s = document.createElement("style"); s.id = "gpba-css"; s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function poner(o) {
    o = o || {};
    var raiz = o.raiz || document.body, T = o.textos || {}, oyentes = [], L = {}, vivo = true;
    var MS = o.ms == null ? 700 : o.ms, GRACIA = o.gracia == null ? 1600 : o.gracia, BORDE = o.borde == null ? 6 : o.borde, ESPERA = 110;
    LADOS.forEach(function (l) {
      var els = (o[l] || []).filter(Boolean);
      if (els.length) L[l] = { els: els, recogida: false, vista: false, t: 0, e: 0, asa: null, alto: 0, texto: "" };
    });
    if (!L.arriba && !L.abajo) return null;
    ponerCss();

    var teclas = false;   // lo último que ha usado: el teclado (true) o el ratón
    function on(el, tipo, f, op) { el.addEventListener(tipo, f, op); oyentes.push([el, tipo, f, op]); }
    function cada(f) { LADOS.forEach(function (l) { if (L[l]) f(l, L[l]); }); }
    function dentro(l, n) { return L[l].els.some(function (e) { return e.contains(n); }); }
    function nombrar(l) {
      var a = L[l], t = T[l] || {}, txt = a.vista ? (t.ocultar || "Ocultar la barra") : (t.mostrar || "Mostrar la barra");
      a.asa.setAttribute("aria-expanded", String(a.vista)); a.asa.setAttribute("aria-label", txt + (a.texto ? " · " + a.texto : "")); a.asa.title = txt;
    }
    /** Dónde va cada elemento: uno tras otro desde el borde. */
    function medir(l) {
      var a = L[l], y = 0, lista = l === "arriba" ? a.els : a.els.slice().reverse();
      lista.forEach(function (e) { e.style.setProperty("--gpba-y", y + "px"); y += e.offsetHeight || 0; });
      a.alto = y;
      a.els.forEach(function (e) { e.style.setProperty("--gpba-alto", y + "px"); });
      a.asa.style.setProperty("--gpba-asa-y", (a.vista ? y : 0) + "px");
    }
    function pintar(l) {
      var a = L[l];
      a.els.forEach(function (e) {
        e.classList.toggle("gpba-fija", a.recogida); e.classList.toggle("gpba-de-" + l, a.recogida);
        e.classList.toggle("gpba-ida", a.recogida && !a.vista);
      });
      raiz.classList.toggle("gpba-" + l, a.recogida); raiz.classList.toggle("gpba-ve-" + l, a.recogida && a.vista);
      a.asa.hidden = !a.recogida; a.asa.classList.toggle("gpba-ve", a.vista);
      if (a.recogida) medir(l);
      nombrar(l);
    }
    function ocupado(l) {
      if (o.ocupado && o.ocupado(l)) return true;
      var n = document.activeElement;   // con el foco del teclado dentro (o escribiendo), no se va; tras un clic, sí
      if (!n || !dentro(l, n)) return false;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(n.tagName)) return true;
      if (!teclas) return false;   // (cerró un menú con Esc y el foco volvió al botón, pero ya va con el ratón)
      try { return n.matches(":focus-visible"); } catch (e) { return false; }
    }
    function ver(l, si) {
      var a = L[l]; if (!a || !a.recogida) return;
      clearTimeout(a.t); a.t = 0;
      if (a.e) { clearTimeout(a.e); a.e = 0; }
      if (a.vista === !!si) return;
      a.vista = !!si; pintar(l);
    }
    function irse(l, ms) {
      var a = L[l]; if (!a || !a.vista || a.t) return;
      a.t = setTimeout(function () { a.t = 0; if (!vivo || !a.vista) return; if (ocupado(l)) irse(l, 500); else ver(l, false); }, ms);
    }
    function quedarse(l) { var a = L[l]; if (a.t) { clearTimeout(a.t); a.t = 0; } }

    /** En cada paso (y al cambiar de tamaño): ¿se recogen? */
    function alDia() {
      cada(function (l, a) {
        var si = !!(o.cuando && o.cuando(l));
        if (si === a.recogida) return;
        clearTimeout(a.t); a.t = 0;
        a.recogida = si; a.vista = si && GRACIA > 0; pintar(l);
        if (a.vista) irse(l, GRACIA);
        if (o.alCambiar) o.alCambiar(l, si);
      });
    }

    cada(function (l, a) {
      var b = document.createElement("button"); b.type = "button"; b.className = "gpba-asa gpba-asa-" + l; b.hidden = true;
      var s = document.createElement("span"), i = document.createElement("i"), t = document.createElement("b");
      i.setAttribute("aria-hidden", "true"); s.appendChild(t); s.appendChild(i); b.appendChild(s); raiz.appendChild(b);
      a.asa = b; a.letrero = t;
      on(b, "click", function () { ver(l, !a.vista); });
      on(b, "keydown", function (e) { if (e.key === " " || e.key === "Enter") e.stopPropagation(); });   // (que la página no lo tome por «siguiente»)
      a.els.forEach(function (e) {
        on(e, "focusin", function () { ver(l, true); });
        on(e, "pointerleave", function (v) {
          if (v.pointerType === "touch") return;
          var d = l === "arriba" ? v.clientY : window.innerHeight - 1 - v.clientY;
          if (d >= 0 && d <= a.alto + 26) return;   // (al deslizarse, la propia barra pasa por debajo de un ratón quieto: no se ha ido)
          irse(l, MS);
        });   // (hacia fuera de la ventana, o hacia un marco que se queda con el ratón)
      });
      nombrar(l);
    });
    on(document, "pointermove", function (e) {
      if (e.pointerType === "touch") return;
      if (e.movementX || e.movementY || e.movementX == null) teclas = false;
      var alto = window.innerHeight;
      cada(function (l, a) {
        if (!a.recogida) return;
        var d = l === "arriba" ? e.clientY : alto - 1 - e.clientY;   // lo lejos que está del borde
        if (!a.vista) {   // hay que pararse un momento en el borde: quien va a las pestañas del navegador pasa de largo
          var en = BORDE > 0 && d >= 0 && d < BORDE && !e.buttons;
          if (en && !a.e) a.e = setTimeout(function () { a.e = 0; if (vivo) ver(l, true); }, ESPERA);
          else if (!en && a.e) { clearTimeout(a.e); a.e = 0; }
          return;
        }
        if (d <= a.alto + 26 || dentro(l, e.target)) quedarse(l); else irse(l, MS);
      });
    });
    on(document.documentElement, "pointerleave", function () { cada(function (l, a) { if (a.e) { clearTimeout(a.e); a.e = 0; } irse(l, MS); }); });
    on(document, "pointerdown", function (e) {   // tocar o pulsar fuera: se van (y lo pulsado se pulsa)
      cada(function (l, a) { if (a.vista && !dentro(l, e.target) && !a.asa.contains(e.target) && !ocupado(l)) ver(l, false); });
    }, true);
    on(document, "keydown", function (e) { teclas = true; if (e.key === "Escape") cada(function (l, a) { if (a.vista && !(o.ocupado && o.ocupado(l))) ver(l, false); }); });
    var alTam = function () { alDia(); cada(function (l, a) { if (a.recogida) medir(l); }); };
    if (window.addEventListener) { window.addEventListener("resize", alTam); }
    var RO = window.ResizeObserver ? new window.ResizeObserver(function () { cada(function (l, a) { if (a.recogida) medir(l); }); }) : null;
    if (RO) cada(function (l, a) { a.els.forEach(function (e) { RO.observe(e); }); });
    alDia();

    return {
      alDia: alDia,
      mostrar: function (l, ms) { ver(l || "arriba", true); irse(l || "arriba", ms == null ? 4000 : ms); },
      ocultar: function (l) { cada(function (x) { if (!l || l === x) ver(x, false); }); },
      texto: function (l, t) { var a = L[l]; t = t == null ? "" : String(t); if (a && a.texto !== t) { a.texto = t; a.letrero.textContent = t; nombrar(l); } },
      estado: function () { var r = {}; cada(function (l, a) { r[l] = { recogida: a.recogida, vista: !a.recogida || a.vista }; }); return r; },
      quitar: function () {
        vivo = false; if (RO) RO.disconnect(); if (window.removeEventListener) window.removeEventListener("resize", alTam);
        oyentes.forEach(function (x) { x[0].removeEventListener(x[1], x[2], x[3]); });
        cada(function (l, a) {
          clearTimeout(a.t); a.recogida = a.vista = false; pintar(l); a.asa.remove();
          a.els.forEach(function (e) { e.style.removeProperty("--gpba-y"); e.style.removeProperty("--gpba-alto"); });
        });
      }
    };
  }

  window.GP = window.GP || {};
  window.GP.barras = { poner: poner };
})();
