/**
 * GAMIFICAPRO · EL PANEL LATERAL QUE SE ESCONDE SOLO (23-dic-2026) — pieza del motor para cualquier mod.
 *
 * Norberto, sobre las clases en directo de DPG: «La barra lateral para responder e interactuar podría ocultarse automáticamente cuando
 * no se necesite para responder o jugar algún juego y salir automáticamente cuando haya que responder una pregunta. Así podemos
 * aprovechar más el espacio y que se vea más grande la presentación. También quiero que los estudiantes, incluso el docente, pueda con
 * una pestaña ocultarla o desocultarla […] que se desplace hacia la derecha para cerrar y hacia la izquierda para mostrarse.»
 *
 * Un panel a la derecha de lo principal y su pestaña. La web dice en cada paso si el panel HACE FALTA (`necesita`) y la pieza decide:
 *   - Llega algo que pide el panel: sale solo, aunque se hubiera cerrado a mano antes. Si se cierra a mano en esa misma cosa, no insiste.
 *   - Deja de hacer falta: se esconde solo, salvo que la persona esté escribiendo en él (o lo diga `o.ocupado`): entonces espera.
 *   - Abierto o cerrado a mano, se queda así hasta que cambie lo que se necesita.
 *   - La pestaña: clic, Intro o espacio; ← abre y → cierra; y se arrastra con el ratón o el dedo (izquierda abre, derecha cierra).
 *   - No se destruye ni se repinta nada: lo escrito en el panel sigue ahí. Cerrado, lleva `hidden` (ni foco ni lector de pantalla).
 *
 *   GP.lateral.poner(o) → { necesita(si, clave), abrir(), cerrar(), alternar(), aviso(texto), estado(), quitar() }
 *       o.panel      elemento: el panel
 *       o.pestana    elemento <button>: la pestaña (la pinta la web; el aviso va en su [data-gplt-aviso], si lo tiene)
 *       o.raiz       dónde van la variable y las clases (por defecto, document.body)
 *       o.asas       otros elementos por los que también se puede arrastrar para cerrarlo (la cabecera del panel)
 *       o.abierto    cómo empieza (por defecto, cerrado)
 *       o.auto       true (por defecto): sale y se esconde solo. «si-lo-abre»: solo desde que la persona lo abre a mano y hasta que lo
 *                    cierra a mano (para quien presenta: que no le encoja la pantalla sin haberlo pedido)
 *       o.cuando     media query en la que se puede plegar. Fuera de ella, `o.fuera`: «abierto» (siempre a la vista, p. ej. en un móvil
 *                    en vertical, donde el panel ES la página) o «igual» (se queda como esté; por defecto)
 *       o.ocupado()  → true si ahora no se debe esconder solo (por defecto, si el foco está en un campo del panel)
 *       o.textos     { abrir, cerrar } para el `title` y el nombre accesible de la pestaña (neutros por defecto)
 *       o.ms         lo que dura el deslizamiento (320; 0 con «reducir movimiento»)
 *       o.alCambiar(abierto, motivo)   al empezar a moverse; motivo: «auto», «mano», «pantalla»
 *       o.alAcabar(abierto)            cuando ya está en su sitio (para volver a medir lo de al lado)
 *
 * QUÉ PONE Y QUÉ HACE LA WEB. La pieza pone en la raíz `--gplt-p` (0 cerrado … 1 abierto; mientras se arrastra, lo de en medio),
 * `--gplt-ancho` (px del panel) y las clases `gplt-abierto` / `gplt-cerrado` / `gplt-arrastra`. La web dice cómo se esconde:
 *   al lado (lo principal crece):   margin-right: calc((1 - var(--gplt-p)) * -1 * (var(--gplt-ancho) + <hueco>))
 *   encima, como un cajón:          transform: translateX(calc((1 - var(--gplt-p)) * 105%))
 * y la transición (`transition: margin-right .32s, transform .32s`), que la pieza quita mientras se arrastra.
 * Sin textos de ningún mod ni colores. Cada web la copia en su build y NO se edita allí: aquí. Pruebas: tests/sdk/lateral.test.ts.
 */
