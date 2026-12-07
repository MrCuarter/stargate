/**
 * BATERÍA 163 · «ASÍ SALDRÁ TU CLASE»: LA VISTA PREVIA DE VERDAD Y EL OJO DE CADA DIAPOSITIVA (29-nov)
 * ------------------------------------------------------------------------------------------------
 * Norberto, preparando el tema 5: «las miniaturas son del tema 6… Fíjate en DPG cómo lo hacemos… cada diapo tiene un botón para ver
 * u ocultar la diapo. Solo afecta a cada docente. Es decir, un docente elige qué ver o qué no ver mientras prepara la clase».
 *
 * Las piezas son del motor (GamificaPro sdk/mazo.js → GP.mazo.vistaPrevia, claves, ojo; sdk/notas.js → guardarOcultas; sus pruebas,
 * tests/sdk/mazo.test.ts y notas.test.ts) y aquí se copian en el build. La ficha es la misma que usa DPG:
 * `mod_profes/stargate__<uid>.mazos.<sesión>.ocultas` (las reglas ya acotan `mazos`). Aquí, que STARGATE las enciende bien; con dos
 * navegadores y la pantalla de verdad, pruebas/vivo/ojo_vista_previa.cjs.
 */
const fs = require("fs"), path = require("path");
const raiz = path.join(__dirname, "..");
const leer = f => fs.readFileSync(path.join(raiz, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + JSON.stringify(dato).slice(0, 400))); };

console.log("▶ 163 · «Así saldrá tu clase»: la vista previa de verdad y el ojo");
const SES = leer("assets/js/sesion.js"), SG = leer("assets/js/stargate.js"), BUILD = leer("_build_site.py"), CSS = leer("assets/css/stargate.css");
const MAZO = leer("assets/js/mazo.js"), NOTAS = leer("assets/js/notas.js"), HTML = leer("sesion.html");

