/**
 * CAPTURAS EN UN MENSAJE (22-dic-2026) · pieza del motor.
 *
 * Norberto (30-sep): «en las dudas o reporte de errores haz que se puedan adjuntar imágenes de forma sencilla, eso te ayudará a
 * resolver problemas». Se podía al escribir, pero no al CONTESTAR: quien respondía «sigue sin ir» no podía enseñar qué veía. Esta
 * pieza es el selector que se pone debajo de cualquier caja de texto: un botón (en el móvil, la galería), arrastrar o Ctrl+V.
 * Misma forma que `CAMINO_IMAGEN.adjuntos()` de DPG, para que `avisoRespuestas.js` valga con las dos.
 *
 *   var A = GP.capturas.selector({ comprimir, max?, clases?, textos? });
 *     comprimir(fichero) → promesa del blob que se sube (o de { grande, vista }).  max: 3 (las reglas no dejan más).
 *     clases: { fila, boton, lista, m, quita } → las clases de la piel de la web (se suman a las gpcap-…).
 *   A.html() → la fila y sus miniaturas · A.montar(raiz, textarea?, estadoEl?) · A.cuantos() · A.vaciar()
 *   A.subir(fn) → promesa de [direcciones]; fn(blob) → promesa de su dirección. Si algo falla y se reintenta, lo ya subido no se repite.
 *   GP.capturas.ver(urls) → html de las capturas de un mensaje enviado (solo las de nuestro almacén), que se abren en grande.
 *
 * Se copia en el build de cada web y NO se edita allí: aquí. Prueba: tests/sdk/capturas.test.ts.
 */