(function () {
  "use strict";
  var CSS = ".gplt-arrastra .gplt-panel,.gplt-arrastra .gplt-pestana,.gplt-ya .gplt-panel,.gplt-ya .gplt-pestana{transition:none!important}" +
    ".gplt-pestana{touch-action:pan-y;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent}" +
    ".gplt-arrastra,.gplt-arrastra *{cursor:ew-resize!important;user-select:none!important;-webkit-user-select:none!important}" +
    ".gplt-arrastra iframe{pointer-events:none!important}";
  var UMBRAL = 6, SUELTA = 36;   // px: desde cuándo es un arrastre, y cuánto hay que arrastrar para que cambie

  function ponerCss() {
    if (document.getElementById("gplt-css")) return;
    var s = document.createElement("style"); s.id = "gplt-css"; s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }
  function mq(q) { return q && window.matchMedia ? window.matchMedia(q) : null; }
  function oir(m, f, si) {
    if (!m) return;
    if (m.addEventListener) m[si ? "addEventListener" : "removeEventListener"]("change", f);
    else if (m.addListener) m[si ? "addListener" : "removeListener"](f);
  }

  function poner(o) {
    o = o || {};
    var panel = o.panel, pest = o.pestana, raiz = o.raiz || document.body, T = o.textos || {};
    if (!panel || !pest) return null;
    if (panel._gplt) return panel._gplt;
    ponerCss();
    var M = mq(o.cuando), QUIETO = mq("(prefers-reduced-motion: reduce)");
    var S = { abierto: !!o.abierto, armado: o.auto !== "si-lo-abre", si: null, clave: null, mano: false, espera: false, aviso: "", t: 0 };
    var oyentes = [];

    function on(el, tipo, f, op) { el.addEventListener(tipo, f, op); oyentes.push([el, tipo, f, op]); }
    function plegable() { return !M || !!M.matches; }
    function visto() { return S.abierto || (!plegable() && o.fuera === "abierto"); }
    function p(v) { raiz.style.setProperty("--gplt-p", String(v)); }
    function medir() { var w = panel.offsetWidth; if (w) raiz.style.setProperty("--gplt-ancho", w + "px"); return w || 320; }
    function ocupado() {
      if (o.ocupado && o.ocupado()) return true;
      var a = document.activeElement;
      return !!(a && a !== panel && panel.contains(a) && (/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) || a.isContentEditable));
    }
    function nombrar() {
      var v = visto(), txt = v ? (T.cerrar || "Ocultar el panel") : (T.abrir || "Mostrar el panel");
      pest.setAttribute("aria-expanded", String(v)); pest.title = txt;
      pest.setAttribute("aria-label", txt + (!v && S.aviso ? " · " + S.aviso : ""));
      var h = pest.querySelector && pest.querySelector("[data-gplt-aviso]");
      if (h) { h.textContent = v ? "" : S.aviso; h.hidden = v || !S.aviso; }
    }
    function clases() {
      var v = visto();
      raiz.classList.toggle("gplt-abierto", v); raiz.classList.toggle("gplt-cerrado", !v);
      nombrar();
    }
    /** Lo deja como diga `visto()`. `ya`: sin deslizarse (al empezar, al cambiar de pantalla). */
    function colocar(ya) {
      var v = visto(), ms = ya || (QUIETO && QUIETO.matches) ? 0 : (o.ms == null ? 320 : o.ms);
      clearTimeout(S.t);
      if (!ms) raiz.classList.add("gplt-ya");
      if (v && panel.hidden) { panel.hidden = false; medir(); void panel.offsetWidth; }   // (medido y colocado fuera antes de deslizarse)
      else if (!v) medir();
      if (!v && panel.contains(document.activeElement) && pest.focus) pest.focus();        // el foco no se queda dentro de lo escondido
      clases(); p(v ? 1 : 0);
      var fin = function () {
        if (!visto()) panel.hidden = true;
        raiz.classList.remove("gplt-ya");
        if (o.alAcabar) o.alAcabar(visto());
      };
      if (ms) S.t = setTimeout(fin, ms + 40); else { void panel.offsetWidth; fin(); }
    }
    function cambiar(si, motivo) {
      S.espera = false;
      if (S.abierto === !!si) return;
      S.abierto = !!si; colocar(false);
      if (o.alCambiar) o.alCambiar(S.abierto, motivo);
    }
    function aMano(si) { S.mano = true; if (o.auto === "si-lo-abre") S.armado = !!si; cambiar(si, "mano"); }
    function esconderSolo() { if (ocupado()) S.espera = true; else cambiar(false, "auto"); }

    /** En cada paso: ¿hace falta el panel? `clave`: de qué cosa se trata (otra pregunta seguida vuelve a sacarlo). */
    function necesita(si, clave) {
      si = !!si; clave = si ? (clave == null ? "" : String(clave)) : null;
      var primera = S.si === null, nuevo = primera || si !== S.si || clave !== S.clave;
      S.si = si; S.clave = clave;
      if (!nuevo) { if (!si && S.espera) esconderSolo(); return; }
      if (primera && S.armado && S.abierto !== si) { S.abierto = si; colocar(true); if (o.alCambiar) o.alCambiar(si, "auto"); return; }
      S.mano = false; S.espera = false;
      if (!S.armado) return;
      if (si) cambiar(true, "auto"); else esconderSolo();
    }

    // ── la pestaña: clic, teclas y arrastre ──
    var A = null, saltaClic = false;
    on(pest, "click", function (e) { if (saltaClic) { saltaClic = false; e.preventDefault(); return; } aMano(!S.abierto); });
    on(pest, "keydown", function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") { e.preventDefault(); e.stopPropagation(); aMano(e.key === "ArrowLeft"); }
      else if (e.key === " " || e.key === "Enter") e.stopPropagation();   // (el botón ya responde; que la página no lo tome por suyo)
    });
    function bajar(e) {
      if (e.button || !plegable() || A) return;
      if (e.currentTarget !== pest && !S.abierto) return;
      saltaClic = false;
      A = { id: e.pointerId, x: e.clientX, y: e.clientY, de: S.abierto ? 1 : 0, el: e.currentTarget, va: false, w: 0 };
    }
    function mover(e) {
      if (!A || e.pointerId !== A.id) return;
      var dx = e.clientX - A.x;
      if (!A.va) {
        if (Math.abs(dx) < UMBRAL || Math.abs(dx) < Math.abs(e.clientY - A.y)) return;
        A.va = true; clearTimeout(S.t);
        raiz.classList.add("gplt-arrastra"); panel.hidden = false; A.w = medir();
        try { A.el.setPointerCapture(A.id); } catch (err) {}
      }
      e.preventDefault();
      p(Math.max(0, Math.min(1, A.de - dx / A.w)));
    }
    function soltar(e) {
      if (!A || e.pointerId !== A.id) return;
      var a = A, dx = e.clientX - a.x; A = null;
      if (!a.va) return;
      raiz.classList.remove("gplt-arrastra");
      saltaClic = a.el === pest; setTimeout(function () { saltaClic = false; }, 60);
      var si = e.type !== "pointercancel" && Math.abs(dx) >= SUELTA ? dx < 0 : S.abierto;
      if (si !== S.abierto) aMano(si); else colocar(false);   // (no llegó: vuelve a su sitio)
    }
    [pest].concat(o.asas || []).forEach(function (el) {
      if (!el) return;
      on(el, "pointerdown", bajar);
      on(el, "dragstart", function (e) { e.preventDefault(); });   // (un icono dentro: que el navegador no lo arrastre como imagen)
    });
    // en el documento, no en la pestaña: con un tirón rápido el ratón ya está fuera de ella (mide unos 34 px) antes de pasar el umbral
    on(document, "pointermove", mover); on(document, "pointerup", soltar); on(document, "pointercancel", soltar);
    // se quedó abierto porque se estaba escribiendo: al dejar el campo, se esconde
    on(panel, "focusout", function () { if (S.espera) setTimeout(function () { if (S.espera) esconderSolo(); }, 400); });
    function alGirar() { colocar(true); if (o.alCambiar) o.alCambiar(visto(), "pantalla"); }
    oir(M, alGirar, true);

    panel.classList.add("gplt-panel"); pest.classList.add("gplt-pestana");
    if (panel.id && !pest.getAttribute("aria-controls")) pest.setAttribute("aria-controls", panel.id);
    colocar(true);

    var api = {
      necesita: necesita,
      abrir: function () { aMano(true); }, cerrar: function () { aMano(false); }, alternar: function () { aMano(!S.abierto); },
      aviso: function (t) { t = t == null ? "" : String(t); if (t !== S.aviso) { S.aviso = t; nombrar(); } },
      estado: function () { return { abierto: visto(), necesita: !!S.si, aMano: S.mano, plegable: plegable() }; },
      quitar: function () {
        clearTimeout(S.t); oir(M, alGirar, false);
        oyentes.forEach(function (x) { x[0].removeEventListener(x[1], x[2], x[3]); });
        ["gplt-abierto", "gplt-cerrado", "gplt-arrastra", "gplt-ya"].forEach(function (c) { raiz.classList.remove(c); });
        raiz.style.removeProperty("--gplt-p"); raiz.style.removeProperty("--gplt-ancho");
        panel.classList.remove("gplt-panel"); pest.classList.remove("gplt-pestana"); panel.hidden = false; delete panel._gplt;
      }
    };
    panel._gplt = api;
    return api;
  }

  window.GP = window.GP || {};
  window.GP.lateral = { poner: poner };
})();
