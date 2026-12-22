/* 22-dic · TU BITÁCORA (bitacora.html): las páginas del ejemplo son pestañas. Sin JavaScript se ven todas seguidas.
   `bitacora.html#a1` abre esa página: es lo que enlaza cada reto de la Nave (BITACORA_DE_RETO, _bitacora.py). */
(function () {
  "use strict";
  var menu = document.querySelector(".bt-menu"), sitio = document.querySelector(".bt-sitio"); if (!menu) return;
  var botones = [].slice.call(menu.querySelectorAll("button"));
  document.documentElement.classList.add("bt-js");
  function abrir(id, bajar) {
    if (!botones.some(function (b) { return b.id === "t-" + id; })) return false;
    botones.forEach(function (b) {
      var si = b.id === "t-" + id; b.setAttribute("aria-selected", String(si)); b.tabIndex = si ? 0 : -1;
      document.getElementById(b.id.slice(2)).hidden = !si;
    });
    if (bajar) sitio.scrollIntoView({ block: "start" });
    return true;
  }
  botones.forEach(function (b, i) {
    b.addEventListener("click", function () { abrir(b.id.slice(2)); });
    b.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
      e.preventDefault(); var o = botones[(i + d + botones.length) % botones.length]; abrir(o.id.slice(2)); o.focus();
    });
  });
  function deHash() { return abrir(location.hash.slice(1), true); }
  window.addEventListener("hashchange", deHash);
  if (!deHash()) abrir("quien");
})();
