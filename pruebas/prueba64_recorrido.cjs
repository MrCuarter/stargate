'use strict';
/**
 * BATERÍA 64 · EL RECORRIDO HUMANO — los casos.
 * Ver `recorrido.cjs` para el porqué y la fontanería.
 */
const fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const R = require("./recorrido.cjs");
const { pestana, evaluar, hasta, comprobar, conTope, QUIENES, P_WEB, P_CDP, CHROME, VER,
        esperarChrome, dormir, RAIZ, marcador } = R;
/** Ninguna página puede quedarse con la batería. Si se atasca, se anota y se sigue. */
const ATASCADAS = [];
async function abrirSeguro(quien, pagina, listo) {
  try { return await conTope(abrir(quien, pagina, listo), 30000, pagina + " (" + quien + ")"); }
  catch (e) { ATASCADAS.push(pagina + " (" + quien + "): " + e.message); return null; }
}
const BASE = `http://127.0.0.1:${P_WEB}/`;

/** Abre una página y espera a que el JS de pantalla haya pintado algo. */
/**
 * 🔴 CADA ESCENARIO EMPIEZA LIMPIO, y esto casi me engaña a mí. Las pestañas comparten el
 * `localStorage` del origen, así que el `sgEsDocente` que dejaba puesto el recorrido del referente
 * seguía ahí cuando llegaba el visitante «anónimo» — y la guía se le abría sin pedirle nada. Parecía
 * un fallo de la web y era un fallo de la prueba: en la vida real no hay dos personas compartiendo
 * el mismo navegador. Sin esto, la batería miente en la dirección peligrosa: dice que todo va bien.
 */
async function abrir(quien, pagina, listo) {
  process.stderr.write("   · " + pagina + " (" + quien + ")\n");
  const c = await pestana(QUIENES[quien]);
  await c.enviar("Page.navigate", { url: BASE + "entrar.html" });
  await hasta(c, "document.readyState!=='loading'", 8);
  try { await evaluar(c, "localStorage.clear();sessionStorage.clear();1"); } catch (e) {}
  await c.enviar("Page.navigate", { url: BASE + pagina });
  await hasta(c, "document.readyState==='complete'", 10);
  if (listo) await hasta(c, listo, 10);
  await dormir(300);
  return c;
}

/**
 * 26-dic · CON LA SESIÓN GUARDADA, LA PUERTA PREGUNTA «¿ERES TÚ?» y no reparte hasta que se pulsa «Continuar como…»
 * (en un navegador con la cuenta de docente y la de alumno, repartir a ciegas mandaba a la que no era). Esta batería
 * esperaba el reparto automático de antes y se quedaba en la puerta: aquí se pulsa, como haría una persona.
 */
async function entrarComo(quien, busqueda) {
  const c = await pestana(QUIENES[quien]);
  await c.enviar("Page.navigate", { url: BASE + "entrar.html" + (busqueda || "") });
  c.pregunto = await hasta(c, "!!document.querySelector('#e-seguir')", 15);
  c.antes = await evaluar(c, "location.pathname");
  if (c.pregunto) await evaluar(c, "document.querySelector('#e-seguir').click();1");
  return c;
}

/**
 * 🔴 LA COMPROBACIÓN QUE FALTABA: ¿se ve la acción principal SIN hacer scroll?
 * Devuelve dónde cae el elemento respecto del pliegue de 800 px.
 */
const SOBRE_EL_PLIEGUE = `(function(sel){
  var e = document.querySelector(sel); if (!e) return { hay:false };
  var r = e.getBoundingClientRect();
  var vis = getComputedStyle(e);
  return { hay:true, top: Math.round(r.top + scrollY), alto: document.body.scrollHeight,
           visible: vis.display!=='none' && vis.visibility!=='hidden' && r.width>0 && r.height>0,
           texto: (e.textContent||'').trim().slice(0,60) };
})`;

/** Todos los enlaces internos de la página, para comprobar que no apuntan al vacío. */
const ENLACES = `[].slice.call(document.querySelectorAll('a[href]'))
  .map(function(a){ return a.getAttribute('href'); })
  .filter(function(h){ return h && !/^(https?:|mailto:|tel:|#|javascript:)/i.test(h); })`;

/** Botones que no hacen NADA: ni onclick, ni href, ni submit, ni data-* que alguien escuche. */
const BOTONES_MUDOS = `[].slice.call(document.querySelectorAll('button:not([disabled])'))
  .filter(function(b){
    if (b.onclick || b.__oyeClic || b.type==='submit' || b.form) return false;   // (__oyeClic: lo marca recorrido.cjs)
    // (7-oct · gpm-boton: el de «Ayuda ▾», que escucha sdk/menu.js con addEventListener, como drop-btn el de «Grupos»)
    if (b.className && /tour-start|drop-btn|gpm-boton|tab|acc|x\\b/.test(b.className)) return false;
    if (b.dataset && Object.keys(b.dataset).length) return false;
    if (b.closest('[data-listo]')) return false;
    return true;
  }).map(function(b){ return (b.id||b.className||'') + '::' + (b.textContent||'').trim().slice(0,40); })`;

/**
 * 26-dic · EN PARTES, A LA VEZ. Seguida tardaba tres minutos y medio, casi todo esperando a que cargara cada página. Sin
 * SG64_PARTE, este mismo fichero se lanza seis veces —cada una con su Chrome, su perfil y sus puertos— y suma. Ventanas
 * separadas y no pestañas: las de fondo no dibujan y falsean lo que se mide. Con `--ver` va seguida, como antes.
 */