(function () {
  if (typeof window === "undefined") return;
  window.GP = window.GP || {};
  if (window.GP.capturas) return;

  var ALMACEN = /^https:\/\/firebasestorage\.googleapis\.com\//;
  var TEXTOS = {
    boton: "Añadir una captura", pista: "o pégala con Ctrl+V", soloImagenes: "Solo imágenes: una captura o una foto.",
    tope: function (n) { return "Como mucho " + n + " capturas por mensaje."; },
    subiendo: function (i, n) { return n > 1 ? "Subiendo la captura " + i + " de " + n + "…" : "Subiendo la captura…"; },
    noSube: "no se ha podido subir la captura", noLee: "No he podido leer esa imagen.",
  };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function imagenes(fs) { return Array.prototype.filter.call(fs || [], function (f) { return /^image\//.test((f && f.type) || ""); }); }
  function css() {
    if (document.getElementById("gpcap-css")) return;
    var s = document.createElement("style"); s.id = "gpcap-css";
    s.textContent =
      ".gpcap-fila{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:8px 0 0}" +
      ".gpcap-boton{position:relative;display:inline-flex;align-items:center;gap:6px;min-height:40px;cursor:pointer}" +
      ".gpcap-boton[hidden]{display:none}" +
      // el campo no se esconde del todo: así se llega con el tabulador y se abre con la barra espaciadora
      ".gpcap-boton input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:0}" +
      ".gpcap-boton:focus-within{outline:2px solid currentColor;outline-offset:2px}" +
      ".gpcap-pista{font-size:.8rem;opacity:.8}@media (pointer:coarse){.gpcap-pista{display:none}}" +
      ".gpcap-lista{display:flex;flex-wrap:wrap;gap:8px}.gpcap-lista:empty{display:none}.gpcap-lista:not(:empty){margin-top:8px}" +
      ".gpcap-m{position:relative;display:inline-block}.gpcap-m img{display:block;width:88px;height:64px;object-fit:cover;border-radius:8px}" +
      ".gpcap-quita{position:absolute;top:-6px;right:-6px;width:40px;height:40px;padding:0;border:0;background:none;cursor:pointer;display:grid;place-items:start end}" +
      ".gpcap-quita span{display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:#000;color:#fff;font-size:1rem;line-height:1}" +
      ".gpcap-encima{outline:2px dashed currentColor;outline-offset:3px}" +
      ".gpcap-ver{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}.gpcap-ver img{display:block;width:120px;height:84px;object-fit:cover;border-radius:8px}";
    document.head.appendChild(s);
  }

  function selector(o) {
    o = o || {};
    var T = {}; Object.keys(TEXTOS).forEach(function (k) { T[k] = (o.textos && o.textos[k] != null) ? o.textos[k] : TEXTOS[k]; });
    var max = Math.min(3, o.max || 3), L = [], raiz = null, est = null, C = {};
    ["fila", "boton", "lista", "m", "quita"].forEach(function (p) { C[p] = "gpcap-" + p + (o.clases && o.clases[p] ? " " + o.clases[p] : ""); });
    var comprimir = o.comprimir || function (f) { return Promise.resolve(f); };
    function aviso(t) { if (est) est.textContent = t; }
    function vista(b) { try { return URL.createObjectURL(b); } catch (e) { return ""; } }
    function soltar(a) { try { if (a && a.vista) URL.revokeObjectURL(a.vista); } catch (e) {} }
    function pintar() {
      var c = raiz && raiz.querySelector("[data-cap-lista]"), b = raiz && raiz.querySelector("[data-cap-boton]");
      if (!c) return;
      c.innerHTML = L.map(function (a, i) {
        return '<span class="' + C.m + '"><img src="' + esc(a.vista) + '" alt="Captura ' + (i + 1) + '"><button type="button" class="' + C.quita + '" data-cap-quita="' + i +
          '" aria-label="Quitar la captura ' + (i + 1) + '"><span aria-hidden="true">&times;</span></button></span>';
      }).join("");
      Array.prototype.forEach.call(c.querySelectorAll("[data-cap-quita]"), function (x) {
        x.addEventListener("click", function () { soltar(L.splice(Number(x.getAttribute("data-cap-quita")), 1)[0]); aviso(""); pintar(); });
      });
      if (b) b.hidden = L.length >= max;
    }
    function anadir(files) {
      var fs = imagenes(files), van = fs.slice(0, Math.max(0, max - L.length));
      if (!fs.length) { if (files && files.length) aviso(T.soloImagenes); return Promise.resolve(); }
      aviso(fs.length > van.length ? T.tope(max) : "");
      return van.reduce(function (p, f) {   // de una en una: quedan en el orden en que se eligieron
        return p.then(function () { return comprimir(f); }).then(function (x) {
          var b = (x && x.grande) || x;
          if (L.length < max) { L.push({ blob: b, vista: (x && x.vista) || vista(b) }); pintar(); }
        }, function (e) { aviso((e && e.message) || T.noLee); });
      }, Promise.resolve());
    }
    return {
      html: function () {
        css();
        return '<div class="' + C.lista + '" data-cap-lista></div><div class="' + C.fila + '"><label class="' + C.boton + '" data-cap-boton>' +
          '<input type="file" accept="image/*" multiple data-cap-archivo aria-label="' + esc(T.boton) + '">' + (o.icono || "") + '<span>' + esc(T.boton) + '</span></label>' +
          '<span class="gpcap-pista">' + esc(T.pista) + '</span></div>';
      },
      montar: function (r, texto, estadoEl) {
        css(); raiz = r; est = estadoEl || null;
        var fi = r.querySelector("[data-cap-archivo]");
        if (fi) fi.addEventListener("change", function () { anadir(fi.files); try { fi.value = ""; } catch (e) {} });
        if (texto) texto.addEventListener("paste", function (e) {
          var fs = imagenes(e.clipboardData && e.clipboardData.files);
          if (fs.length) { e.preventDefault(); anadir(fs); }   // (pegar texto sigue igual)
        });
        var hay = function (e) { return e.dataTransfer && Array.prototype.indexOf.call(e.dataTransfer.types || [], "Files") >= 0; };
        r.addEventListener("dragover", function (e) { if (hay(e)) { e.preventDefault(); r.classList.add("gpcap-encima"); } });
        r.addEventListener("dragleave", function () { r.classList.remove("gpcap-encima"); });
        r.addEventListener("drop", function (e) { if (!hay(e)) return; e.preventDefault(); r.classList.remove("gpcap-encima"); anadir(e.dataTransfer.files); });
        pintar();
      },
      anadir: anadir,
      subir: function (fn) {
        var n = L.length;
        return L.slice().reduce(function (p, a, i) {
          return p.then(function (urls) {
            if (a.url) return urls.concat([a.url]);
            aviso(T.subiendo(i + 1, n));
            return Promise.resolve(fn(a.blob)).then(function (u) { a.url = u; return urls.concat([u]); }, function () { throw new Error(T.noSube); });
          });
        }, Promise.resolve([]));
      },
      cuantos: function () { return L.length; },
      vaciar: function () { L.forEach(soltar); L = []; pintar(); },
    };
  }

  function ver(urls) {
    var ok = (urls || []).filter(function (u) { return typeof u === "string" && ALMACEN.test(u); }).slice(0, 3);
    if (!ok.length) return "";
    css();
    return '<div class="gpcap-ver">' + ok.map(function (u, i) {
      return '<a href="' + esc(u) + '" target="_blank" rel="noopener"><img src="' + esc(u) + '" alt="Captura ' + (i + 1) + '" loading="lazy"></a>';
    }).join("") + "</div>";
  }

  window.GP.capturas = { selector: selector, ver: ver, TEXTOS: TEXTOS };
})();