// ── 1 · las piezas del motor, copiadas
c(/function vistaPrevia\(caja, o\)/.test(MAZO) && /claves: claves, vistaPrevia: vistaPrevia/.test(MAZO), "🔴 mazo.js trae GP.mazo.vistaPrevia y GP.mazo.claves (del motor)");
c(/guardarOcultas: guardarOcultas/.test(NOTAS) && /mazos: d\.mazos \|\| \{\}/.test(NOTAS), "   notas.js guarda las ocultas en la ficha del docente y su escucha trae `mazos`");
c(/GB\.copiar_pieza\(HERE, "mazo\.js"/.test(BUILD) && /GB\.copiar_pieza\(HERE, "notas\.js"/.test(BUILD), "   las dos las copia el build (no se editan aquí)");
const GP = process.env.GAMIFICAPRO_DIR || path.join(raiz, "..", "..", "gamificapro");
["mazo.js", "notas.js"].forEach(f => { const s = path.join(GP, "sdk", f);
  if (fs.existsSync(s) && /vistaPrevia|guardarOcultas/.test(fs.readFileSync(s, "utf8"))) c(fs.readFileSync(s, "utf8") === leer("assets/js/" + f), "   " + f + ", la de GamificaPro byte a byte"); });
c(HTML.indexOf("assets/js/mazo.js") > 0 && HTML.indexOf("assets/js/notas.js") > 0 && HTML.indexOf("assets/js/mazo.js") < HTML.indexOf("assets/js/sesion.js"), "   sesion.html las carga antes que sesion.js");

// ── 2 · lo puro, con la pieza de verdad: una clave por diapositiva y fuera las ocultas
global.window = {};
require(path.join(raiz, "assets/js/mazo.js"));
const M = global.window.GP.mazo;
const CLASE = ["portada", "llamada", "video", "genially", "video", "reto", "hasta"].map(k => ({ k }));
const K = M.claves(CLASE);
c(JSON.stringify(K) === '["portada","llamada","video","genially","video~2","reto","hasta"]', "🔴 cada diapositiva, su clave (el 2.º vídeo, «video~2»): el ojo quita justo esa", K);
c(M.ocultas(M.ocultar({ off: ["x"] }, "video~2", true)).join() === "video~2" && M.ocultar({ off: ["x"] }, "video~2", true).off.join() === "x",
  "   ocultar no toca el resto de su entrada del perfil (su mazo, si lo tuviera)");

// ── 3 · sesion.js: la clase sin las ocultas, para el docente, su presentación y quien le sigue
const fn = n => { const i = SES.indexOf("\n  function " + n + "("); if (i < 0) return ""; let j = SES.indexOf("{", i), p = 0, k = j;
  for (; k < SES.length; k++) { const ch = SES[k]; if (ch === "{") p++; else if (ch === "}" && --p === 0) break; } return SES.slice(i, k + 1); };
c(/st\.slides=conOjo\(st\.slides\);/.test(fn("pintar")) && /st\.todas=L;/.test(fn("conOjo")), "🔴 pintar: la clase sin las ocultas; la rueda, con todas (st.todas)");
c(/OJO_FIJAS\[x\.k\]/.test(fn("conOjo")) && /portada:'La portada va siempre'/.test(SES) && /quedan\.length\?quedan:L\.slice\(0,1\)/.test(fn("conOjo")),
  "   la portada no se oculta nunca (y la clase nunca se queda vacía)");
const oc = fn("ocultasOjo");
c(/if\(PRES\) return Array\.isArray\(PZ\.ojo\)/.test(oc) && /if\(st\.alumno\)\{ var m=mazoDocente\(\); return m&&Array\.isArray\(m\.ojo\)/.test(oc) && /p\.mazos\[claveSes\(\)\]/.test(oc),
  "🔴 de quién son: el docente, de su ficha (por sesión); la presentación, del mando; el recluta, del mazo de su docente en directo");
c(/if\(oj\.length\) m\.ojo=oj\.slice\(0,120\)/.test(fn("mazoParaEmitir")) && /m\.ojo\|\|\[\]/.test(fn("firmaMazo")), "   el mazo que viaja lleva `ojo` (y si cambia, el recluta se rehace)");
c(/otroOjo/.test(fn("seguirMando")), "   la presentación de dos pantallas, también");
c(/JSON\.stringify\(ocultasOjo\(\)\)/.test(fn("oirPerfil")) && /huella\(\)!==antes\) repintarOjo\(\)/.test(fn("oirPerfil")) && /OJO\.sigue=sl&&sl\.oj/.test(fn("repintarOjo")),
  "   si cambia en su ficha (en otra pestaña), se repinta y se queda en la misma diapositiva");
c(!/conOjo|ocultasOjo/.test(fn("paraDiferido")), "   en diferido (el recluta a su aire), todas: el ojo es para la clase en directo");

// ── 4 · la rueda, con la clase de verdad
const vr = fn("vistaRueda");
c(/st\.todas\|\|\[\]\)\.map\(function\(sl\)\{ return \{ k:sl\.oj\|\|sl\.k, titulo:sl\.rot\|\|sl\.k, eti:seccionTitulo\(sl\), sl:sl \}/.test(vr), "🔴 las miniaturas son las diapositivas de la clase que se prepara, todas y en su orden");
c(/semanas:opcionesSesion\(\)/.test(vr) && /irASesion\(mA\?v:Number\(v\), 0\)/.test(vr) && /data-cfg-sem/.test(SG) && /Preparar<\/span><select data-cfg-sem>/.test(SG),
  "🔴 «Preparar: Semana N · Tema T»: se elige la semana en la propia rueda (y la sesión de detrás cambia con ella)");
c(/N\.guardarOcultas\(ses, lista\)/.test(vr) && /M\.ocultas\(M\.ocultar\(antes, it\.k, oculta\)\)/.test(vr), "🔴 el ojo guarda en SU ficha (GP.notas.guardarOcultas), por sesión: solo cambia para él");
c(/entra con tu cuenta de docente/.test(vr), "   sin cuenta, lo dice (no hace como que guarda)");
c(/N\.guardarMia\(claveSes\(\), it\.sl\.k, lin/.test(vr), "   las notas de cada miniatura, con la clave de siempre de la diapositiva (no la del ojo)");
const mi = fn("miniaturaDe");
c(/<iframe/.test(mi) && /\\sid=/.test(mi) && /inert/.test(mi) && /MINI_W/.test(mi) && /ResizeObserver/.test(mi), "🔴 la miniatura es la diapositiva de verdad, encogida, sin vídeos incrustados ni ids, y sin poder tocarla");
c(/var D = o\.diapos && window\.GP && window\.GP\.mazo && window\.GP\.mazo\.vistaPrevia \? o\.diapos : null/.test(SG) && /Así saldrá tu clase/.test(SG) && /Solo cambia para ti/.test(SG),
  "   la ventana: «Así saldrá tu clase», arriba (sin la pieza, la rueda de siempre)");
c(/data-mini-sec=/.test(SG) && /No sale en esta clase\./.test(SG) && /OJO\.todasSecc=true/.test(fn("todasLasSecciones")) && /if\(OJO\.todasSecc\) return \[\];/.test(fn("apagadasEn")),
  "🔴 la miniatura de cada sección, la de esa clase (con las quitadas incluidas); si esa semana no sale, lo dice");
c(/vivo \? '<span class="m-sec-img vivo"/.test(SG) && /assets\/img\/sesion\//.test(SG), "   abierta desde la consola (sin clase concreta), las capturas de siempre");
c(/alDiaVista\(\);/.test(SG) && (SG.match(/alDiaVista\(\)/g) || []).length >= 3, "   al quitar o mover una sección, «Así saldrá tu clase» se pone al día");
c(BUILD.indexOf("var D = o.diapos && window.GP && window.GP.mazo && window.GP.mazo.vistaPrevia") > 0, "   (y está en la plantilla del build, no solo en el fichero generado)");
c(/if\(!forzar && document\.querySelector\('\.cfg-capa'\)\) return;/.test(fn("guiar")), "   la guía de NEBULA no se pinta encima de la rueda");
c(/\.cfg-capa,\.gpm-vp-grande\{--gpm-panel/.test(CSS) && /\.sgm-escala\{position:absolute;left:0;top:0;width:1200px;height:675px/.test(CSS), "   la piel: los colores de STARGATE y la escala de la miniatura");

console.log("\n  Batería 163 · " + (ok + fallos.length) + " comprobaciones, " + fallos.length + " fallos");
if (fallos.length) process.exit(1);
