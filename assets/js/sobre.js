/**
 * STARGATE — ABRIR UN SOBRE, CARTA A CARTA.
 *
 * Norberto: «busca una forma visual y atractiva de presentar los 3 cromos ganados, uno detrás de
 * otro. Al hacer clic pasa al siguiente hasta que se ven todos».
 *
 * Tiene razón en lo que no dice: abrir un sobre es EL momento del juego de cartas, y hasta hoy se
 * resolvía con una línea de texto («Te ha tocado: Bran · Sylla · NEBULA»). Lo que engancha de un
 * sobre no es tener las cartas: es no saber cuál viene y darle la vuelta. Así que cada carta sale
 * boca abajo y se descubre con un toque; la rareza se nota ANTES de leer el nombre —por el brillo—,
 * y una legendaria se celebra como tal.
 *
 * Una sola pieza para los tres sitios donde se ganan cartas —el Mercado, el regalo de la llamada y
 * los escondites—, para que el momento se viva igual en los tres.
 *
 *   SG.SOBRE.revelar(cartas, { titulo, alAlbum }) → Promise (se resuelve al cerrar)
 *   SG.SOBRE.capsula(premio, { titulo, nota })    → Promise (2-dic: la cápsula al azar, abajo)
 *   cartas: [{ clave, nombre, rareza, tipo: "cromo"|"heroe", repetida }]  o ids «grupo__cromo_X»
 */