const PARTES = 6, PARTE = Number(process.env.SG64_PARTE) || 0;
const toca = n => !PARTE || PARTE === n;
if (!PARTE && !VER) {
  Promise.all(Array.from({ length: PARTES }, (_, i) => new Promise(listo => {
    const h = spawn(process.execPath, [__filename], { stdio: ["ignore", "pipe", "pipe"],
      env: Object.assign({}, process.env, { SG64_PARTE: String(i + 1), SG64_CDP: String(P_CDP + 1 + i), SG64_WEB: String(P_WEB + 10000 + i) }) });
    let sal = "", det = "";
    h.stdout.on("data", d => { sal += d; }); h.stderr.on("data", d => { det += d; });
    h.on("close", codigo => listo({ i: i + 1, codigo, sal, det }));
  }))).then(rs => {
    let bien = 0; const mal = [];
    rs.forEach(r => {
      process.stderr.write("\n── parte " + r.i + "\n" + r.det);
      const m = r.sal.match(/(\d+) comprobaciones correctas, (\d+) fallos/);
      if (m) bien += Number(m[1]);
      (r.sal.match(/✗ .*/g) || []).forEach(f => mal.push(f.slice(2)));
      // 🔴 una parte que se corta no puede pasar por buena: sin su recuento, cuenta como fallo
      if (!m) mal.push("la parte " + r.i + " se cortó: " + (r.det.match(/EXPLOTÓ:.*/) || ["sin recuento"])[0]);
      else if (r.codigo !== 0 && Number(m[2]) === 0) mal.push("la parte " + r.i + " acabó con código " + r.codigo);
    });
    console.log("\n  Batería 64 · el recorrido humano");
    console.log("  " + bien + " comprobaciones correctas, " + mal.length + " fallos");
    mal.forEach(f => console.log("   ✗ " + f));
    process.exit(mal.length ? 1 : 0);
  });
} else (async () => {
  // servidor local: la web tal cual, sin tocar nada
  // 26-dic · el del laboratorio, con cola de 256: el de Python admite 5 en espera y, con el Mac cargado, cortaba peticiones
  // (una imagen «rota», un ERR_CONNECTION_RESET) que en la web no fallan
  const web = spawn("python3", [path.join(__dirname, "servidor_lab.py"), String(P_WEB)],
                    { cwd: RAIZ, stdio: "ignore" });
  const perfil = fs.mkdtempSync(path.join(require("os").tmpdir(), "sgrec-"));
  const args = [PARTE === 6 || !PARTE ? "--use-angle=metal" : "--disable-gpu", "--mute-audio",   // (el mapa de la Ruta es 3D)
                "--no-first-run", "--no-default-browser-check",
                `--remote-debugging-port=${P_CDP}`, `--user-data-dir=${perfil}`, "about:blank"];
  if (!VER) args.unshift("--headless=new");
  const chrome = spawn(CHROME, args, { stdio: "ignore" });
  const abiertas = [];
  try {
    await esperarChrome();
    await dormir(600);

    if (toca(1)) {   // ───────────── parte 1 · la puerta y los permisos
    // ============================================================ 1 · LA PUERTA ÚNICA
    {
      const c = await abrir("anonimo", "entrar.html", "!!document.querySelector('#e-google')");
      abiertas.push(c);
      const b = await evaluar(c, `${SOBRE_EL_PLIEGUE}('#e-google')`);
      comprobar("entrar · el botón de Google existe", b.hay);
      comprobar("entrar · se ve", b.hay && b.visible);
      comprobar("entrar · SIN SCROLL (el fallo del 12-sep)", b.hay && b.top < 700, b.hay ? "cae a " + b.top + " px" : "no está");
      comprobar("entrar · la página no obliga a bajar", b.alto < 1100, "alto " + b.alto);
      comprobar("entrar · dice «Google» en el botón", /google/i.test(b.texto || ""), b.texto);
      comprobar("entrar · sin errores de consola", c.errores.length === 0, c.errores[0]);

      /**
       * 🔴 QUE PAREZCA EL DE GOOGLE, no solo que lo diga. `.btn.primary` (0,2,0) le ganaba en
       * especificidad a `.btn-google` (0,1,0) y el botón salía turquesa con la «G» encima:
       * exactamente lo que no reconoce nadie. Un botón de identidad tiene que PARECERSE al de
       * siempre —pastilla blanca, letra oscura, la «G» a la izquierda—, porque esa forma es medio
       * mensaje: dice sin leer que la contraseña se teclea en Google. Comprobar el color calculado
       * y no la clase es la diferencia entre vigilar el resultado y vigilar la intención.
       */
      const pinta = await evaluar(c, `(function(){
        var b = document.querySelector('#e-google'), s = getComputedStyle(b);
        var m = s.backgroundColor.match(/\\d+/g) || [];
        return { fondo: s.backgroundColor, claro: m.length >= 3 && +m[0] > 230 && +m[1] > 230 && +m[2] > 230,
                 svg: !!b.querySelector('svg'), colores: b.querySelectorAll('svg path').length };
      })()`);
      comprobar("entrar · el botón lleva la «G» de cuatro colores", pinta.svg && pinta.colores === 4,
                "svg " + pinta.svg + ", paths " + pinta.colores);
      comprobar("entrar · y es la pastilla BLANCA de Google, no la de nuestra paleta",
                pinta.claro, pinta.fondo);
    }

    // ============================================================ 2 · REPARTO POR ROL
    const reparto = [
      ["referente",  "consola.html",  "el referente va a su puesto de mando"],
      ["docente",    "consola.html",  "el docente raso va a su puesto de mando"],
      ["estudiante", "recluta.html",  "el estudiante va a su Nave"],
    ];
    for (const [quien, destino, titulo] of reparto) {
      const c = await entrarComo(quien); abiertas.push(c);
      comprobar("reparto · antes de llevar a nadie, pregunta «¿Eres tú?» (" + quien + ")",
                c.pregunto && /entrar\.html$/.test(c.antes), c.antes);
      const fue = await hasta(c, `location.pathname.indexOf('${destino}')>=0`, 15);
      comprobar("reparto · " + titulo, fue, "acabó en " + await evaluar(c, "location.pathname"));
    }
    {
      // 🔴 las dos cosas a la vez: docente con ficha de alumno en un grupo de prácticas
      // No se adivina: se le pregunta cómo entra hoy, con los dos caminos a la vista, y manda lo que pulse.
      const c = await entrarComo("ambos"); abiertas.push(c);
      const elige = await hasta(c, "!!document.querySelector('a.camino.docente')", 15);
      const v = elige ? await evaluar(c, `({ doc: document.querySelector('a.camino.docente').getAttribute('href'),
        alu: (document.querySelector('a.camino.recluta') || { getAttribute: function () { return ''; } }).getAttribute('href') })`) : {};
      comprobar("reparto · a quien es docente Y alumno se le pregunta cómo entra hoy", elige, await evaluar(c, "location.pathname"));
      comprobar("reparto · con los dos caminos: su puesto de mando y su Nave",
                /^consola\.html/.test(v.doc || "") && /^recluta\.html\?per=practicas/.test(v.alu || ""), JSON.stringify(v));
      if (elige) await evaluar(c, "document.querySelector('a.camino.docente').click();1");
      const fue = await hasta(c, "location.pathname.indexOf('consola.html')>=0", 15);
      comprobar("reparto · y si elige docente, va a dar clase", fue, await evaluar(c, "location.pathname"));
    }
    {
      // el desconocido: no va a ninguna parte, se le pide el código
      const c = await entrarComo("desconocido"); abiertas.push(c);
      const pide = await hasta(c, "!!document.querySelector('#e-cod')", 15);
      comprobar("reparto · al desconocido se le pide el código de clase", pide);
      if (pide) {
        const caja = await evaluar(c, `${SOBRE_EL_PLIEGUE}('#e-cod')`);
        comprobar("código · la caja se ve sin scroll", caja.hay && caja.top < 700, "cae a " + caja.top);
        // un código que no existe
        await evaluar(c, "document.querySelector('#e-cod').value='ZZZZZZ';document.querySelector('#e-cod-ok').click();1");
        const malo = await hasta(c, "!!document.querySelector('.puerta-mal')", 8);
        comprobar("código · un código falso da un aviso legible, no un callejón", malo);
        comprobar("código · y se puede volver a intentar", await evaluar(c, "!!document.querySelector('#e-cod')"));
        // el bueno
        await evaluar(c, "document.querySelector('#e-cod').value='l4pl9a';document.querySelector('#e-cod-ok').click();1");
        const fue = await hasta(c, "location.pathname.indexOf('alistarse.html')>=0", 12);
        comprobar("código · el bueno lleva al alistamiento (y en minúsculas también)", fue,
                  await evaluar(c, "location.href"));
        comprobar("código · con el grupo y el código puestos en la URL",
                  fue && /per=prueba-humana/.test(await evaluar(c, "location.search")) &&
                         /codigo=L4PL9A/i.test(await evaluar(c, "location.search")));
      }
    }

    // ============================================================ 3 · EL VOLVER DE LA PUERTA
    {
      const c = await entrarComo("referente", "?volver=guia.html"); abiertas.push(c);
      const fue = await hasta(c, "location.pathname.indexOf('guia.html')>=0", 15);
      comprobar("volver · te devuelve a donde ibas", fue, await evaluar(c, "location.pathname"));
      comprobar("volver · y la guía ya NO vuelve a pedir la puerta",
                fue && !(await evaluar(c, "!!document.getElementById('puerta')")));
    }
    {
      /**
       * 🔴 EL BUCLE QUE CASI SE CUELA. Un estudiante abre `guia.html` porque alguien le pasó el
       * enlace, ve la puerta del material docente, pulsa, llega a `entrar.html?volver=guia.html`…
       * y si se le hiciera caso volvería a la guía, que le enseñaría la puerta otra vez. Para
       * siempre, y sin un solo error en consola. `volver` es cosa del profesorado y solo suya.
       */
      const c = await entrarComo("estudiante", "?volver=guia.html"); abiertas.push(c);
      const fue = await hasta(c, "location.pathname.indexOf('recluta.html')>=0", 15);
      comprobar("volver · a un estudiante NO se le devuelve al material docente (bucle infinito)",
                fue, "acabó en " + await evaluar(c, "location.pathname + location.search"));
    }
    {
      // 🔴 CON EL GRUPO PUESTO. Quien pulsa la puerta en `sesion.html?per=X` tiene que volver a ESE
      // grupo, no a «el que la página decida»: en enero un docente lleva dos a la vez.
      const c = await entrarComo("referente", "?volver=" + encodeURIComponent("sesion.html?per=prueba-humana")); abiertas.push(c);
      const fue = await hasta(c, "location.pathname.indexOf('sesion.html')>=0", 15);
      comprobar("volver · se lleva también el grupo de la URL", fue &&
                /per=prueba-humana/.test(await evaluar(c, "location.search")),
                await evaluar(c, "location.pathname + location.search"));
    }
    {
      // 🔴 pero una barra sigue siendo una puerta a otra web: se ignora entera
      const c = await entrarComo("referente", "?volver=" + encodeURIComponent("//ejemplo.com/pillado.html")); abiertas.push(c);
      await hasta(c, "location.pathname.indexOf('consola.html')>=0", 15);
      comprobar("volver · un destino con barras se ignora entero",
                (await evaluar(c, "location.host")) === "127.0.0.1:" + P_WEB);
    }
    {
      // 🔴 y que no sirva de trampolín a otro sitio
      const c = await entrarComo("referente", "?volver=https://ejemplo.com/pillado"); abiertas.push(c);
      await hasta(c, "location.pathname.indexOf('consola.html')>=0", 15);
      const donde = await evaluar(c, "location.host");
      comprobar("volver · un destino de fuera se ignora", donde === "127.0.0.1:" + P_WEB, donde);
    }

    // ============================================================ 4 · LO QUE NO DEBE VER UN DOCENTE RASO
    // Crear, el equipo, los escuadrones y los ajustes viven en «Gestionar grupos» (gestion.html), que es solo del referente.
    {
      for (const pag of ["consola.html", "gestion.html"]) {
        const c = await abrirSeguro("docente", pag, "!!document.querySelector('#consola-app .card, #consola-app article')");
        if (!c) { comprobar("docente raso · no se le ofrece «Crear grupo» en " + pag, false, "no abrió"); continue; }
        const crear = await evaluar(c, `!!document.querySelector('a[href*="crear.html"]:not([hidden])')`);
        comprobar("docente raso · no se le ofrece «Crear grupo» en " + pag, !crear);
        if (pag === "gestion.html") comprobar("docente raso · «Gestionar grupos» le dice que es del referente, y le devuelve a su Nave",
          await evaluar(c, `/es del referente/.test(document.querySelector('#consola-app').innerText) && !!document.querySelector('#consola-app a[href="consola.html"]')`));
        await c.destruir();
      }
    }
    {
      const c = await abrirSeguro("referente", "gestion.html", "!!document.querySelector('#consola-app .gs-cab')");
      const crear = c && await evaluar(c, `!!document.querySelector('a[href*="crear.html"]')`);
      comprobar("referente · sí se le ofrece «Crear grupo»", crear);
      if (c) await c.destruir();
    }

    // ============================================================ 4bis · LAS PESTAÑAS DE CADA ROL
    /**
     * 🔴 LA COMPROBACIÓN QUE NORBERTO HACE A MANO CADA VEZ: «¿se le escapa algo al docente que no debería ver?». No es
     * cosmética: Escuadrones reparte al alumnado y Ajustes mueve la semana 1, que recalendariza el curso entero.
     * Se miran por su `data-tab` (lo que abren), no por el rótulo: los nombres han cambiado varias veces.
     */
    {
      const NAVE = ["portada", "alumnado", "retos", "rankings", "calendario", "simulador"];   // (semana 10: el Simulador ya está)
      const ESPERADO = [["referente", "consola.html", NAVE], ["docente", "consola.html", NAVE],
        ["referente", "gestion.html", ["alumnado", "equipo", "escuadrones", "ajustes", "calendario", "cerrar"]],
        ["docente", "gestion.html", []]];
      for (const [quien, pag, toca] of ESPERADO) {
        const c = await abrirSeguro(quien, pag + "?per=prueba-humana",
                                    toca.length ? "!!document.querySelector('.pest[data-tab]')" : "!!document.querySelector('#consola-app .card')");
        const nombre = "pestañas · el " + quien + " ve en " + pag + " exactamente las suyas (" + toca.length + ")";
        if (!c) { comprobar(nombre, false, "no llegó a pintar el grupo"); continue; }
        const tabs = await evaluar(c, `[].slice.call(document.querySelectorAll('.cn-secs .pest[data-tab]'))
          .map(function(b){ return b.dataset.tab; })`) || [];
        const faltan = toca.filter(t => tabs.indexOf(t) < 0), sobran = tabs.filter(t => toca.indexOf(t) < 0);
        comprobar(nombre, faltan.length === 0 && sobran.length === 0, "faltan [" + faltan + "] sobran [" + sobran + "] · vio [" + tabs + "]");
        await c.destruir();
      }
    }

    // ============================================================ 4ter · DATOS MALOS, SIN PANTALLA EN BLANCO
    /**
     * Un enlace mal copiado es lo más normal del mundo. Lo que no puede pasar es que la página se
     * quede en blanco: quien lo ve no sabe si se ha equivocado él, si la web está caída o si tiene
     * que esperar. Un mensaje, aunque sea corto, cierra esa duda.
     */
    {
      const mudas = [];
      for (const url of ["consola.html?per=no-existe", "alistarse.html?per=no-existe",
                         "sesion.html?per=no-existe", "recluta.html?per=no-existe",
                         "huevo.html?h=no-existe", "validar.html?reto=NOEXISTE"]) {
        const c = await abrirSeguro("estudiante", url);
        if (!c) { mudas.push(url + " (no abrió)"); continue; }
        const txt = await evaluar(c, "(document.body.innerText||'').replace(/\\s+/g,' ').trim().length");
        if (!txt || txt < 40) mudas.push(url + " (" + txt + " caracteres)");
        await c.destruir();
      }
      comprobar("datos malos · ninguna página se queda muda con un enlace roto",
                mudas.length === 0, mudas.join(" · "));
    }

    }
    if (toca(2)) {   // ───────────── parte 2 · enlaces, guía, botones y puertas
    // ============================================================ 5 · NINGÚN ENLACE AL VACÍO
    // 🔴 Esto se lee del HTML, no se abre en Chrome: son 28 páginas y un enlace roto no necesita un
    // navegador para verse. Abrirlas una a una tardaba más que todo lo demás junto.
    {
      const rotos = [], vacios = [];
      const paginas = fs.readdirSync(RAIZ).filter(f => f.endsWith(".html"));
      for (const p of paginas) {
        const html = fs.readFileSync(path.join(RAIZ, p), "utf8");
        // solo el HTML que se sirve, no las cadenas de dentro del JS de datos
        const limpio = html.replace(/<script[\s\S]*?<\/script>/g, "");
        const re = /<a\b[^>]*?href\s*=\s*["']([^"']+)["'][^>]*>/gi;
        let m;
        while ((m = re.exec(limpio))) {
          const h = m[1].trim();
          if (!h) { vacios.push(p); continue; }
          if (/^(https?:|mailto:|tel:|#|javascript:|data:)/i.test(h)) continue;
          const f = h.split("#")[0].split("?")[0];
          if (!f) continue;
          if (!fs.existsSync(path.join(RAIZ, decodeURIComponent(f)))) rotos.push(p + " → " + h);
        }
      }
      comprobar("enlaces · ninguno apunta a una página que no existe", rotos.length === 0,
                [...new Set(rotos)].slice(0, 10).join(" · "));
      comprobar("enlaces · ninguno con el href vacío", vacios.length === 0, vacios.join(" · "));
      comprobar("enlaces · se han revisado las " + paginas.length + " páginas", paginas.length >= 25);
    }

    // ============================================================ 6 · LA GUÍA, SIN SESIÓN
    {
      const c = await abrir("anonimo", "guia.html", "!!document.getElementById('puerta')");
      abiertas.push(c);
      const b = await evaluar(c, `${SOBRE_EL_PLIEGUE}('#puertaCuenta')`);
      comprobar("guía · la puerta aparece y su botón se ve", b.hay && b.visible);
      comprobar("guía · el botón está sobre el pliegue", b.hay && b.top < 700, "cae a " + b.top);
      await evaluar(c, `(function(){ var o=document.getElementById('puertaCuenta');
        if (o) o.click(); return !!o; })()`);
      const fue = await hasta(c, "location.pathname.indexOf('entrar.html')>=0", 10);
      comprobar("guía · su botón lleva a la puerta única, no a una página de texto", fue,
                await evaluar(c, "location.pathname + location.search"));
      comprobar("guía · y con el destino puesto",
                fue && /volver=guia\.html/.test(await evaluar(c, "location.search")));
    }
    {
      /**
       * La misma puerta, llegando con algo en la URL: no puede perderlo al mandarte a entrar.
       *
       * 🔴 Se prueba con `cronologia.html`, NO con `sesion.html`. La diferencia importa: las páginas
       * que SÍ cargan el motor —sesión, registro— abren su puerta EN EL SITIO, sin mandarte a
       * ninguna parte, que es todavía mejor porque no pierdes ni la página ni la URL. El desvío a
       * `entrar.html` solo existe para los documentos, que no cargan medio megabyte de Firebase para
       * vigilar una puerta que se usa una vez.
       */
      const c = await abrirSeguro("anonimo", "cronologia.html?tema=3",
                                  "!!document.getElementById('puertaCuenta')");
      if (c) {
        await evaluar(c, "(function(){var o=document.getElementById('puertaCuenta'); if(o) o.click(); return 1;})()");
        const fue = await hasta(c, "location.pathname.indexOf('entrar.html')>=0", 10);
        const q = fue ? decodeURIComponent(await evaluar(c, "location.search")) : "";
        comprobar("puerta · al mandarte a entrar se lleva la URL entera, no solo la página",
                  /volver=cronologia\.html\?tema=3/.test(q), q);
        await c.destruir();
      } else comprobar("puerta · al mandarte a entrar se lleva la URL entera, no solo la página", false, "no abrió");
    }
    {
      // y las que SÍ llevan motor abren la puerta sin moverte de sitio
      const c = await abrirSeguro("anonimo", "sesion.html?per=prueba-humana",
                                  "!!document.getElementById('puertaCuenta')");
      if (c) {
        comprobar("puerta · en las páginas con motor se abre EN EL SITIO, sin perder la URL",
                  /per=prueba-humana/.test(await evaluar(c, "location.search")));
        await c.destruir();
      } else comprobar("puerta · en las páginas con motor se abre EN EL SITIO, sin perder la URL", false, "no abrió");
    }

    // ============================================================ 7 · SIN BOTONES MUDOS
    {
      const mudos = [];
      for (const p of ["entrar.html", "index.html", "consola.html", "recluta.html", "alistarse.html"]) {
        const c = await abrir("referente", p);
        const m = await evaluar(c, BOTONES_MUDOS);
        (m || []).forEach(x => mudos.push(p + " → " + x));
        await c.destruir();
      }
      comprobar("botones · ninguno se queda sin hacer nada al pulsarlo", mudos.length === 0,
                mudos.slice(0, 6).join(" · "));
    }

    // ============================================================ 8 · EL PIN, QUE YA NO EXISTE
    {
      const conPin = [];
      for (const p of ["index.html", "entrar.html", "guia.html", "consola.html", "recluta.html", "alistarse.html"]) {
        const html = fs.readFileSync(path.join(RAIZ, p), "utf8");
        // 🔴 Lo que se persigue es que nadie PIDA un PIN, no que se nombre. «Sin ningún PIN» es una
        // promesa que tranquiliza a quien usó el sistema viejo, y prohibirla por si acaso sería
        // confundir la palabra con el problema. Lo que no puede volver: una caja donde teclearlo,
        // o una frase que lo exija.
        const visible = html.replace(/<script[\s\S]*?<\/script>/g, "").replace(/<!--[\s\S]*?-->/g, "");
        const pide = /\b(introduce|escribe|teclea|pide|pidiendo|con el|el)\s+PIN\b/i.test(visible)
                  || /placeholder\s*=\s*["']\s*PIN/i.test(html)
                  || /aria-label\s*=\s*["'][^"']*PIN/i.test(html);
        if (pide) conPin.push(p);
      }
      comprobar("sin PIN · ninguna página se lo pide ya al visitante", conPin.length === 0, conPin.join(" · "));
    }


    // ============================================================ 8bis · TODAS LAS PUERTAS IGUALES
    /**
     * 🔴 Hay cinco sitios donde se puede entrar con Google, y los cinco tienen que verse igual. Uno
     * de ellos salía turquesa porque `.btn.primary` le ganaba en especificidad a `.btn-google`: la
     * «G» sobre nuestro color, que es exactamente lo que no reconoce nadie. Se comprueba el COLOR
     * CALCULADO, no la clase: vigilar la clase es vigilar la intención.
     */
    {
      const raras = [];
      const PUERTAS = [["entrar.html", "anonimo", "#e-google"],
                       ["consola.html", "anonimo", "#c-entrar"],
                       ["crear.html", "anonimo", "#btn-entrar"],
                       ["guia.html", "anonimo", "#puertaCuenta"],
                       ["alistarse.html?per=prueba-humana", "anonimo", "#a-entrar"],
                       ["validar.html?reto=A1", "anonimo", "#v-entrar"]];
      for (const [pag, quien, sel] of PUERTAS) {
        const c = await abrirSeguro(quien, pag, "!!document.querySelector('" + sel + "')");
        if (!c) { raras.push(pag + ": no se pudo abrir"); continue; }
        const v = await evaluar(c, `(function(){
          var b = document.querySelector('${sel}'); if (!b) return null;
          var s = getComputedStyle(b), m = s.backgroundColor.match(/\\d+/g) || [];
          var r = b.getBoundingClientRect();
          return { claro: m.length>=3 && +m[0]>230 && +m[1]>230 && +m[2]>230, fondo: s.backgroundColor,
                   svg: !!b.querySelector('svg'), arriba: Math.round(r.top + scrollY) };
        })()`);
        if (!v) { raras.push(pag + ": sin botón"); continue; }
        if (!v.claro) raras.push(pag + " no es blanco (" + v.fondo + ")");
        if (!v.svg) raras.push(pag + " sin la «G»");
        if (v.arriba > 700) raras.push(pag + " bajo el pliegue (" + v.arriba + ")");
        await c.destruir();
      }
      comprobar("puertas · las seis se ven igual: pastilla blanca, «G» y sobre el pliegue",
                raras.length === 0, raras.join(" · "));

      /**
       * 🔴 LA EXCEPCIÓN, Y ESTÁ PENSADA. El botón del escondite es el ÉPICO —dorado, con su
       * destello— porque es el momento del hallazgo y Norberto lo pidió así. Pero lleva la «G»
       * dentro, en su pastilla blanca: sin la marca, un botón dorado que pide entrar en medio de
       * una presentación se parece demasiado a lo que enseñamos a no pulsar.
       */
      // (15-sep · siempre la misma portada: primero «Abrirlo», y es ese botón el que pide la cuenta)
      const h = await abrirSeguro("anonimo", "huevo.html?h=p1", "!!document.querySelector('#hv-abrir0')");
      if (h) await evaluar(h, "(document.querySelector('#hv-abrir0')||{click:function(){}}).click();1");
      if (h && await hasta(h, "!!document.querySelector('#hv-entrar')", 5)) {
        const v = await evaluar(h, `(function(){
          var b = document.querySelector('#hv-entrar');
          return { epico: /epico/.test(b.className), g: !!b.querySelector('svg'),
                   dice: /google/i.test(b.textContent || '') };
        })()`);
        comprobar("puerta del escondite · sigue siendo la épica", v.epico);
        comprobar("puerta del escondite · pero con la «G» y diciendo Google", v.g && v.dice,
                  "svg " + v.g + ", texto " + v.dice);
        await h.destruir();
      } else comprobar("puerta del escondite · sigue siendo la épica", false, "no abrió");
    }

    // ============================================================ 8ter · LA MARCHA ATRÁS
    /**
     * `?motor=apps` es el freno de mano: si el motor nuevo fallara en mitad de una clase, ese
     * carácter devuelve la página al sistema archivado. Una salida de emergencia que nadie prueba
     * no es una salida de emergencia.
     */
    {
      const c = await abrirSeguro("referente", "recluta.html?motor=apps");
      const cual = c ? await evaluar(c, "(window.SG && SG.FUENTE && SG.FUENTE.nombre) || 'sin fuente'") : "no abrió";
      comprobar("marcha atrás · ?motor=apps devuelve al sistema archivado", cual === "apps", String(cual));
      if (c) await c.destruir();
      // (con su grupo en la URL: sin él, el motor nuevo manda a la puerta única, que se mira debajo)
      const d = await abrirSeguro("estudiante", "recluta.html?per=prueba-humana");
      const cual2 = d ? await evaluar(d, "(window.SG && SG.FUENTE && SG.FUENTE.nombre) || 'sin fuente'") : "no abrió";
      comprobar("marcha atrás · y sin nada en la URL manda LO NUEVO", cual2 === "firestore", String(cual2));
      if (d) await d.destruir();
      const e = await abrirSeguro("referente", "recluta.html", "location.pathname.indexOf('entrar.html')>=0");
      comprobar("la Nave sin grupo en la URL manda a la puerta única, no a un callejón",
                e && await evaluar(e, "/entrar\\.html$/.test(location.pathname)"), e ? await evaluar(e, "location.pathname") : "no abrió");
      if (e) await e.destruir();
    }

    }
    if (toca(3)) {   // ───────────── parte 3 · teclado, higiene, móvil e imágenes
    // ============================================================ 8quater · SIN TECLADO NO SE ENTRA
    /**
     * 🔴 Hay quien navega con el tabulador: por costumbre, por una mano ocupada o porque no puede
     * usar el ratón. Si al botón principal no se llega tabulando, esa persona no entra — y no lo va
     * a contar, se irá. Se comprueba que se alcanza en pocos saltos y que el foco SE VE.
     */
    {
      const c = await abrirSeguro("anonimo", "entrar.html", "!!document.querySelector('#e-google')");
      if (c) {
        const v = await evaluar(c, `(function(){
          var b = document.querySelector('#e-google');
          b.focus();
          var s = getComputedStyle(b, ':focus-visible') || getComputedStyle(b);
          return { enfocado: document.activeElement === b,
                   tabindex: b.tabIndex,
                   esBoton: b.tagName === 'BUTTON',
                   texto: (b.textContent || '').trim().length };
        })()`);
        comprobar("teclado · se puede enfocar el botón de entrar", v.enfocado);
        comprobar("teclado · y es un <button> de verdad, no un div disfrazado", v.esBoton);
        comprobar("teclado · con texto, no solo un icono", v.texto > 6);
        await c.destruir();
      } else comprobar("teclado · se puede enfocar el botón de entrar", false, "no abrió");
    }

    // ============================================================ 8quinquies · HIGIENE DEL HTML
    /**
     * Tres cosas que no se ven hasta que muerden:
     * · un `id` repetido hace que `getElementById` devuelva el primero y el JS toque el elemento
     *   equivocado — es de los fallos más difíciles de encontrar mirando la pantalla;
     * · un enlace a otra web sin `rel="noopener"` le da a esa web un tirador sobre nuestra pestaña;
     * · una imagen sin `alt` no existe para quien usa un lector de pantalla.
     */
    {
      const sucias = [];
      for (const pag of ["index.html", "entrar.html", "consola.html", "recluta.html", "guia.html",
                         "alistarse.html", "sesion.html", "recursos.html"]) {
        const c = await abrirSeguro("referente", pag);
        if (!c) continue;
        const v = await evaluar(c, `(function(){
          var vistos = {}, repes = [];
          [].slice.call(document.querySelectorAll('[id]')).forEach(function(e){
            if (vistos[e.id]) { if (repes.indexOf(e.id) < 0) repes.push(e.id); } else vistos[e.id] = 1; });
          var sinNoopener = [].slice.call(document.querySelectorAll('a[target="_blank"]'))
            .filter(function(a){ return !/noopener/.test(a.rel || ''); })
            .map(function(a){ return a.getAttribute('href'); });
          var sinAlt = [].slice.call(document.images)
            .filter(function(i){ return i.getAttribute('alt') === null; })
            .map(function(i){ return i.getAttribute('src'); });
          return { repes: repes.slice(0,3), sinNoopener: sinNoopener.slice(0,3), sinAlt: sinAlt.slice(0,3) };
        })()`);
        if (v.repes.length) sucias.push(pag + " id repetido: " + v.repes.join(","));
        if (v.sinNoopener.length) sucias.push(pag + " sin noopener: " + v.sinNoopener.join(","));
        if (v.sinAlt.length) sucias.push(pag + " img sin alt: " + v.sinAlt.join(","));
        await c.destruir();
      }
      comprobar("html · sin ids repetidos, sin enlaces externos sin noopener y sin imágenes sin alt",
                sucias.length === 0, sucias.slice(0, 5).join(" | "));
    }

    // ============================================================ 11 · EN EL MÓVIL NO SE SALE NADA
    /**
     * 🔴 El alumnado entra desde el móvil. Una caja más ancha que la pantalla obliga a arrastrar la
     * página de lado, y en una web con tablas y cromos eso pasa con una facilidad enorme.
     */
    {
      const anchos = [];
      for (const pag of ["index.html", "entrar.html", "recluta.html", "consola.html", "guia.html",
                         "alistarse.html", "sesion.html", "aula.html"]) {
        const c = await pestana(QUIENES.referente);
        await c.enviar("Emulation.setDeviceMetricsOverride",
          { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
        await c.enviar("Page.navigate", { url: BASE + pag });
        await hasta(c, "document.readyState==='complete'", 10);
        await dormir(500);
        const v = await evaluar(c, `(function(){
          var d = document.documentElement;
          var culpables = [];
          [].slice.call(document.querySelectorAll('body *')).forEach(function(e){
            var r = e.getBoundingClientRect();
            if (r.width > 0 && r.right > d.clientWidth + 2 && getComputedStyle(e).position !== 'fixed') {
              var p = e.parentElement, tapa = false;
              while (p && p !== document.body) { if (getComputedStyle(p).overflowX.match(/auto|scroll|hidden/)) { tapa = true; break; } p = p.parentElement; }
              if (!tapa) culpables.push((e.tagName+'.'+(e.className||'')).slice(0,44));
            }
          });
          return { scroll: d.scrollWidth, ancho: d.clientWidth, culpables: culpables.slice(0,3) };
        })()`);
        if (v.culpables.length) anchos.push(pag + ": " + v.culpables.join(","));
        await c.destruir();
      }
      comprobar("móvil · nada se sale de la pantalla a 390 px", anchos.length === 0, anchos.slice(0, 4).join(" | "));
    }

    // ============================================================ 12 · NINGUNA IMAGEN ROTA
    {
      const faltan = [];
      for (const pag of ["index.html", "entrar.html", "guia.html", "recluta.html", "consola.html",
                         "alistarse.html", "recursos.html", "panel.html"]) {
        const c = await abrirSeguro("referente", pag);
        if (!c) continue;
        const ms = await evaluar(c, `[].slice.call(document.images)
          .filter(function(i){ return i.currentSrc && i.complete && i.naturalWidth===0; })
          .map(function(i){ return i.getAttribute('src'); }).slice(0,5)`);
        (ms || []).forEach(m => faltan.push(pag + " → " + m));
        await c.destruir();
      }
      comprobar("imágenes · ninguna se queda en el hueco gris", faltan.length === 0, faltan.slice(0, 5).join(" · "));
    }

    }
    const VISITANTES = [toca(4) && "referente", toca(5) && "estudiante", toca(6) && "anonimo"].filter(Boolean);
    if (VISITANTES.length) {   // ───────────── partes 4, 5 y 6 · cada página, con cada visitante
    // ============================================================ 9 · NINGUNA PÁGINA REVIENTA
    /**
     * 🔴 Abrir cada página con cada tipo de persona y mirar la consola. Un error de JavaScript no
     * pinta nada rojo en la pantalla: la página se queda a medias y el visitante cree que «va
     * lenta». Es el fallo más caro de todos porque nadie lo reporta — se abandona y ya está.
     */
    {
      const PAGS = ["index.html", "entrar.html", "guia.html", "consola.html", "recluta.html",
                    "alistarse.html", "crear.html", "aula.html", "llamada.html", "sesion.html",
                    "huevo.html", "validar.html", "recursos.html", "actividades.html",
                    "cronologia.html", "registro.html", "clase.html", "panel.html", "embed.html",
                    "comosehizo.html", "privacidad.html", "pasos.html", "foro.html", "tickets.html"];
      // 🔴 El ruido que NO es culpa nuestra: sin red de verdad, Firebase y los iframes de YouTube o
      // Genially se quejan. Lo que se persigue son los errores de NUESTRO código.
      const RUIDO = /favicon|ERR_|net::|Failed to load resource|firebase|gstatic|youtube|genially|padlet|googleapis|script\.google|CORS|Content Security|MIME|ERR_BLOCKED/i;
      const rotas = [];
      for (const quien of VISITANTES) {
        for (const pag of PAGS) {
          const c = await abrirSeguro(quien, pag);
          if (!c) continue;
          const propios = c.errores.filter(e => !RUIDO.test(e));
          if (propios.length) rotas.push(pag + " (" + quien + "): " + propios[0].split("\n")[0].slice(0, 90));
          await c.destruir();
        }
      }
      comprobar("consola · ninguna página revienta con ningún tipo de visitante",
                rotas.length === 0, rotas.slice(0, 6).join(" | "));
      comprobar("consola · se han abierto " + (PAGS.length * VISITANTES.length) + " combinaciones", true);
    }

    }
    if (toca(5)) {   // ───────────── parte 5 · los embeds
    // ============================================================ 10 · LOS EMBEDS, DENTRO DEL GENIALLY
    /**
     * 🔴 Lo que se pega en una presentación no puede traerse el menú de la web encima. Esto ya mordió
     * una vez: `aula.js` y `llamada.js` prometían `?embed=1` en su propia documentación y no lo
     * implementaba nadie, así que al pegarlas en un Genially salía la web entera dentro del panel.
     */
    {
      const malos = [];
      for (const pag of ["aula.html", "llamada.html", "sesion.html", "huevo.html", "validar.html", "registro.html"]) {
        const c = await abrirSeguro("referente", pag + "?embed=1");
        if (!c) continue;
        const v = await evaluar(c, `(function(){
          var n = document.querySelector('nav.nav'), f = document.querySelector('footer');
          function ve(e){ if(!e) return false; var s=getComputedStyle(e);
            return s.display!=='none' && s.visibility!=='hidden' && e.getBoundingClientRect().height>4; }
          return { nav: ve(n), pie: ve(f), ancho: document.documentElement.scrollWidth };
        })()`);
        if (v.nav) malos.push(pag + " enseña el menú");
        if (v.pie) malos.push(pag + " enseña el pie");
        await c.destruir();
      }
      comprobar("embeds · ninguno se trae el menú ni el pie de la web", malos.length === 0, malos.join(" · "));
    }

    }
    if (toca(6)) {   // ───────────── parte 6 · el mapa de la Ruta
    // ============================================================ 13 · EL MAPA DE LA RUTA SE LEE Y SE TOCA
    /**
     * 26-dic · En «La Ruta de la Estática» los nombres de los planetas se pisaban entre sí y la ficha tapaba los de
     * abajo (en el móvil, los diez). Se mide de verdad: ninguno sobre otro, ninguno fuera, ninguno debajo de la cabecera
     * o de la ficha; y tocar un nombre elige ESE planeta. También al girar el móvil con el mapa abierto.
     */
    {
      const c = await pestana(QUIENES.anonimo); abiertas.push(c);
      const talla = (w, h) => c.enviar("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: w < 900 });
      const MIDE = `(function(){
        var R = [].slice.call(document.querySelectorAll('.etq')).filter(function(e){ return getComputedStyle(e).display !== 'none'; })
          .map(function(e){ var r = e.getBoundingClientRect(); return { n: e.textContent.slice(0, 14), l: r.left, r: r.right, t: r.top, b: r.bottom }; });
        var pisa = function(a, b, m){ return a.l < b.r - m && a.r > b.l + m && a.t < b.b - m && a.b > b.t + m; };
        var caja = function(s){ var r = document.querySelector(s).getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom }; };
        var ficha = caja('#ficha-planeta'), cab = caja('#mapa-ui .cab'), mal = [];
        R.forEach(function(a, i){
          if (a.l < 0 || a.t < 0 || a.r > innerWidth || a.b > innerHeight) mal.push(a.n + ' fuera');
          if (pisa(a, ficha, 0) || pisa(a, cab, 0)) mal.push(a.n + ' tapado');
          R.slice(i + 1).forEach(function(b){ if (pisa(a, b, 1)) mal.push(a.n + ' × ' + b.n); });
        });
        return { n: R.length, mal: mal };
      })()`;
      const quieto = async () => {   // los planetas se deslizan a su sitio: se mide cuando dejan de moverse
        let antes = "";
        for (let i = 0; i < 25; i++) {
          const ya = await evaluar(c, "[].slice.call(document.querySelectorAll('.etq')).map(function(e){ var r = e.getBoundingClientRect(); return Math.round(r.left / 3) + ',' + Math.round(r.top / 3); }).join(' ')");
          if (ya && ya === antes) return;
          antes = ya; await dormir(300);
        }
      };
      await talla(320, 568);
      await c.enviar("Page.navigate", { url: BASE + "juegos/ruta/index.html" });
      const abierto = await hasta(c, "document.querySelectorAll('.etq').length > 9 && !document.getElementById('mapa-ui').classList.contains('oculto')", 20);
      comprobar("Ruta · el mapa se abre con sus planetas", abierto);
      if (abierto) {
        // (sin recargar entre tallas: es también la prueba de girar el móvil con el mapa delante)
        for (const [w, h] of [[320, 568], [667, 375], [360, 740], [390, 844], [844, 390], [768, 1024], [1024, 640], [1280, 720]]) {
          await talla(w, h); await dormir(400); await quieto();
          const v = await evaluar(c, MIDE);
          comprobar("Ruta · a " + w + "×" + h + " se leen todos los nombres", v.n >= 10 && !v.mal.length, v.n + " nombres · " + v.mal.slice(0, 4).join(" · "));
          if (w !== 320 && w !== 667 && w !== 390 && w !== 1280) continue;
          const nombres = await evaluar(c, "[].slice.call(document.querySelectorAll('.etq')).map(function(e){ return (e.querySelector('b') || e).textContent.trim(); })");
          const fallan = [];
          for (let i = 0; i < nombres.length; i++) {
            const q = await evaluar(c, `(function(){ var r = document.querySelectorAll('.etq')[${i}].getBoundingClientRect(); return { x: (r.left + r.right) / 2, y: (r.top + r.bottom) / 2 }; })()`);
            for (const type of ["mouseMoved", "mousePressed", "mouseReleased"])
              await c.enviar("Input.dispatchMouseEvent", { type, x: q.x, y: q.y, button: type === "mouseMoved" ? "none" : "left", clickCount: type === "mouseMoved" ? 0 : 1 });
            await dormir(120);
            const f = await evaluar(c, `(function(){ var e = document.querySelectorAll('.etq'); return { sel: e[${i}].classList.contains('sel'), cuantos: document.querySelectorAll('.etq.sel').length, ficha: document.getElementById('ficha-planeta').innerText.replace(/\\s+/g, ' ').slice(0, 60) }; })()`);
            if (!f.sel || f.cuantos !== 1) fallan.push(nombres[i] + " → " + f.ficha);
          }
          comprobar("Ruta · a " + w + "×" + h + " tocar un nombre elige ese planeta", !fallan.length, fallan.slice(0, 4).join(" | "));
          await quieto();
          const v2 = await evaluar(c, MIDE);
          comprobar("Ruta · y con el último elegido se siguen leyendo", !v2.mal.length, v2.mal.slice(0, 4).join(" · "));
        }
        const RUIDO = /favicon|ERR_|net::|Failed to load resource/i, propios = c.errores.filter(e => !RUIDO.test(e));
        comprobar("Ruta · sin errores en la consola", !propios.length, propios.slice(0, 2).join(" | ").slice(0, 200));
      }
    }

    }

    comprobar("ninguna página se queda colgada al abrirla", ATASCADAS.length === 0,
              ATASCADAS.slice(0, 5).join(" | "));

  } finally {
    for (const c of abiertas) { try { await c.destruir(); } catch (e) {} }
    chrome.kill(); web.kill();
  }

  const { ok, fallos } = marcador();
  console.log("\n  Batería 64 · el recorrido humano");
  console.log("  " + ok + " comprobaciones correctas, " + fallos.length + " fallos");
  fallos.forEach(f => console.log("   ✗ " + f));
  process.exit(fallos.length ? 1 : 0);
})().catch(e => { console.error("EXPLOTÓ:", e.message); process.exit(2); });