(function () {
  window.SG = window.SG || {};

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function conRepes(t) { return window.SG.conRepes ? window.SG.conRepes(t) : t; }

  var RAREZA = { "común": "comun", "comun": "comun", "rara": "rara", "épica": "epica", "epica": "epica",
                 "legendaria": "legendaria", "LEGENDARIA": "legendaria" };

  /** De «grupo__cromo_P1_bran» (lo que devuelve el servidor) a la ficha que pinta esta pantalla. */
  function normaliza(c) {
    if (c && typeof c === "object" && c.clave) return c;
    var id = typeof c === "string" ? c : String((c && (c.rewardId || c.id)) || "");
    var k = id.split("__").pop();
    var tipo = k.indexOf("heroe_") === 0 ? "heroe" : "cromo";
    var clave = k.replace(/^(cromo|heroe)_/, "");
    var fila = (tipo === "heroe" ? window.SG_HEROES : window.SG_CROMOS) || [];
    var f = fila.filter(function (x) { return x[0] === clave; })[0];
    // SG_CROMOS: [clave, nombre, serie, rareza, peso] · SG_HEROES: [clave, nombre, existencias, rareza]
    return { clave: clave, tipo: tipo, nombre: f ? f[1] : clave, rareza: f ? (tipo === "heroe" ? f[3] : f[3]) : "común" };
  }

  function arte(c) {
    if (c.tipo === "heroe") return "assets/img/heroes/" + c.clave + ".jpg";
    return "assets/img/tarjetas/" + c.clave + "_carta.png" + (window.SG_CARDV || "");
  }

  var capa = null;
  function cerrar(resolver) {
    if (!capa) return;
    capa.classList.add("sb-fuera");
    var c = capa; capa = null;
    document.removeEventListener("keydown", teclas, true);
    setTimeout(function () { if (c.parentNode) c.parentNode.removeChild(c); resolver(); }, 220);
  }
  var teclas = null;

  function enCola(lista, opts, t0) {
    return new Promise(function (res) {
      var t = setInterval(function () {
        if (capa && Date.now() - t0 < 120000) return;
        clearInterval(t);
        if (capa) { try { capa.parentNode.removeChild(capa); } catch (e) {} capa = null; }
        res(revelar(lista, opts));
      }, 300);
    });
  }

  function revelar(lista, opts) {
    opts = opts || {};
    var cartas = (lista || []).map(normaliza).filter(function (c) { return c && c.clave; });
    if (!cartas.length) return Promise.resolve();
    /**
     * 🔴 17-sep · UNA VENTANA NO SE PISA A OTRA. Hasta hoy, un segundo sobre borraba el que estuviera abierto:
     * el recluta se quedaba a medias (las cartas eran suyas, pero no llegaba a verlas). Lo pilló el laboratorio
     * con el regalo del Comandante cayendo encima de un sobre del Mercado. Ahora el segundo ESPERA su turno.
     * El tope de dos minutos es por si algo dejara la ventana colgada: antes que perder el sobre, se pisa.
     */
    if (capa) return enCola(lista, opts, Date.now());
    var quieto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    /**
     * 🔴 25-sep · «VER MI ÁLBUM», EL BOTÓN GORDO. Norberto: «cuando se abren cromos o avatares, que el botón de "Ver mi álbum"
     * sea más llamativo; al pulsar, a Mi botín con la pestaña de Cromos abierta». Va el primero y encendido, también con una
     * sola carta (antes solo salía en el resumen de varias); con héroes dice «Ver mis héroes» y lleva a esa pestaña.
     * `alAlbum(sec)` recibe 'cromos' o 'heroes'.
     */
    var soloHeroes = cartas.every(function (c) { return c.tipo === "heroe"; });
    var botonAlbum = function () {
      return opts.alAlbum ? '<button class="btn primary grande sb-album" type="button"><img class="ico" src="assets/img/iconos/p/' + (soloHeroes ? "escudo" : "estrella") + '.png" alt=""> '
        + (soloHeroes ? "Ver mis héroes" : "Ver mi álbum") + '</button>' : "";
    };
    return new Promise(function (resolver) {
      var i = 0, girada = false;
      var irAlAlbum = function () { cerrar(function () { resolver(); try { opts.alAlbum(soloHeroes ? "heroes" : "cromos"); } catch (e) {} }); };
      capa = document.createElement("div");
      capa.className = "sb-capa";
      capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true");
      capa.setAttribute("aria-label", opts.titulo || "Tu sobre");
      document.body.appendChild(capa);

      function pintarCarta() {
        var c = cartas[i], r = RAREZA[c.rareza] || "comun";
        capa.className = "sb-capa r-" + r;
        girada = false;
        capa.innerHTML =
          '<div class="sb-cab"><div class="sb-titulo">' + esc(opts.titulo || "Tu sobre") + '</div>' +
            '<div class="sb-puntos">' + cartas.map(function (_, j) {
              return '<i class="' + (j < i ? "vista" : j === i ? "ahora" : "") + '"></i>'; }).join("") + '</div></div>' +
          '<div class="sb-escena"><div class="sb-halo" aria-hidden="true"></div>' +
            '<button class="sb-carta' + (c.tipo === "heroe" ? " heroe" : "") + '" type="button" aria-label="Darle la vuelta a la carta ' + (i + 1) + ' de ' + cartas.length + '">' +
              '<span class="sb-cara sb-dorso" aria-hidden="true"><span class="sb-sello">◈</span><span class="sb-marca">STARGATE</span></span>' +
              '<span class="sb-cara sb-frente"><img src="' + esc(arte(c)) + '" alt="' + esc(c.nombre) + '"></span>' +
            '</button></div>' +
          '<div class="sb-info" aria-live="polite"><p class="sb-pista">Toca la carta para darle la vuelta</p></div>' +
          '<div class="sb-pie"><button class="btn primary grande sb-sig" type="button">Darle la vuelta</button>' +
            (cartas.length > 1 ? '<button class="sb-saltar" type="button">Verlas todas</button>' : '') + '</div>';
        capa.querySelector(".sb-carta").onclick = accion;
        capa.querySelector(".sb-sig").onclick = accion;
        var s = capa.querySelector(".sb-saltar"); if (s) s.onclick = resumen;
        capa.querySelector(".sb-sig").focus();
      }

      function girar() {
        var c = cartas[i], r = RAREZA[c.rareza] || "comun";
        girada = true;
        capa.querySelector(".sb-carta").classList.add("girada");
        capa.querySelector(".sb-info").innerHTML =
          '<h3 class="sb-nombre">' + esc(c.nombre) + '</h3>' +
          '<span class="sb-rareza">' + esc(r === "legendaria" ? "LEGENDARIA" : c.rareza || "común") + '</span>' +
          (c.tipo === "heroe"
            // 🔴 13-sep · un héroe repetido se decía como nuevo: pagabas 60 ◈ y nadie te avisaba
            ? (c.repetida ? '<p class="sb-extra"><img class=ico src=assets/img/iconos/p/zoco.png alt> Repetido: con dos héroes repetidos, uno nuevo al azar (en tu vestuario).</p>'
                          : '<p class="sb-extra nueva"><img class=ico src=assets/img/iconos/p/estrella.png alt> Nuevo en tu vestuario</p>')
            // 17-nov · con el número del grupo (3; 5 en los nivelados: SG.conRepes, stargate.js; con 3, el texto de siempre)
            : (c.repetida ? '<p class="sb-extra"><img class=ico src=assets/img/iconos/p/zoco.png alt> ' + (window.SG_REPES ? 'Repetida: véndela en tu álbum o funde ' + (window.SG_REPES.fundir || 5) + ' en una cápsula.' : conRepes('Repetida: con tres repetidas, un sobre nuevo gratis.')) + '</p>'
                          : '<p class="sb-extra nueva"><img class=ico src=assets/img/iconos/p/estrella.png alt> Nueva en tu álbum</p>'));
        capa.querySelector(".sb-sig").textContent = i < cartas.length - 1 ? "Siguiente carta →" : "Ver las " + cartas.length;
        if (cartas.length === 1) {
          var sig = capa.querySelector(".sb-sig");
          sig.textContent = c.tipo === "heroe" ? "Guardarlo" : "Guardarla";
          if (opts.alAlbum) {   // (y el álbum, delante y encendido)
            sig.classList.remove("primary");
            sig.insertAdjacentHTML("beforebegin", botonAlbum());
            var al = capa.querySelector(".sb-album"); if (al) { al.onclick = irAlAlbum; al.focus(); }
          }
        }
        // una legendaria se celebra como tal: chispas doradas y el sonido de subir de nivel
        if (r === "legendaria" || r === "epica") {
          try {
            var b = capa.querySelector(".sb-carta").getBoundingClientRect();
            if (window.SG.FIESTA && SG.FIESTA.chispas) SG.FIESTA.chispas(b.left + b.width / 2, b.top + b.height / 3,
              r === "legendaria" ? ["#ffd166", "#f5b043", "#fff3c4", "#ffffff"] : ["#c79be6", "#8e6bff", "#ffffff"]);
            if (r === "legendaria" && window.SG.FIESTA && SG.FIESTA.sonar) SG.FIESTA.sonar("nivel");
          } catch (e) {}
        }
      }

      function accion() {
        if (!girada) return girar();
        if (i < cartas.length - 1) {
          var carta = capa.querySelector(".sb-carta");
          if (quieto) { i++; return pintarCarta(); }
          carta.classList.add("sale");
          setTimeout(function () { i++; pintarCarta(); }, 260);
          return;
        }
        if (cartas.length === 1) return cerrar(resolver);
        resumen();
      }

      function resumen() {
        capa.className = "sb-capa sb-resumen";
        capa.innerHTML =
          '<div class="sb-cab"><div class="sb-titulo">' + esc(opts.titulo || "Tu sobre") + '</div></div>' +
          '<div class="sb-abanico">' + cartas.map(function (c, j) {
            var r = RAREZA[c.rareza] || "comun";
            return '<figure class="sb-mini r-' + r + '" style="--j:' + j + ';--n:' + cartas.length + '">' +
              '<img src="' + esc(arte(c)) + '" alt=""><figcaption>' + esc(c.nombre) + '</figcaption></figure>'; }).join("") + '</div>' +
          '<p class="sb-guardadas">Guardadas en tu álbum.</p>' +
          '<div class="sb-pie">' + botonAlbum() +
            '<button class="btn grande sb-fin' + (opts.alAlbum ? '' : ' primary') + '" type="button">Seguir</button></div>';
        capa.querySelector(".sb-fin").onclick = function () { cerrar(resolver); };
        var a = capa.querySelector(".sb-album");
        if (a) a.onclick = irAlAlbum;
        (a || capa.querySelector(".sb-fin")).focus();
      }

      teclas = function (e) {
        if (!capa) return;
        if (e.key === "Escape") { e.preventDefault(); if (capa.classList.contains("sb-resumen")) cerrar(resolver); else resumen(); }
      };
      document.addEventListener("keydown", teclas, true);
      pintarCarta();
    });
  }

  /**
   * 2-dic · LA CÁPSULA AL AZAR (GamificaPro functions/modCapsula.js). La da la llamada a filas y fundir repetidas: el servidor ya la ha
   * tirado y cobrado, y aquí se abre con el mismo gesto que una carta (cerrada, se toca, se descubre). Casi siempre son créditos;
   * por eso el brillo de lo que no lo es se nota antes de leerlo: un sobre (azul), uno de raras (violeta), uno épico o una
   * participación del sorteo (dorado).
   *
   *   SG.SOBRE.capsula(premio, { titulo, nota }) → Promise (al cerrar)
   *   premio: { id, texto, creditos, sobre: 'cromo'|'sobre_raro'|…, participacion: n }  (lo que devuelve SG.MOTOR al fichar o fundir)
   */
  var IMG_SOBRE = { cromo: "sobre", sobre_grande: "sobre_grande", sobre_raro: "sobre_raro", sobre_epico: "sobre_epico" };
  function brilloDe(p) {
    if (p.participacion) return "legendaria";
    if (p.sobre === "sobre_epico") return "legendaria";
    if (p.sobre === "sobre_raro" || p.sobre === "sobre_grande") return "epica";
    if (p.sobre) return "rara";
    return "comun";
  }
  function capsula(premio, opts) {
    opts = opts || {};
    var p = premio || {};
    if (!p.id && !p.creditos && !p.sobre && !p.participacion) return Promise.resolve();
    if (capa) {
      var t0 = Date.now();
      return new Promise(function (res) { var t = setInterval(function () {
        if (capa && Date.now() - t0 < 120000) return; clearInterval(t);
        if (capa) { try { capa.parentNode.removeChild(capa); } catch (e) {} capa = null; }
        res(capsula(premio, opts)); }, 300); });
    }
    var r = brilloDe(p), titulo = opts.titulo || "Tu cápsula";
    var queTexto = p.texto || (p.creditos ? p.creditos + " créditos" : "un premio");
    var dentro = p.creditos
      ? '<span class="sb-cap-cifra">+' + p.creditos + ' <i>◈</i></span>'
      : '<img class="sb-cap-img" src="assets/img/canje/' + (p.participacion ? "sorteo" : (IMG_SOBRE[p.sobre] || "sobre")) + '.jpg" alt="">';
    return new Promise(function (resolver) {
      var abierta = false;
      capa = document.createElement("div");
      capa.className = "sb-capa sb-cap r-" + r;
      capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true"); capa.setAttribute("aria-label", titulo);
      document.body.appendChild(capa);
      capa.innerHTML =
        '<div class="sb-cab"><div class="sb-titulo">' + esc(titulo) + '</div>' + (opts.nota ? '<p class="sb-cap-nota">' + esc(opts.nota) + '</p>' : '') + '</div>' +
        '<div class="sb-escena"><div class="sb-halo" aria-hidden="true"></div>' +
          '<button class="sb-capsula" type="button" aria-label="Abrir la cápsula">' +
            '<span class="sb-cap-tapa" aria-hidden="true"><span class="sb-sello">◈</span></span>' +
            '<span class="sb-cap-dentro">' + dentro + '</span></button></div>' +
        '<div class="sb-info" aria-live="polite"><p class="sb-pista">Toca la cápsula para abrirla</p></div>' +
        '<div class="sb-pie"><button class="btn primary grande sb-sig" type="button">Abrirla</button></div>';
      var fin = function () { cerrar(resolver); };
      var abrir = function () {
        if (abierta) return fin();
        abierta = true;
        capa.querySelector(".sb-capsula").classList.add("abierta");
        capa.querySelector(".sb-info").innerHTML = '<h3 class="sb-nombre">' + esc(queTexto.charAt(0).toUpperCase() + queTexto.slice(1)) + '</h3>' +
          (p.sobre ? '<p class="sb-extra nueva">Ahora se abre, carta a carta.</p>'
            : p.participacion ? '<p class="sb-extra nueva">Ya está en tu Nave: una papeleta más para el Gran Sorteo.</p>'
            : '<p class="sb-extra">Sumados a tus créditos.</p>');
        var sig = capa.querySelector(".sb-sig");
        sig.textContent = p.sobre ? "Abrir el sobre" : "Seguir";
        sig.focus();
        if (r === "legendaria" || r === "epica") {
          try {
            var b = capa.querySelector(".sb-capsula").getBoundingClientRect();
            if (window.SG.FIESTA && SG.FIESTA.chispas) SG.FIESTA.chispas(b.left + b.width / 2, b.top + b.height / 3,
              r === "legendaria" ? ["#ffd166", "#f5b043", "#fff3c4", "#ffffff"] : ["#c79be6", "#8e6bff", "#ffffff"]);
            if (r === "legendaria" && window.SG.FIESTA && SG.FIESTA.sonar) SG.FIESTA.sonar("nivel");
          } catch (e) {}
        }
      };
      capa.querySelector(".sb-capsula").onclick = abrir;
      capa.querySelector(".sb-sig").onclick = abrir;
      teclas = function (e) { if (capa && e.key === "Escape") { e.preventDefault(); if (!abierta) abrir(); fin(); } };
      document.addEventListener("keydown", teclas, true);
      capa.querySelector(".sb-sig").focus();
    });
  }

  window.SG.SOBRE = { revelar: revelar, normaliza: normaliza, capsula: capsula };
})();
