/* GENERADO por _build_site.py desde motor.js (motor_simulador) — no editar a mano. La consola de ensayo: la misma
 * centralita contra un Firebase de mentira en memoria (assets/js/sim/firebase_sim.js). Nada sale del navegador. */
const localStorage = (() => { const L = window.localStorage, NO = /^sgEs(Docente|Referente|Recluta)$/;
  return { getItem: (k) => L.getItem(k), setItem: (k, v) => { if (!NO.test(k)) L.setItem(k, v); },
           removeItem: (k) => { if (!NO.test(k)) L.removeItem(k); } }; })();
/**
 * STARGATE · LA CENTRALITA
 * (10-oct · otra huella: la CDN guardó un 404 para la de 8822390741, pedida mientras se subía la web)
 *
 * Lo único de todo el sistema que habla con Firebase. Entra, lee, escribe y llama a las funciones
 * del servidor de GamificaPro. Nada más: la aritmética del tablero está en motor/tablero.js, que es
 * una función pura y por eso se puede probar sin red.
 *
 * 🔴 Esa separación es deliberada y es la que permite dormir tranquilo: aquí no hay ni una regla de
 * juego. Si algo de este fichero falla, falla la conexión; no se descuadra la economía de nadie.
 *
 * Se carga como módulo (`type="module"`) porque el SDK de Firebase se sirve así desde Google. Al
 * terminar deja `window.SG.MOTOR` y avisa con el evento `sg:motor` para que el resto de la web
 * —que son scripts normales— sepa que ya puede usarlo.
 */
import { initializeApp, deleteApp } from "./sim/firebase_sim.js?h=f26e209ab9";
import { getAuth, GoogleAuthProvider, signInWithPopup, signInWithCredential, signOut, onAuthStateChanged,
         connectAuthEmulator, reauthenticateWithPopup, signInAnonymously }
  from "./sim/firebase_sim.js?h=f26e209ab9";
import { getFirestore, doc, getDoc, setDoc, addDoc, updateDoc, deleteDoc, collection, query, where, getDocs, getCountFromServer, writeBatch, onSnapshot,
         deleteField, connectFirestoreEmulator, serverTimestamp }
  from "./sim/firebase_sim.js?h=f26e209ab9";
import { getFunctions, httpsCallable, connectFunctionsEmulator }
  from "./sim/firebase_sim.js?h=f26e209ab9";

/**
 * 7-oct · EL SDK DE CLIENTE DE GAMIFICAPRO (su docs/PLAN_CENTRALIZAR.md, fase 5): las semanas, `llamar` y `miPapel` vienen en
 * assets/js/mod-sdk.v1.<huella>.js (lo copia y fija _build_site.py → _traer_sdk, y va en el <head> de cada página que carga
 * motor/semanas.js). Esta centralita sigue igual por fuera (window.SG.MOTOR); por dentro, cada pieza pasa al SDK una a una,
 * solo si da EXACTAMENTE lo mismo (hay alumnado dentro).
 */
const SDK = window.GP_SDK;
if (!SDK || SDK.version !== "v1") throw new Error("[STARGATE] falta el SDK de GamificaPro (assets/js/mod-sdk.v1.*.js)");

/**
 * 🔴 EL LABORATORIO. Con esto, la batería 67 recorre la web entera contra el motor DE VERDAD —las
 * reglas de Firestore, las Cloud Functions, el mismo código que corre en producción— sin tocar
 * producción y sin ninguna cuenta real. Los emuladores de Firebase corren en la máquina de quien
 * prueba; aquí solo se les conecta.
 *
 * Tres cerrojos, y hacen falta los tres a la vez:
 *   1. la página se sirve desde 127.0.0.1 o localhost — en stargate.mistercuarter.es esto no existe;
 *   2. alguien ha puesto `window.SG_EMU = true` antes de cargar (lo hace la batería, por CDP);
 *   3. el proyecto pasa a llamarse `demo-stargate`. Firebase garantiza que un id que empieza por
 *      «demo-» NUNCA habla con servicios reales: si algún día se olvidara conectar un emulador, la
 *      petición fallaría contra un proyecto que no existe en vez de caer en el de verdad.
 *
 * Por qué no bastaba con el doble del motor de la batería 64: el doble contesta lo que yo le digo, y
 * así nunca iba a encontrar un fallo en una compra, un reto o una llamada a filas. Norberto lo
 * preguntó sin rodeos —«¿estás al 99 % de que no encontraré fallos tontos?»— y la respuesta honesta
 * era que no, precisamente por esto.
 */
// 10-oct (tanda 3 de GamificaPro PLAN_CENTRALIZAR) · abrir Firebase, el selector de cuentas y el candado del laboratorio son la
// pieza del motor `SDK.conectar` (GamificaPro sdk/conectar.js): hace exactamente lo de aquí (tests/sdk/conectar.test.ts, contra la
// copia de estas líneas). 🔴 El selector de cuentas SIEMPRE (`select_account`): sin él, Google entra en silencio con la última
// cuenta usada y quien tiene dos —el profesorado prueba con la suya de docente y con una de alumno— acaba dentro con la
// equivocada sin saberlo. Norberto lo sufrió en su primera prueba. `conservarConfig`: en el laboratorio, la configuración de
// verdad mezclada con lo de `demo-stargate`, como antes.
const WEB = SDK.conectar({
  mod: "stargate",
  region: "europe-west1",   // 19-oct · las funciones (GamificaPro docs/TRASLADO_FUNCIONES_EUROPA.md); sin esto, Iowa
  firebase: { initializeApp, getAuth, GoogleAuthProvider, signInWithPopup, signInWithCredential, signOut, getFirestore, getFunctions,
              connectAuthEmulator, connectFirestoreEmulator, connectFunctionsEmulator, signInAnonymously },
  config: window.SG_FIREBASE, emu: window.SG_EMU === true, conservarConfig: true,
  // (10-oct, noche · solo en el laboratorio: otros puertos de los emuladores si la batería los pone, para no quitarle el 8080 a
  // las pruebas del despliegue; fuera del laboratorio no cuenta, porque `emu` exige SG_EMU y 127.0.0.1)
  puertos: window.SG_EMU === true && window.SG_EMU_PUERTOS ? window.SG_EMU_PUERTOS : undefined,
});
const { EMU, app, auth, db, fns } = WEB;

// ------------------------------------------------------------------ la sesión
// 🔴 `undefined` es «todavía no sé» y `null` es «no hay nadie». Son dos cosas distintas y
// confundirlas es el error clásico aquí: Firebase tarda un instante en mirar si había sesión
// guardada, y preguntar antes de que conteste devuelve «no hay nadie» y manda a la puerta a quien
// ya estaba dentro.
let quien;
const esperando = [];
onAuthStateChanged(auth, u => {
  // 23-oct · LA SESIÓN SIN CUENTA es solo del ticket de invitado (ticket.html?invitado=1, que pone SG_INVITADO). En cualquier otra
  // página no es nadie (si no, la Nave o la consola verían a «alguien» sin correo). No se cierra desde aquí: Firebase comparte la
  // sesión entre pestañas y marcos del sitio, y la sesión en diferido que lleva el ticket dentro (o cualquier otra pestaña abierta)
  // se la cerraría al ticket a medio rellenar. La cierra el ticket al acabar (ticket.js → salirInvitado).
  if (u && u.isAnonymous && !window.SG_INVITADO) u = null;
  quien = u ? { uid: u.uid, correo: (u.email || "").toLowerCase(), nombre: u.displayName || "", foto: u.photoURL || "", sinCuenta: !!u.isAnonymous } : null;
  document.dispatchEvent(new CustomEvent("sg:sesion", { detail: quien }));
  while (esperando.length) esperando.shift()(quien);
  // 17-oct · las notas del docente fuera de lo que se proyecta (GamificaPro sdk/notas.js → mod_notas/{grupo}; solo el equipo docente)
  const NTS = window.GP && window.GP.notas;
  if (NTS && NTS.conectarFirestore) NTS.conectarFirestore(u && !u.isAnonymous ? { db, doc, setDoc, onSnapshot, serverTimestamp, deleteField, uid: u.uid, correo: (u.email || "").toLowerCase(), mod: "stargate" } : null);
});
const sesion = () => new Promise(ok => (quien !== undefined ? ok(quien) : esperando.push(ok)));

const entrar = () => WEB.entrar();
/** 23-oct · entrar SIN cuenta (Firebase anónimo): solo para el ticket de invitado; en otra página, onAuthStateChanged lo cierra. */
const entrarInvitado = () => WEB.entrarInvitado();
/**
 * Entrar como alguien, SIN ventana de Google: solo existe en el laboratorio (el SDK se niega fuera). El emulador de Auth acepta un
 * «token de Google» que es un JSON sin firmar —en producción esto sería imposible, y por eso no se exporta fuera del laboratorio—.
 */
const entrarComo = (correo, nombre) => WEB.entrarComo(correo, nombre);
async function salir() {
  // La marca de docente se va con la sesión: si no, quien cierre sesión seguiría entrando en la
  // zona del profesorado desde ese navegador.
  try { localStorage.removeItem("sgEsDocente"); localStorage.removeItem("sgEsRecluta"); } catch (e) {}
  await WEB.salir();
}

// ------------------------------------------------------------------ leer
// 🔴 Las colecciones de GamificaPro son comunes a TODOS los proyectos, así que el identificador
// del documento lleva el grupo por delante (`pruebas__A1`). Pero el tablero y la web entera hablan
// en identificadores de STARGATE (`A1`), y así se va a quedar: se traduce aquí, en la puerta, una
// sola vez. `docId` queda a mano para cuando haya que escribir.
const docs = async (col, campo, valor) => {
  const r = await getDocs(query(collection(db, col), where(campo, "==", valor)));
  return r.docs.map(d => {
    const x = d.data();
    return Object.assign({}, x, { id: x.stargateId || d.id, docId: d.id });
  });
};

/**
 * Todo lo que hace falta para pintar el tablero de un PER, en cuatro consultas paralelas.
 *
 * `conPrivados` añade una quinta ronda: la ficha privada de cada recluta (nombre, correo). Solo la
 * pide el profesorado, y Firestore solo se la da a quien tiene derecho — no es una cortesía de la
 * página, es una regla del servidor.
 */
async function leerPER(perId, conPrivados) {
  // 10-oct (noche) · «TODO ES TODO» (GamificaPro): el grupo entero, su equipo docente; el alumnado, su tarjeta (sin correos ni código)
  const p = await leerGrupo(perId);
  if (!p.exists()) throw new Error("No existe el grupo «" + perId + "»");
  const [misiones, campanas, recompensas, perfiles] = await Promise.all([
    docs("missions", "projectId", perId), docs("campaigns", "projectId", perId),
    docs("rewards", "projectId", perId), docs("student_profiles", "projectId", perId)
  ]);
  const datos = { proyecto: Object.assign({ id: p.id }, p.data()), misiones, campanas,
                  recompensas, perfiles, privados: {}, vales: [], catalogo: window.SG_CATALOGO };
  if (conPrivados) {
    datos.vales = await docs("purchased_vouchers", "projectId", perId);
    try { const pv = await getDoc(doc(db, "projects", perId, "privado", "stargate"));
          datos.privadoPER = pv.exists() ? pv.data() : {}; } catch (e) { datos.privadoPER = {}; }
    const fichas = await Promise.all(perfiles.map(async f => {
      try { const d = await getDoc(doc(db, "student_profiles", f.id, "privado", "datos"));
            return [f.id, d.exists() ? d.data() : {}]; } catch (e) { return [f.id, {}]; }
    }));
    fichas.forEach(([id, d]) => { datos.privados[id] = d; });
  }
  return datos;
}

const tablero = async (perId, conPrivados) =>
  window.SG.TABLERO.tablero(await leerPER(perId, conPrivados), !!conPrivados);

/**
 * 5-oct · EL MODO FANTASMA. Cuántas fichas de un grupo son del equipo docente jugando como recluta (`fantasma`): no son
 * alumnado y no cuentan en «reclutas a tu cargo». Contar no puede «excluir lo que no tiene el campo», así que se resta.
 * Si la cuenta falla, cero: antes del modo fantasma no había ninguno.
 */
async function fantasmasEn(perId) {
  try {
    return (await getCountFromServer(query(collection(db, "student_profiles"), where("projectId", "==", perId),
      where("fantasma", "==", true)))).data().count;
  } catch (e) { return 0; }
}

/** Los PER en los que figuro como docente, más los que son de demostración. */
/** Las dos cuentas que mandan siempre, leídas de donde viven (motor/paquete.js). */
// 28-sep · + Anita y Caridad (Norberto: «añade como referentes vitalicios»). Ser vitalicio NO es ser del Mando (buzon.js y
// las reglas: el Mando lee todo el buzón); eso sigue siendo solo de Norberto y la cuenta de CCD.
const REFERENTES_VITALICIOS = ["n.cuartero.10@gmail.com", "mutecdgami@gmail.com", "anita.feridouni@gmail.com", "caridadsierradaz@gmail.com"];
/** La misma cuenta que hace la sala del docente (clase.js `estadoPer`), en un solo sitio. */
function estadoDelPER(S) {
  S = S || {};
  // 15-sep · del catálogo (PUA 8, regular 15): aquí ponía 10 para el PUA, y un PUA salía «de 10 semanas» y seguía
  // «en marcha» dos semanas después de acabar
  const sem = ((window.SG_CATALOGO || {}).semanas) || {};
  const total = (S.tipo === "PUA") ? (sem.PUA || 8) : (sem.REGULAR || 15);
  let semana = null;
  // con las semanas congeladas del calendario del referente (motor/semanas.js)
  if (S.inicio) semana = SDK.semanas.semanaDelCurso(S.inicio, S.pausas);
  /**
   * 🔴 28-sep · EL FINAL DE UN GRUPO. Norberto: «para terminarlo del todo vamos a darle 20 semanas, pero un docente debe
   * poder recuperarlo fácilmente (hay estudiantes que suspenden y van a recuperación: pueden hacer retos en la semana 30)».
   *   · hasta la semana total + GRACIA (la 20 en REGULAR), sigue «en marcha» (fase «prorroga»: el curso ya ha terminado);
   *   · después, «pasado» (Grupos finalizados), salvo que su docente lo haya REABIERTO para recuperación hasta una fecha
   *     (`stargate.recuperacion.hasta`): mientras dure, «en marcha» (fase «recuperacion»), aunque sea la semana 30.
   */
  const GRACIA = 5;
  const rec = S.recuperacion && Number(S.recuperacion.hasta) > Date.now() ? Number(S.recuperacion.hasta) : 0;
  let estado;
  if (S.archivado && !rec) estado = "pasado";
  else if (semana == null) estado = "sin fecha";
  else if (semana < 1) estado = "por empezar";
  else estado = rec || semana <= total + GRACIA ? "en marcha" : "pasado";
  const fase = estado !== "en marcha" ? "" : rec && semana > total ? "recuperacion" : semana > total ? "prorroga" : "curso";
  return { semana: semana, estado: estado, total: total, archivado: !!S.archivado, fase: fase, recuperacionHasta: rec, cierreTotal: total + GRACIA };
}

/**
 * 10-oct (tanda 3) · LEER MIS GRUPOS es la pieza del motor `SDK.grupos` (GamificaPro sdk/grupos.js): los proyectos con mi correo en
 * `coTeacherEmails` que son de STARGATE (`modDe`, la detección del servidor), en orden (en marcha, por empezar, sin fecha y pasados:
 * así, cuando una pantalla elige un grupo por defecto, el primero ya es el correcto), con el equipo de cada uno, si soy referente
 * (ante un fallo de lectura, NO: equivocarse hacia dar menos permisos), cómo me llamo en él, cuántos reclutas hay (sin las fichas
 * fantasma) y las subidas de nota que esperan. Lo de STARGATE entra por opción: su calendario (`estadoDelPER`), la Academia (no es
 * un grupo de clase: solo si se pide por su nombre), las facciones (la tarjeta pinta el emblema del escuadrón de quien mira) y los
 * vitalicios. Da exactamente lo que daba esto antes (GamificaPro tests/sdk/grupos.test.ts, contra la copia del 10-oct).
 */
const GRUPOS = SDK.grupos.crear({ fs: { db, doc, getDoc, getDocs, collection, query, where, getCountFromServer } }, {
  mod: "stargate", modDe: SDK.sitio.modDe, fantasmas: true, cola: true,
  esVitalicio: c => REFERENTES_VITALICIOS.indexOf(c) >= 0,
  estado: x => estadoDelPER(x.stargate),
  filtro: (x, opc) => !x.stargate.academia || !!(opc && opc.academia),
  extra: p => ({ factions: p.factions || [] }),
});

async function misPERs(correo, opc) {
  correo = String(correo || "").toLowerCase();
  const mios = await GRUPOS.misGrupos(correo, opc);
  await Promise.all(mios.map(async x => {
    /**
     * 🔴 8-oct · «RECLUTAS A TU CARGO». Norberto: «a mi cargo son SOLO los escuadrones donde figuro como docente (además
     * de referente). No debes contar la clase fantasma ni los profesores de la academia». Ser referente de un grupo no
     * pone a nadie a tu cargo: cuentan las fichas de los escuadrones que llevas (`teacherName`, tu nombre aquí) o
     * compartes (tu correo en `assignedTeacherEmails`), menos los fantasmas. La DEMO (alumnado que no existe), la Nave Escuela y la Academia
     * (profesorado aprendiendo) no son clase: `deVerdad` las aparta de la suma.
     */
    x.misComandantes = x.factions.filter(fa => (x.miNombre && fa.teacherName === x.miNombre) ||
      (fa.assignedTeacherEmails || []).map(e => String(e).toLowerCase()).indexOf(correo) >= 0)
      .map(fa => fa.teacherName).filter(Boolean);
    x.deVerdad = !(Number(x.stargate.demoSemana) > 0) && !x.stargate.escuela && !x.stargate.academia;
    // (por `stargateProfe`, la llave de cada ficha con su Comandante: la misma que usa la pestaña Reclutas)
    const porEsc = await Promise.all(x.misComandantes.map(com => Promise.all([
      getCountFromServer(query(collection(db, "student_profiles"), where("projectId", "==", x.id), where("stargateProfe", "==", com))),
      getCountFromServer(query(collection(db, "student_profiles"), where("projectId", "==", x.id), where("stargateProfe", "==", com),
                               where("fantasma", "==", true))),
    ]).then(([t, fa]) => Math.max(0, t.data().count - fa.data().count)).catch(() => null)));
    x.aMiCargo = porEsc.some(n => n == null) ? null : porEsc.reduce((a, n) => a + n, 0);
  }));

  // 🔴 La marca que abre la puerta del profesorado. Se pone AQUÍ porque este es el único sitio donde
  // el servidor ha dicho que sí: si devuelve grupos, esta cuenta es docente de alguno. No es una
  // contraseña —no se puede teclear— y se borra al salir.
  try { if (mios.length) localStorage.setItem("sgEsDocente", "1"); } catch (e) {}
  // 🔴 Y la que enciende «Crear grupo» en el menú. Se escribe SIEMPRE —también a "0"— para que
  // quien deje de ser referente no arrastre el botón de la sesión anterior.
  // (15-sep · también quien está en el registro de referentes, aunque aún no lleve ningún grupo)
  const refGlobal = mios.some(x => x.soyReferente) || await referenteGlobal(correo);
  try { localStorage.setItem("sgEsReferente", refGlobal ? "1" : "0"); } catch (e) {}
  // 15-sep · y su conexión, para la página de Profesores del Mando (una vez por sesión del navegador)
  if (mios.length || refGlobal) anotarConexion().catch(() => {});
  // 🔴 Y se AVISA. El menú se pinta con el HTML, mucho antes de que el servidor diga quién eres, así
  // que sin este aviso el referente no veía «Crear grupo» hasta recargar la página — y nadie recarga
  // para ver si aparece un botón que no sabe que existe.
  try { document.dispatchEvent(new CustomEvent("sg:rol")); } catch (e) {}
  return mios;
}

// ------------------------------------------------------------------ escribir
/**
 * SEMBRAR UN PER. Lo que antes hacía el menú de la hoja de cálculo: crear el grupo entero.
 *
 * 10-oct · LO CREA EL SERVIDOR DE GAMIFICAPRO (`crearGrupoMod`, functions/modGrupos.js; el V6 del §1d de su PLAN_CENTRALIZAR),
 * como ya hace DPG. Esta web sigue armando el paquete con su catálogo (motor/paquete.js: es la piel) y el servidor lo escribe
 * TODO en una sola escritura: el proyecto, el equipo (`privado`), los retos, los planetas y la tienda con el álbum, con los ids
 * de siempre (`{grupo}__{id}` y las referencias entre documentos, como `conIdsDeDocumento`). Si el grupo ya existe, no escribe
 * nada; si algo falla, no queda un grupo a medio sembrar (antes iba en lotes, el proyecto el primero, y un corte lo dejaba a
 * medias). Y le pone la versión con la que nace (`modVersion`: la que diga la configuración de STARGATE, `versiones.nacen`).
 * 🔴 Con `nacen: 1` el grupo es EXACTAMENTE el de antes (más la marca `modVersion: 1`, que es lo mismo que no llevarla):
 * GamificaPro, tests/functions/mod-grupos-stargate.test.ts, con la copia de la función de antes contra esta.
 * Quién puede: el Mando, los vitalicios o un referente dado de alta (la misma puerta que crear.js enseña).
 */
async function sembrarPER(per, alAvanzar) {
  const yo = await sesion();
  if (!yo) throw new Error("Entra con tu cuenta de Google antes de crear un grupo");
  const cat = window.SG_CATALOGO;
  const paq = window.SG.PAQUETE.paquete(per, cat);
  const id = per.id;
  const avisa = t => { if (alAvanzar) alAvanzar(t); };
  const yaExiste = () => new Error("Ya existe un grupo con el identificador «" + id + "». Elige otro nombre.");

  // (10-oct, noche · un grupo de otro equipo ya no se deja leer: ese «no» también es «ya existe»)
  if (await getDoc(doc(db, "projects", id)).then((d) => d.exists(), (e) => { if (/permission|insufficient/i.test(String(e && (e.code || e.message)))) return true; throw e; })) throw yaExiste();

  avisa("Creando el grupo con sus " + paq.misiones.length + " retos, " + paq.campanas.length + " campañas y " +
        paq.recompensas.length + " recompensas y colección…");
  let r;
  try {
    r = await llamar("crearGrupoMod", { mod: "stargate", paquete: { id: id, proyecto: paq.proyecto, privado: paq.privado,
      misiones: paq.misiones, campanas: paq.campanas, recompensas: paq.recompensas } });
  } catch (e) {
    if (e && e.codigo === "already-exists") throw yaExiste();
    throw e;
  }
  avisa("Listo");
  // 🔴 Devuelve TAMBIÉN el código de acceso. Si solo devolviera el id, la consola daría el enlace de
  // alistamiento sin él y nadie podría entrar — el referente repartiría una puerta cerrada.
  return { id: id, codigo: (r && r.codigo) || paq.proyecto.joinCode || "" };
}

/**
 * ¿LO LLEVA YA ALGUIEN DEL GRUPO? Norberto (13-sep): «dos estudiantes NO pueden tener el mismo alias;
 * si un estudiante escoge un alias en uso, el sistema lo rechaza, PUNTO». Sin mayúsculas ni tildes:
 * «halo» y «Haló» son el mismo. Lo usan los dos sitios donde se pone un alias: el alistamiento y la
 * corrección de la ficha desde el puesto de mando. `excepto` es quien lo pide (su propia ficha no cuenta).
 *
 * 7-oct · DEL SDK DE GAMIFICAPRO (GP_SDK.alistarse, paso 4): LA CLAVE DE LA RESERVA (la MISMA cuenta que hacen las reglas,
 * `aliasClave` en firestore.rules: `lower()` solo baja la A-Z —la «Ó» de «Olga Órbita», 13-sep— y las tildes se quitan en
 * mayúscula y en minúscula), la reserva DENTRO del lote que escribe la ficha (las reglas no dejan una sin la otra) y quién lo
 * lleva: su reserva y, si es de antes del registro de alias, su ficha. Aquí quedan los textos de STARGATE.
 */
const aliasEnUso = (alias) => "«" + alias + "» ya lo lleva alguien de tu grupo. Elige otro alias (o pulsa el dado para que te sugiera uno).";
const TEXTOS_ALIAS = { sinSesion: "Entra con tu cuenta antes de alistarte", ocupado: aliasEnUso, sinFicha: "Esa ficha ya no está" };
const aliasOcupado = (perId, alias, excepto) => ALISTARSE.ocupado(perId, alias, excepto);

/**
 * ALISTARSE. Abre la ficha del recluta y le da su insignia de Reclutamiento.
 *
 * 🔴 La ficha nace A CERO y así tiene que ser: la regla de Firestore lo exige (`naceEnCero`), y por
 * un buen motivo — sin eso, cualquiera podía crearse un segundo perfil con 999.999 de experiencia,
 * porque al CREAR no se miraba la economía. Los 100 xp y los 20 créditos del alistamiento los da el
 * servidor después, completando la misión H1, que es el único camino por el que entra dinero.
 */
/**
 * 5-oct-2026 · EL MODO FANTASMA. Norberto: «muchos docentes quieren una cuenta de alumno para ponerse en la piel de sus
 * estudiantes y hacer los retos antes que ellos… un estudiante como cualquier otro, pero oculto para los demás». Quien
 * está en el equipo docente de un grupo (su dueño o un correo de `coTeacherEmails`) y se alista en él, se alista en modo
 * fantasma: juega todo, pero no sale en rankings, sorteos, medias, la sesión ni el Zoco, y no gasta existencias (lo
 * decide el servidor: GamificaPro, `fantasma` en la ficha). Las reglas solo dejan nacer fantasma a quien es del equipo,
 * y la marca no se quita nunca («una vez fantasma, siempre fantasma»).
 */
function esDelEquipoDe(proy, yo) {
  if (!proy || !yo) return false;
  // (con uid: en la demo del alistamiento no hay ni uid ni titular, y «undefined === undefined» la hacía pasar por fantasma)
  if (yo.uid && (proy.teacherId === yo.uid || proy.ownerId === yo.uid)) return true;
  const c = String(yo.correo || "").toLowerCase();
  return !!c && (proy.coTeacherEmails || []).some(e => String(e || "").toLowerCase() === c);
}
/** Pasar a fantasma la ficha que ya tenías en un grupo donde eres del equipo docente (no se deshace). */
const pasarAFantasma = (perId) => llamar("stargateFantasma", { projectId: perId });
/**
 * 30-nov · TU NOMBRE DE COMANDANTE EN UN GRUPO (la lista privada del equipo). Norberto: «si me meto como fantasma, aparezco en el
 * escuadrón de los Yunques, no en el mío. Sale la docente Anita y debería verme a mí». El fantasma elegía Comandante como un
 * recluta más (y nada lo marcaba): al alistarse, alistarse.js marca el suyo con esto. "" si no se sabe.
 */
async function miNombreDeComandante(perId) {
  const yo = await sesion(); if (!yo || !perId) return "";
  const c = String(yo.correo || "").toLowerCase(); if (!c) return "";
  try {
    const pv = await getDoc(doc(db, "projects", perId, "privado", "stargate"));
    const eq = (pv.exists() ? pv.data().docentes : null) || [];
    const m = eq.filter(d => String((d && d.correo) || "").toLowerCase() === c)[0];
    return (m && m.nombre) || "";
  } catch (e) { return ""; }
}

async function alistar(perId, datos, alAvanzar) {
  const yo = await sesion();
  if (!yo) throw new Error(TEXTOS_ALIAS.sinSesion);
  // (10-oct, noche · quien se alista lee la tarjeta del grupo; si es de su equipo docente, el grupo entero: `esDelEquipoDe`)
  const p = await leerGrupo(perId);
  if (!p.exists()) throw new Error("No existe el grupo «" + perId + "»");
  const proy = p.data();

  // El escuadrón sale del Comandante elegido: quien elige profe, hereda bando.
  const escuadron = (proy.factions || []).filter(f =>
    f.teacherName === datos.comandante ||
    (f.assignedTeacherEmails || []).indexOf(String(datos.comandante || "").toLowerCase()) >= 0)[0] || null;

  /**
   * 🔴 13-sep · UN ALIAS, UNA PERSONA. Nada impedía que dos reclutas del mismo grupo se llamaran
   * igual, y la Nave averiguaba «cuál de las filas del tablero soy yo» POR EL ALIAS: el segundo
   * «Halo» veía la Nave del primero —su experiencia, sus héroes— sin que nadie se enterara. Lo
   * destapó el laboratorio. La Nave ya empareja por la ficha; y aquí se pide otro alias, porque en
   * el ranking dos «Halo» tampoco se distinguen. Sin mayúsculas ni tildes: «halo» y «Haló» son el mismo.
   *
   * 7-oct · lo hace el SDK de GamificaPro (GP_SDK.alistarse): mira si el alias está libre, escribe la ficha A CERO y la
   * reserva de su alias en el MISMO lote, lo privado aparte y la insignia de Reclutamiento por el servidor. Lo de STARGATE va
   * aquí: el escuadrón, el Comandante, el avatar, el modo fantasma, los textos y los pasos que se enseñan.
   */
  const PASOS = { ficha: "Abriendo tu ficha…", privado: "Guardando tus datos…", alta: "Entregando tu insignia…" };
  await ALISTARSE.alistar(perId, {
    alias: datos.alias, textos: TEXTOS_ALIAS,
    unaVez: false,                 // (quien ya tiene ficha en el grupo no llega aquí: lo mira la pantalla)
    alAvanzar: (paso) => { if (alAvanzar && PASOS[paso]) alAvanzar(PASOS[paso]); },
    ficha: {
      hubCustomization: {},
      squadId: escuadron ? escuadron.id : null, factionId: escuadron ? escuadron.id : null,
      stargateProfe: datos.comandante || "", stargateAvatar: datos.avatar || null,
      stargateBio: datos.bio || "",
      // 5-oct · del equipo docente → nace fantasma (ver esDelEquipoDe)
      ...(esDelEquipoDe(proy, yo) ? { fantasma: true } : {})
    },
    // 🔴 El nombre y el correo NO van en la ficha: van a `privado/datos`, que solo leen el propio
    // alumno y su equipo docente. La ficha la lee cualquiera con sesión —la necesitan el ranking y el
    // salón de la fama—, y ahí dentro un nombre real es un nombre real a la vista de todos.
    privadoObligatorio: true,
    privado: (y) => ({
      firstName: datos.nombre || "", lastName: datos.apellidos || "",
      email: datos.correo || y.correo, bitacora: datos.bitacora || "", bio: datos.bio || "",
      // 5-oct-2026 · lo que firmó al alistarse (la casilla de la política de privacidad): versión y momento. Va aquí, en lo
      // privado, que el alumno ya puede escribir: sin reglas nuevas que desplegar
      ...(datos.consentimiento && datos.consentimiento.v ? { consentimiento: { v: String(datos.consentimiento.v), t: Number(datos.consentimiento.t) || Date.now() } } : {})
    }),
    // Que falle la insignia (H1) no deja a nadie sin alistar: la ficha ya existe y el profesorado puede otorgar el reto a
    // mano. Mejor dentro sin insignia que fuera con un error.
    misionAlta: "H1",
  });
  return escuadron;
}

// ------------------------------------------------------------------ el puesto de mando
/** Cambiar los ajustes de un grupo. Lo público y lo privado van a sitios distintos, como siempre. */
async function guardarAjustes(perId, publico, privado) {
  if (publico && Object.keys(publico).length) await updateDoc(doc(db, "projects", perId), publico);
  if (privado && Object.keys(privado).length)
    await setDoc(doc(db, "projects", perId, "privado", "stargate"), privado, { merge: true });
}

/**
 * EL CALENDARIO DEL REFERENTE (13-sep): el grupo (semana 1, semanas congeladas, capítulos abiertos
 * antes y los cierres) y las fechas que cuelgan de la semana —planetas y Mercado—, en UNA escritura:
 * o se mueve todo o no se mueve nada. Nunca un grupo con el cierre nuevo y el Mercado viejo.
 * `escribir`: [[colección, id, campos], …] (la consola solo manda documentos que existen).
 */
async function guardarCalendario(perId, publico, escribir) {
  const lote = writeBatch(db);
  lote.update(doc(db, "projects", perId), publico);
  (escribir || []).forEach(([col, id, datos]) => lote.update(doc(db, col, id), datos));
  await lote.commit();
}

// La fuente que el motor acepta para un movimiento hecho por el profesorado. No es decorativo:
// `applyXpDelta` rechaza cualquier nombre que no esté en su lista, y con razón — así nadie puede
// colar experiencia disfrazándola de otra cosa.
const AJUSTE_DOCENTE = "teacher_resource_adjustment";

/**
 * OTORGAR un reto a mano. Lo que hacía «otorgar» en la hoja: el profesorado da por bueno algo que
 * vio en clase y que el alumno no registró.
 *
 * 🔴 NO va por `completeMission`. Esa función exige que el perfil sea del que llama —«ese perfil no
 * es tuyo»— y hace bien: una misión la completa quien la hace. Lo del docente es otra cosa y tiene
 * su propio camino: `applyXpDelta` mueve la experiencia y los créditos dejando asiento en el libro,
 * y la lista de retos la escribe el docente, que sí puede. Un regalo sin registro es un descuadre
 * esperando a que alguien pregunte.
 */
async function otorgarReto(perId, fichaId, retoId) {
  // 5-oct · lo hace el servidor de GamificaPro (`modOtorgarReto`): paga, marca, sella, pone la insignia y lo apunta como
  // validado a mano (no gasta hueco del tope) en UNA transacción. Antes eran dos pasos: si fallaba el segundo, el reto
  // quedaba pagado y sin marcar, y se podía volver a pagar. (7-oct · la petición, de GP_SDK.retos)
  return RETOS.otorgar(perId, fichaId, retoId);
}

/**
 * ANULAR un reto. Se quita de la lista y se descuenta lo que dio.
 *
 * 🔴 El descuento va por `applyXpDelta` (con su asiento en el libro) y la lista por escritura
 * directa del docente, que sí puede. Quitar el reto sin quitar la experiencia dejaría a alguien con
 * xp que no se corresponde con nada: el clásico «tiene 300 puntos y ninguna misión».
 */
async function anularReto(perId, fichaId, retoId, motivo) {
  /**
   * 🔴 12-sep · AHORA LO HACE EL SERVIDOR (`stargateAnularReto`), y para los dos casos.
   *
   * Antes esto llamaba a `applyXpDelta` con el origen del docente y luego escribía
   * `completedMissionIds` desde el navegador. Para un DOCENTE funcionaba. Para un ALUMNO —que lo
   * usa en «↩︎ No lo he hecho todavía»— las dos cosas eran imposibles: el servidor rechaza ese
   * origen a quien no es docente y las reglas le prohíben tocar su propia economía. El botón que
   * Norberto marcó como IMPORTANTE fallaba siempre. Lo destapó el laboratorio.
   *
   * Y de paso cierra la trampa «marcar → cobrar → gastar → deshacer»: el alumno solo puede deshacer
   * mientras conserve los créditos del reto. El servidor devuelve cuánto no pudo retirar cuando
   * anula un docente, para que la consola se lo diga.
   */
  try {
    // (7-oct · la petición, de GP_SDK.retos: el porqué, cortado a 200 como lo corta el servidor)
    return await RETOS.anular(perId, fichaId, retoId, motivo);
  } catch (e) {
    // 🔴 PLAN B mientras la función no esté desplegada en producción: el camino viejo, que para un
    // DOCENTE funciona (a un alumno el servidor se lo seguirá negando, como hasta hoy). Sin esto,
    // subir la web antes que la función le rompería al profesorado su «quitar reto».
    // (7-oct · «sin desplegar» POR CÓDIGO, del SDK: un «no» con texto del servidor, aunque no lleve tildes —«No existe el
    // reto»—, ya no se toma por función sin desplegar ni manda al camino viejo)
    if (!SDK.errores.sinDesplegar(e)) throw e;
    // 10-oct · un grupo de la versión definitiva (`economiaSoloServidor`, GamificaPro PLAN_CENTRALIZAR §1d) no tiene plan B: sus
    // reglas no dejan al docente tocar la economía a mano. Los grupos de siempre (per-16450), como siempre.
    if (SDK.sitio.tiene(await proyectoDe(perId), "economiaSoloServidor")) throw e;
    return anularRetoViejo(perId, fichaId, retoId, motivo);
  }
}
/**
 * 🔴 17-sep · UN MENSAJE DEL COMANDANTE AL RECLUTA, al validar o anular un reto desde su ficha. Norberto: «imagina que ha
 * puesto un enlace incorrecto: se desmarca la misión y se da una razón al estudiante». Sin el porqué, un reto que
 * desaparece parece un fallo de la web, y acaba en un correo.
 *
 * Va a `notifications`, la bandeja que GamificaPro ya tiene (sus reglas: la crea cualquiera con sesión; la lee y la
 * marca como leída solo su destinatario). Con `stargate` dentro, para que la Nave distinga los suyos de los del motor.
 */
async function avisarRecluta(perId, userId, { reto = "", accion = "", texto = "", de = "", titulo = "", regalo = null } = {}) {
  if (!userId) throw new Error(TEXTOS_RETOS.sinDestino);
  const t = String(texto || "").trim().slice(0, SDK.retos.TOPES.aviso);
  const tit = titulo || (accion === "anulado" ? "Tu Comandante ha anulado el reto " + reto
                                              : accion === "validado" ? "Tu Comandante ha validado el reto " + reto
                                              : accion === "regalo" ? "Un regalo de tu Comandante" : "Mensaje de tu Comandante");
  const sg = { reto: String(reto || ""), accion: String(accion || ""), de: String(de || "").slice(0, 80) };
  /**
   * 17-sep · EL REGALO, EN SU PANTALLA (Norberto: «cuando doy el premio, en la pantalla del estudiante no aparece nada…
   * debemos hacer que al otorgar la recompensa le salte automáticamente el sobre o lo que haya ganado»). Lo que ha
   * ganado va aquí mismo, para que la Nave lo abra carta a carta al momento (o al entrar, si no estaba conectado).
   */
  if (regalo) sg.regalo = {
    tipo: String(regalo.tipo || ""), xp: Number(regalo.xp) || 0, creditos: Number(regalo.creditos) || 0,
    participaciones: Number(regalo.participaciones) || 0,
    piezas: (regalo.piezas || []).slice(0, 10).map(p => ({ clave: String(p.clave || ""), tipo: String(p.tipo || ""),
      nombre: String(p.nombre || "").slice(0, 80), rareza: String(p.rareza || "") }))
  };
  // (7-oct · lo escribe GP_SDK.retos: la bandeja de GamificaPro, con la marca de STARGATE en su campo)
  return RETOS.avisar(perId, userId, { accion, titulo: tit, texto: t, campo: "stargate", marca: sg }, TEXTOS_RETOS);
}
/**
 * 🔴 20-sep · LA CREDENCIAL DE LA SESIÓN, para lo poco que vive FUERA de Firestore: el lector del ticket de
 * salida (una hoja de Google con su Apps Script). Ese lector ya no contesta a cualquiera: se le manda este
 * token y él le pregunta a Firebase si vale. Vacío si no hay nadie identificado (y entonces no se lee nada).
 */
async function credencial() {
  const u = auth.currentUser;
  if (!u || !u.getIdToken) return "";
  try { return await u.getIdToken(); } catch (e) { return ""; }
}
/** La Nave, a la escucha de los mensajes sin leer de su Comandante en este grupo (en directo, como la llamada a filas). */
function vigilarMensajes(perId, alCambiar) {
  const u = auth.currentUser;
  return RETOS.vigilarAvisos(perId, "stargate", alCambiar, u && u.uid);
}
async function mensajeLeido(id) { await RETOS.avisoLeido(id); }
/**
 * 29-oct · LOS MENSAJES ANTERIORES (GamificaPro sdk/retos.js → historialAvisos). «Entendido» solo marca el aviso como leído (nunca se
 * borra), pero la Nave no enseñaba los leídos: quien le daba sin querer no tenía dónde volver a leerlo (le pasó a una estudiante de
 * DPG1). Los últimos 30 de este grupo con la marca `stargate` (los del Comandante y los de NEBULA), leídos o no, el último arriba.
 */
async function historialMensajes(perId) { return RETOS.historialAvisos(perId, "stargate", 30); }
/**
 * 7-oct · LOS MENSAJES DE NEBULA, EN LA CONSOLA. Norberto: «que no te hagas pasar por el docente, sino como NEBULA. Ese mensaje
 * debe aparecer al profesor responsable y al estudiante». Los escribe el servidor de GamificaPro (functions/modMensajes.js): al
 * recluta, con la marca `stargate` (lo ve en su Nave como los demás); a su Comandante, otro aparte, con `modSistema.para ==
 * 'docente'` y sin la marca. Esto escucha los segundos, sin leer, de este grupo (lo mismo que `GP_SDK.retos.vigilarAvisosDelSistema`
 * del paquete e76a4498c2; aquí, con el fijado, hasta que la web lo fije).
 */
function vigilarMensajesDelSistema(perId, alCambiar) {
  const u = auth.currentUser;
  const suyo = (x) => !!(x && x.modSistema && x.modSistema.voz && x.modSistema.para === "docente");
  return RETOS.vigilarAvisos(perId, null, (l) => alCambiar(l.filter(suyo)), u && u.uid);
}

async function anularRetoViejo(perId, fichaId, retoId, motivo) {
  const [mi, ficha] = await Promise.all([
    getDocs(query(collection(db, "missions"), where("projectId", "==", perId), where("stargateId", "==", retoId))),
    getDoc(doc(db, "student_profiles", fichaId))
  ]);
  if (mi.empty) throw new Error("Ese reto no existe en este grupo: " + retoId);
  if (!ficha.exists()) throw new Error("No encuentro la ficha");
  const m = mi.docs[0], d = ficha.data();
  if ((d.completedMissionIds || []).indexOf(m.id) < 0) throw new Error("Ese reto no lo tenía registrado");
  await llamar("applyXpDelta", {
    projectId: perId, studentProfileId: fichaId, userId: d.userId,
    deltaXp: -Number(m.data().points || 0), deltaCoins: -Number(m.data().coinsReward || 0),
    source: AJUSTE_DOCENTE, details: "Anulado: " + retoId + (motivo ? " · " + motivo : "")
  });
  const sellos = Object.assign({}, d.missionTimestamps || {}); delete sellos[m.id];
  await updateDoc(doc(db, "student_profiles", fichaId), {
    completedMissionIds: (d.completedMissionIds || []).filter(x => x !== m.id),
    missionTimestamps: sellos
  });
  return { ok: true };
}

/**
 * PASAR TODO EL ALUMNADO de un docente a otro. Pasa de verdad —un docente se va a mitad de curso—
 * y a mano son doscientas fichas.
 *
 * Cambia el Comandante y el escuadrón de un golpe: quien se queda hereda el grupo entero.
 */
/**
 * 🔴 28-sep · LAS SUSTITUCIONES (bajas, docentes que llegan tarde). Norberto: «si un docente se añade más adelante o coge la
 * baja uno actual y hay que sustituirlo (algo que ocurre muchísimo), no hay manera de ajustarlo». El docente y su escuadrón
 * solo se unen por el NOMBRE (factions[].teacherName), y nada lo cambiaba. Aquí, de un golpe:
 *   pasarEscuadron(per, de, a, correoA) → el escuadrón (o escuadrones) de «de» pasan a «a», con todo su alumnado;
 *   escuadronNuevo(per, a, correoA)     → «a» estrena un escuadrón del catálogo que el grupo aún no usa (para alumnado nuevo).
 * Lo que cuelga del nombre (el ticket de salida, la sesión, el alistamiento) lo sigue solo: todo lee el Comandante de la ficha.
 */
async function pasarEscuadron(perId, deNombre, aNombre, aCorreo, soloId) {
  if (!deNombre || !aNombre || deNombre === aNombre) throw new Error("Elige a quién pasa.");
  const ref = doc(db, "projects", perId), P = (await getDoc(ref)).data() || {};
  const correo = String(aCorreo || "").trim().toLowerCase();   // (2-oct · un espacio al final dejaba a María del Mar sin su escuadrón)
  let tocadas = [];
  const facc = (P.factions || []).map(function (f) {
    if (f.teacherName !== deNombre || (soloId && f.id !== soloId)) return f;
    tocadas.push(f.id);
    return Object.assign({}, f, { teacherName: aNombre, assignedTeacherEmails: correo ? [correo] : [] });
  });
  if (tocadas.length) await updateDoc(ref, { factions: facc });
  // su alumnado: el de su nombre (y, si se pasa un escuadrón concreto, solo el de ese escuadrón)
  const q = await getDocs(query(collection(db, "student_profiles"), where("projectId", "==", perId), where("stargateProfe", "==", deNombre)));
  const lote = writeBatch(db); let n = 0;
  q.docs.forEach(function (d) { const x = d.data(); if (soloId && (x.squadId || x.factionId) !== soloId) return;
    lote.update(d.ref, { stargateProfe: aNombre }); n++; });
  if (n) await lote.commit();
  return { escuadrones: tocadas.length, reclutas: n };
}
/** Codocencia: otra persona comparte el escuadrón de «deNombre» (entra en su lista de correos; el alumnado no cambia). */
async function apoyarEscuadron(perId, deNombre, correo) {
  correo = String(correo || "").trim().toLowerCase(); if (!correo) throw new Error("Falta su correo.");
  const ref = doc(db, "projects", perId), P = (await getDoc(ref)).data() || {};
  const facc = (P.factions || []).map(function (f) { if (f.teacherName !== deNombre) return f;
    const L = (f.assignedTeacherEmails || []).filter(function (x) { return x !== correo; }).concat([correo]); return Object.assign({}, f, { assignedTeacherEmails: L }); });
  await updateDoc(ref, { factions: facc });
}
async function escuadronNuevo(perId, aNombre, aCorreo) {
  const ref = doc(db, "projects", perId), P = (await getDoc(ref)).data() || {};
  const usadas = (P.factions || []).map(function (f) { return f.id; });
  const cat = ((window.SG_CATALOGO || {}).escuadrones) || [];
  const e = cat.filter(function (x) { return usadas.indexOf(x.clave) < 0; })[0];
  if (!e) throw new Error("No quedan escuadrones libres en el catálogo.");
  const f = { id: e.clave, name: e.nombre, score: 0, assignedTeacherEmails: aCorreo ? [String(aCorreo).trim().toLowerCase()] : [],
              teacherName: aNombre, lema: e.lema, origen: e.origen, imageUrl: e.emblema };
  await updateDoc(ref, { factions: (P.factions || []).concat([f]) });
  return f;
}
async function traspasar(perId, deNombre, aNombre) {
  const p = await getDoc(doc(db, "projects", perId));
  const destino = (p.data().factions || []).filter(f => f.teacherName === aNombre)[0] || null;
  const r = await getDocs(query(collection(db, "student_profiles"),
    where("projectId", "==", perId), where("stargateProfe", "==", deNombre)));
  let n = 0;
  for (let i = 0; i < r.docs.length; i += 200) {
    const lote = writeBatch(db);
    r.docs.slice(i, i + 200).forEach(d => {
      lote.update(d.ref, { stargateProfe: aNombre,
        squadId: destino ? destino.id : null, factionId: destino ? destino.id : null });
      n++;
    });
    await lote.commit();
  }
  return n;
}

/**
 * 16-sep · CAMBIAR DE COMANDANTE A UNA SOLA PERSONA. Lo mismo que `traspasar`, pero de uno en uno: alguien que eligió
 * al docente equivocado al alistarse, o un reparto de grupos. Cambia Comandante y escuadrón de una vez, y todo lo suyo
 * (retos, créditos, colección) va con la persona, no con el escuadrón.
 */
async function cambiarComandante(perId, fichaId, aNombre) {
  const p = await getDoc(doc(db, "projects", perId));
  const destino = ((p.data() || {}).factions || []).filter(f => f.teacherName === aNombre)[0] || null;
  if (!destino) throw new Error("Ese Comandante no tiene escuadrón en este grupo");
  const ficha = await getDoc(doc(db, "student_profiles", fichaId));
  if (!ficha.exists() || ficha.data().projectId !== perId) throw new Error("Esa ficha no es de este grupo");
  await updateDoc(ficha.ref, { stargateProfe: aNombre, squadId: destino.id, factionId: destino.id });
  return { ok: true };
}

/**
 * 8-oct · LA RUEDA DENTADA DE LA NAVE: EL ESTUDIANTE SE CAMBIA ÉL MISMO DE COMANDANTE. Norberto: «un estudiante debería poder
 * cambiar su alias, frase, escribir su bitácora, cambiar comandante, personaje… la rueda dentada es universal». No escribe la
 * ficha (las reglas ya no le dejan tocar `stargateProfe` ni el escuadrón en un grupo de mod): lo hace el servidor del motor de
 * GamificaPro, `modComandante` (GP_SDK.equipo.cambiarComandante), que lleva el escuadrón con el Comandante y deja asiento para
 * la guardia. → { ok, movidos, escuadron… }. `cambiarComandante` (arriba) sigue siendo la del profesorado (consola).
 */
async function cambiarMiComandante(perId, comandante) {
  return EQUIPO.cambiarComandante(perId, String(comandante || "").trim());
}

/**
 * 8-oct · SU FRASE (la que escribió al alistarse: «Dos líneas sobre tu personaje», que ve la clase al pulsar su nombre en el
 * tablero). Va a los dos sitios donde la dejó el alistamiento: `stargateBio` en la ficha (la lee el tablero público) y `bio`
 * en lo privado (la lee el tablero del profesorado primero). Hasta 280 letras, como al alistarse; vacía, se quita.
 */
async function guardarFrase(fichaId, texto) {
  const bio = String(texto || "").trim().slice(0, 280);
  await updateDoc(doc(db, "student_profiles", fichaId), { stargateBio: bio });
  await setDoc(doc(db, "student_profiles", fichaId, "privado", "datos"), { bio }, { merge: true });
  return { ok: true, bio };
}

/**
 * Resolver un vale de la cola de nota.
 *
 * 🔴 Ojo a una diferencia con el sistema viejo, y es a mejor: aquí los créditos se cobran AL PEDIR
 * y se devuelven si se deniega. Antes se cobraban al conceder, y mientras tanto ese saldo seguía
 * disponible — se podía pedir dos subidas de nota con dinero para una sola.
 */
async function resolverVale(valeId, aprobar, mensaje) {
  // 5-oct · lo decide el servidor de GamificaPro (`modVale`): una sola vez, devolviendo lo pagado al denegar y con el
  // suceso en el libro. Antes, tres escrituras desde este navegador y sin rastro. (7-oct · la petición, de GP_SDK.economia)
  return ECONOMIA.resolverVale(valeId, aprobar, mensaje);
}

/**
 * Los campos que hay que traducir al guardar: el identificador del documento lleva el grupo por
 * delante.
 *
 * 🔴 `missionIds` de una campaña es el caso que casi se cuela. El motor comprueba si una campaña
 * está completa mirando si sus `missionIds` están en `completedMissionIds` del alumno — y ahí dentro
 * viven identificadores de DOCUMENTO. Con los cortos, la comparación no casa nunca: el bonus de
 * planeta no se concedería jamás, y sin un solo error por ninguna parte.
 */
function conIdsDeDocumento(per, x) {
  // 🔴 `id: undefined` NO es un capricho. GamificaPro lee sus documentos con
  // `{ id: doc.id, ...doc.data() }`, así que un campo `id` DENTRO del documento pisa el
  // identificador real y todo el motor empieza a hablar de «A1» donde el documento se llama
  // «grupo__A1». El síntoma fue de los peores: la misión se registraba bien y a continuación la
  // función reventaba con un «INTERNAL» mudo al cerrar la campaña del planeta.
  const out = { projectId: per, stargateId: x.id };
  const doc_ = s => per + "__" + s;
  if (Array.isArray(x.missionIds)) out.missionIds = x.missionIds.map(doc_);
  if (Array.isArray(x.optionalMissionIds)) out.optionalMissionIds = x.optionalMissionIds.map(doc_);
  if (Array.isArray(x.rewardItemIds)) out.rewardItemIds = x.rewardItemIds.map(doc_);
  if (x.consumeEffects && x.consumeEffects.lootBox)
    out.consumeEffects = Object.assign({}, x.consumeEffects, { lootBox: { items:
      x.consumeEffects.lootBox.items.map(i => Object.assign({}, i, { rewardId: doc_(i.rewardId) })) } });
  if (x.campaignId) out.campaignId = doc_(x.campaignId);
  if (x.unlockWhenCampaignComplete) out.unlockWhenCampaignComplete = doc_(x.unlockWhenCampaignComplete);
  // 14-sep · la participación de un sorteo apunta al documento de su premio
  if (x.linkedItemId) out.linkedItemId = doc_(x.linkedItemId);
  return out;
}

/**
 * Las funciones del servidor (GP_SDK.llamador): devuelve `data`, y si falla, el MISMO error de Firebase (code y message de
 * siempre) con marcas por código (`codigo`, `delServidor`, `sinDesplegar`). 7-oct · y desde los pasos 4-11, los caminos «mientras
 * no esté desplegado» de esta centralita miran el del SDK, POR CÓDIGO (`sinDesplegar`, más abajo): un «no» del servidor sin
 * tildes («No existe el reto») ya no se toma por función sin desplegar (batería 138).
 */
const llamar = SDK.llamador(nombre => httpsCallable(fns, nombre));
/**
 * 11-nov · DE DÓNDE ES CADA CUAL (GamificaPro, pieza `origen`; lo que se pregunta y cuándo, assets/js/origen-sg.js con GP.origen).
 * `mapaEscuchar` escucha el mapa del grupo, `mod_mapa/{grupo}`: UN documento con el punto de cada ficha (sin edad), para el globo de
 * la Llamada a filas: una lectura para toda la sala, ninguna por recluta. Lo mismo que DPG (web-camino, motor.js).
 */
const mapaEscuchar = (perId, cb, alFallar) => onSnapshot(doc(db, "mod_mapa", String(perId)),
  (s) => cb((s.exists() && s.data().puntos) || {}), (e) => { if (alFallar) alFallar(e); });
/**
 * 7-oct · ¿QUÉ PAPEL TENGO? (GP_SDK.papel → la callable `miPapel`): lo que dice el servidor de quien ha entrado, con las personas
 * que Norberto da de alta en la app. Una pregunta por cuenta (la guarda por uid). → { vitalicio, mando } en STARGATE. Nadie lo usa aún: la web sigue
 * con REFERENTES_VITALICIOS, que también sirve para marcar a OTRAS personas (el equipo de un grupo). Cambiarlo, en una pausa.
 */
const papel = SDK.papel(llamar);
async function miPapel() {
  const yo = await sesion();
  if (!yo) return { vitalicio: false, mando: false };
  return SDK.papelDe(await papel.miPapel(yo.uid), "stargate");
}

/**
 * 7-oct · LOS PASOS 4-11 DEL SDK DE GAMIFICAPRO (su docs/PLAN_CENTRALIZAR.md, fase 5): cada pieza recibe las funciones de esta
 * centralita —las de Firestore, `llamar` y la sesión— y no importa Firebase ni lleva piel. En motor_sim.js (la consola de
 * ensayo) son las del Firebase de mentira; en el laboratorio, las del emulador. Los textos, los campos y las colecciones de
 * STARGATE se los pone cada función de aquí. Se demuestra que da lo mismo en la batería 138.
 */
/*
 * 8-oct (tanda 2 de «adelantar lo de Navidad», GamificaPro PLAN_CENTRALIZAR) · DÓNDE VA CADA COSA DE UN GRUPO: `SDK.sitio`, con
 * los datos de su proyecto (los de `projects/{grupo}`, leídos una vez). El alias, las reflexiones, los comentarios, el Zoco y los
 * tratos de STARGATE están ya en `mod_alias`, `mod_reflexiones`, `mod_comentarios`, `mod_zoco` y `mod_tratos` (el mapa de
 * GamificaPro: `pasadaPara`), en todos los grupos; lo de antes sigue también en las viejas hasta contraer (se borra en las dos).
 * Lo leído vuelve como lo daban las viejas (`leer`: sin el `mod` ni lo del espejo). Lo mismo que hace la web de DPG.
 */
const PROYECTOS = new Map();
function proyectoDe(perId) {
  const id = String(perId);
  if (!PROYECTOS.has(id)) {
    PROYECTOS.set(id, leerGrupo(id).then((p) => (p.exists() ? p.data() : null))
      .catch((e) => { PROYECTOS.delete(id); throw e; }));
  }
  return PROYECTOS.get(id);
}
const sitioDe = async (vieja, perId) => SDK.sitio(vieja, await proyectoDe(perId));
/** Una imagen (ya comprimida, JPEG) a Storage → su dirección. Storage se carga aquí y solo aquí, al primer adjunto. */
async function subirImagen(ruta, blob) {
  const S = await Promise.reject(new Error("En la consola de ensayo no se suben archivos."));
  const r = S.ref(S.getStorage(app), ruta);
  await S.uploadBytes(r, blob, { contentType: "image/jpeg" });
  return S.getDownloadURL(r);
}
const CTX = { fs: { db, doc, getDoc, getDocs, setDoc, addDoc, updateDoc, deleteDoc, collection, query, where, writeBatch, onSnapshot, deleteField },
              llamar, sesion, sitio: sitioDe, subir: subirImagen };
const ALISTARSE = SDK.alistarse.crear(CTX);
/** 15-oct · aviso «Actualizando servidores» durante los despliegues (pieza mantenimiento del motor; lee mod_mantenimiento/estado y caduca sola). */
try { SDK.mantenimiento.crear(CTX).activar({ textos: { titulo: 'ACTUALIZANDO SERVIDORES DE LA NAVE', detalle: 'Vuelve en unos {min} minutos. No pierdes nada de lo que ya tienes.' } }); } catch (e) { console.warn('mantenimiento', e); }
/**
 * 15-oct (noche) · registro de fallos de infraestructura (pieza registro del motor → modErrores; lo vigila scripts/vigilar-errores.mjs de GamificaPro).
 * Solo códigos, pantalla y grupo: nada personal. Sin grupo en la URL (?per=) espera; nunca estorba.
 */
let REGISTRO = null;
try {
  REGISTRO = SDK.registro.crear(CTX);
  REGISTRO.instalar({
    grupo: () => new URLSearchParams(location.search).get("per") || localStorage.getItem("sgClasePer") || "",
    pantalla: () => (location.pathname.split("/").pop().replace(/\.html$/, "") || "inicio").replace(/[^A-Za-z0-9._-]/g, "").slice(0, 40) || "otra",
  });
} catch (e) { console.warn("registro", e); }
/** 16-oct · para lo que se recoge con su propio `catch` (la emisión en directo de la sesión): sigue al registro como los demás. */
function apuntarFallo(e, pantalla) { try { return !!(REGISTRO && REGISTRO.apuntar(e, { pantalla: pantalla })); } catch (x) { return false; } }
/**
 * 🔴 10-oct (noche) · «TODO ES TODO» (GamificaPro, firestore.rules): el grupo entero (`projects/{id}`, con los correos del equipo
 * docente y el código de clase) ya solo lo lee su equipo docente, el Mando y los vitalicios. El alumnado y quien se va a alistar
 * leen su TARJETA (`mod_grupos/{id}`: lo mismo sin correos ni código, la escribe el servidor). `leerGrupo` da uno u otro, con la
 * forma de un `getDoc` (GP_SDK.alistarse.leerGrupo); el código se comprueba sin leerlo (`codigoEs`, `porCodigo`).
 */
function leerGrupo(id) { return ALISTARSE.leerGrupo(id); }
const codigoEs = (perId, codigo) => ALISTARSE.codigoEs(perId, codigo);
/*
 * Los retos (GP_SDK.retos, paso 8): otorgar (`modOtorgarReto`) y anular (`stargateAnularReto`) por el servidor, el aviso al
 * recluta en la bandeja de GamificaPro (`notifications`, con la marca `stargate`), las reflexiones y los comentarios.
 */
const RETOS = SDK.retos.crear(CTX);
/*
 * 8-oct (tanda 2b de «adelantar lo de Navidad», GamificaPro PLAN_CENTRALIZAR) · LO SUELTO DE STARGATE, EN SU SITIO: las fichas del
 * profesorado, los referentes y sus invitaciones están ya enteros en `mod_profes`, `mod_referentes` y `mod_invitaciones` (el mapa de
 * GamificaPro: `pasadaPara` con su mod en una suelta), con su id `stargate__…` y su `mod`: `SDK.sitio(vieja, null)` lo dice. Lo
 * leído vuelve como lo daban las viejas (`leer`, `idViejo`); lo de antes sigue en ellas hasta contraer, solo para leer.
 */
const PROFES = SDK.sitio("stargate_profes", null);
const fichaDocenteRef = (uid) => doc(db, PROFES.coleccion, PROFES.id(uid));
// (se escribe siempre con `merge`: en mod_profes, con su `mod` y quitando lo del espejo si era una copia, como el servidor)
const fichaDocenteDatos = (d) => PROFES.fusion(d, deleteField);
/*
 * El equipo docente (GP_SDK.equipo, paso 9): añadir, quitar y referente en todos por el servidor (`stargateEquipo`), lo del
 * alumnado (`stargateAlumno`), el código para alistarse y los referentes de STARGATE con sus invitaciones (8-oct, tanda 2b: por
 * su sitio, en mod_referentes y mod_invitaciones). Quién es vitalicio, el enlace de la invitación y lo que recuerda el navegador, aquí.
 */
const EQUIPO = SDK.equipo.crear(CTX, { referentes: SDK.sitio("stargate_referentes", null), invitaciones: SDK.sitio("stargate_invitaciones", null) });
const TEXTOS_EQUIPO = { sinSesion: "Entra con tu cuenta.", sinSesionCanje: "Entra con tu cuenta de Google.", correoMalo: "Ese correo no parece un correo." };
/* Vales, sorteos y ofertas (GP_SDK.economia, paso 11): solo peticiones al servidor. */
const ECONOMIA = SDK.economia.crear(CTX);
const TEXTOS_RETOS = {
  sinDestino: "No sé a quién mandárselo",
  sinSesionReflexion: "Entra con tu cuenta para guardar tu reflexión.", reflexionVacia: "La reflexión está vacía.",
  sinSesionComentario: "Entra con tu cuenta para comentar.", comentarioVacio: "El comentario está vacío.",
};

// El catálogo (retos, insignias, niveles, tienda) sale de Datos.gs y se congela en la construcción.
// Se pide aquí y no se incrusta en cada página: son 25 KB que solo necesitan las pantallas del motor
// nuevo, y el navegador lo cachea una vez para todas.
if (!window.SG_CATALOGO) {
  try { window.SG_CATALOGO = await fetch(window.SG_CATALOGO_URL || "motor/catalogo.json").then(r => r.json()); }
  catch (e) { console.error("[STARGATE] no he podido cargar el catálogo:", e); }
}

/**
 * ════════════ LA LLAMADA A FILAS ════════════
 *
 * El pase de lista, resuelto sin inventar nada. GamificaPro ya tenía la asistencia entera —sesiones
 * con ventana, restricción por facción, registro y pago verificado en el servidor—, así que esto no
 * es un sistema nuevo: es hablar con el que hay.
 *
 * 🔴 Por qué esto NO lleva una palabra secreta de cuatro letras, como el sistema viejo. En Apps
 * Script la palabra la guardaba el servidor y el alumnado la mandaba a ciegas. En Firestore, un
 * sitio donde el alumnado pueda comprobarla es un sitio donde puede leerla antes de que la digas.
 * La defensa aquí es OTRA: la ventana es corta y la abres cuando quieres. No hay secreto que
 * proteger porque lo que no se puede adivinar es el MOMENTO. Y en la consola queda quién fichó y a
 * qué hora, que es el control de verdad de cualquier pase de lista.
 *
 * 🔴 Y las cantidades no las decide el navegador: `applyXpDelta` con esta fuente lee lo que paga de
 * la sesión, en el servidor, e ignora lo que le manden. Un alumno no decide cuánto cobra.
 */
const LLAMADA = "attendance_sessions", FICHAJES = "attendance_records";
/*
 * 7-oct · LA LLAMADA ES DEL SDK DE GAMIFICAPRO (GP_SDK.asistencia, paso 6): la abierta (activa, sin caducar y la que acaba más
 * tarde; con `elegir`, la de mi escuadrón o la mía), escucharla, abrirla (lo que paga va EN LA SESIÓN), cerrarla, quién ha
 * fichado (en orden de llegada) y fichar por el servidor (`modFichar`). Aquí queda lo de STARGATE: lo que paga (15 xp y 30
 * créditos), para qué escuadrón es, el regalo y cómo se abre.
 */
const ASISTENCIA = SDK.asistencia.crear(REGISTRO ? Object.assign({}, CTX, { registro: REGISTRO }) : CTX);

/**
 * La llamada abierta de un grupo, si la hay. Devuelve null si no hay ninguna o ya ha caducado.
 *
 * 🔴 15-sep · `elegir` (opcional): cuál vale. En un grupo hay varios Comandantes y cada uno toca
 * llamada para SU escuadrón; si dos la tienen abierta a la vez, «la más reciente» era la del otro:
 * el alumno se quedaba sin su «Presente» y la sesión de un docente adoptaba (y podía cerrar) la de
 * otro. Una función (la de mi escuadrón) o 'mia' (la que abrió quien mira).
 */
async function llamadaAbierta(perId, elegir) {
  return ASISTENCIA.abierta(perId, elegir);
}

/**
 * Abrir la llamada. La abre un docente para SU escuadrón y nadie más.
 *
 * `restrictedFactionId` es lo que hace que la llamada sea «solo de mi clase»: GamificaPro ya lo
 * comprueba en el servidor al pagar, así que no es una cortesía de la interfaz.
 */
async function abrirLlamada(perId, minutos, opciones) {
  const yo = await sesion();
  if (!yo) throw new Error("Entra con tu cuenta para tocar llamada a filas");
  const o = opciones || {};
  const p = await getDoc(doc(db, "projects", perId));
  if (!p.exists()) throw new Error("No existe el grupo «" + perId + "»");
  const proy = p.data();
  // El escuadrón de quien toca: se busca por su nombre en el equipo docente. Si no aparece (un
  // referente que no imparte), la llamada va para todo el grupo.
  const priv = await getDoc(doc(db, "projects", perId, "privado", "stargate")).catch(() => null);
  const docentes = (priv && priv.exists() ? priv.data().docentes : (proy.stargate || {}).docentes) || [];
  const mio = docentes.filter(d => String(d.correo || "").toLowerCase() === yo.correo)[0];
  const nombre = o.comandante || (mio && mio.nombre) || yo.nombre || yo.correo;
  const faccion = (proy.factions || []).filter(f => f.teacherName === nombre)[0] || null;

  const r = await ASISTENCIA.abrir(perId, {
    minutos: Math.max(1, Number(minutos) || 60), nombre: nombre,
    xp: o.xp == null ? 15 : Number(o.xp), creditos: o.creditos == null ? 30 : Number(o.creditos),
    textos: { sinSesion: "Entra con tu cuenta para tocar llamada a filas" },
    extra: Object.assign({
      // 🔴 El regalo se guarda EN LA SESIÓN, no se decide al fichar. Así todo el mundo recibe lo
      // mismo —lo eligió el docente al abrirla— y quien llega tarde no se lleva algo distinto.
      stargateRegalo: String(o.regalo || "")
    }, faccion ? { restrictedFactionId: faccion.id } : {})
  });
  return { id: r.id, hasta: r.hasta, escuadron: faccion ? faccion.name : null, comandante: nombre, minutos: r.minutos };
}

/** Cerrarla antes de tiempo. */
async function cerrarLlamada(sesionId) {
  await ASISTENCIA.cerrar(sesionId);
}

/**
 * Fichar. Los mismos pasos que hace GamificaPro, en el mismo orden:
 * comprobar facción → mirar que no hayas fichado hoy → dejar el registro → pedir el pago.
 */
/**
 * 🔴 18-sep · LA PALABRA DEL RETO SECRETO LA COMPRUEBA EL SERVIDOR (S7, el Escape UNI).
 * La web la miraba contra la huella pública y luego llamaba a `completeMission` como a cualquier reto: quien
 * llamara al servidor a mano se llevaba los 150 xp sin pisar el escape. Ahora el servidor la comprueba y deja
 * la marca en la ficha (`stargateSecretos`), y sin esa marca `completeMission` no deja registrar el reto.
 * Devuelve true si la palabra vale (o si ya estaba traída); lanza si no.
 */
async function traerPalabra(perId, reto, texto) {
  const r = await llamar("modSecreto", { projectId: perId, reto: reto, texto: String(texto || "") });
  return !!(r && r.ok);
}

async function ficharLlamada(perId, fichaId) {
  const yo = await sesion();
  if (!yo) throw new Error("Entra con tu cuenta");
  /**
   * 🔴 5-oct · EL FICHAJE LO HACE EL SERVIDOR DE GAMIFICAPRO (`modFichar`): busca la llamada de SU escuadrón (o una para todo
   * el grupo), mira que no haya fichado ya HOY (en su zona horaria, la de este navegador, como antes), escribe el registro y
   * cobra lo que dice la sesión en UNA transacción, y luego la racha y el regalo (lo que antes era `stargateAsistencia`).
   * Antes eran tres pasos desde aquí: si se cortaba entre medias, quedaba fichado sin cobrar.
   *
   * El regalo llega como un sobre en el inventario; se abre aquí mismo, carta a carta y EN SERIE,
   * igual que uno comprado (tres `consumeItem` a la vez se pisarían la última escritura).
   */
  let tz = "Europe/Madrid";
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || tz; } catch (e) { /* la de Madrid */ }
  const r = await ASISTENCIA.fichar(perId, fichaId, { tz: tz });
  if (r.repetido) return { ok: true, repetido: true };
  let regalo = null;
  /**
   * 2-dic · LA CÁPSULA AL AZAR (GamificaPro functions/modCapsula.js). Si la llamada regalaba cápsula, el servidor ya la ha tirado y
   * cobrado: `r.regalo` = { capsula, texto, creditos? | rewardId+usos+tipo? | participacion+n? }. Si tocó un sobre, se abre aquí
   * como siempre; la Nave enseña la cápsula (SG.SOBRE.capsula) y después las cartas.
   */
  const capsula = r.regalo && r.regalo.capsula ? {
    id: String(r.regalo.capsula), texto: String(r.regalo.texto || ""), creditos: Number(r.regalo.creditos || 0),
    sobre: r.regalo.tipo ? String(r.regalo.tipo) : "", participacion: r.regalo.participacion ? Number(r.regalo.n || 1) : 0,
  } : null;
  try {
    if (r.regalo && r.regalo.rewardId) {
      // en serie (GP_SDK.premios.abrir); lo que no se abra se queda en el inventario, para abrirlo en el álbum. La pantalla de
      // la Nave espera {clave, nombre, rareza}; el servidor devuelve el id de la carta en cadena (sin traducirlo, la
      // celebración pedía «undefined_carta.png»)
      regalo = botines((await PREMIOS.abrir(perId, r.regalo.rewardId, fichaId, Number(r.regalo.usos || 1))).resultados).map(cartaDeBotin);
    }
  } catch (e) { /* el fichaje ya está hecho y pagado: abrir el regalo nunca puede tumbarlo */ }

  return { ok: true, xp: Number(r.xp || 0), creditos: Number(r.creditos || 0),
           racha: Number(r.racha || 1), extra: Number(r.extra || 0), regalo: regalo, capsula: capsula };
}

/**
 * 2-dic · LAS REPETIDAS, CON SALIDA (GamificaPro `modRepes`, la pieza `repes`). `op`: una marca al azar por pulsación, para que una
 * red que repite la llamada cobre una sola vez.
 *   venderRepes(per, { rewardId: n })  → { ok, cartas, creditos, coins }
 *   fundirRepes(per, fichaId)          → { ok, retiradas, capsula: {…como al fichar}, regalo: [cartas] | null }
 */
const marcaOp = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
async function venderRepes(perId, cartas) {
  return llamar("modRepes", { projectId: perId, accion: "vender", cartas: cartas, op: marcaOp() });
}
async function fundirRepes(perId, fichaId) {
  const r = await llamar("modRepes", { projectId: perId, accion: "fundir", op: marcaOp() });
  const g = r.regalo || {};
  const capsula = { id: String(g.capsula || ""), texto: String(g.texto || ""), creditos: Number(g.creditos || 0),
    sobre: g.tipo ? String(g.tipo) : "", participacion: g.participacion ? Number(g.n || 1) : 0 };
  let cartas = null;
  try {
    if (g.rewardId) cartas = botines((await PREMIOS.abrir(perId, g.rewardId, fichaId, Number(g.usos || 1))).resultados).map(cartaDeBotin);
  } catch (e) { /* la cápsula ya está cobrada: el sobre se queda sin abrir en el álbum */ }
  return { ok: true, retiradas: r.retiradas || [], repetidasQuedan: Number(r.repetidasQuedan || 0), capsula: capsula, regalo: cartas };
}

/** Firestore devuelve Timestamp; de una exportación puede llegar cadena o número. */
function fechaDe(t) {
  if (!t) return null;
  const d = t && t.toDate ? t.toDate() : new Date(t);
  return isNaN(d.getTime()) ? null : d;
}

/**
 * Quedarse a la escucha de la llamada de un grupo, EN DIRECTO.
 *
 * 🔴 Escucha, no pregunta cada X segundos. Con 200 alumnos en la Nave, preguntar cada diez segundos
 * son 1.200 lecturas por minuto por el gusto de enterarse tarde; escuchar es una conexión que avisa
 * en cuanto el docente pulsa. Devuelve la función para dejar de escuchar: sin llamarla, cambiar de
 * pestaña deja conexiones vivas de por vida.
 */
function vigilarLlamada(perId, alCambiar, elegir) {
  // (15-sep · `elegir`: la de mi escuadrón o la mía, no «la más reciente del grupo»)
  return ASISTENCIA.vigilar(perId, alCambiar, elegir);
}

/**
 * DAR DE BAJA a alguien del grupo.
 *
 * 🔴 Hace falta, y no por capricho: alguien se alista en el grupo equivocado, alguien entra con la
 * cuenta que no era y se crea una ficha huérfana, o se cuela quien no debía. Sin esto, la única
 * salida era dejarlo ahí para siempre ensuciando el ranking.
 *
 * 🔴 Borra la ficha y su expediente privado, y NO toca el libro de experiencia: ahí queda el rastro
 * de lo que se le dio y se le quitó. Borrar el rastro contable por borrar una ficha sería perder la
 * única prueba de lo que pasó.
 */
/**
 * 14-sep · CONGELAR, DESCONGELAR O DAR DE BAJA a un recluta: lo hace el servidor (`stargateAlumno`),
 * solo para el referente. Norberto: «el referente tiene poder de eliminar o congelar (puede acceder,
 * pero no puede hacer nada, bloqueado)».
 */
const alumno = (perId, fichaId, accion, extra) => EQUIPO.alumno(perId, fichaId, accion, extra);
/**
 * 19-sep · CAMBIAR A UN RECLUTA DE GRUPO, con todo lo suyo (Norberto eligió «todo»: xp, créditos, insignias, cromos y
 * héroes). Lo hace el servidor (stargateAlumno, acción «mover»): traduce los identificadores de un grupo al otro
 * (cada reto, campaña y recompensa se llama `grupo__id`) y exige ser referente de los DOS grupos.
 */
async function moverRecluta(perId, fichaId, destino) {
  try { return await alumno(perId, fichaId, "mover", { destino }); }
  catch (e) { if (sinDesplegar(e) || /accion|qué hacer/i.test(String(e && e.message))) throw new Error("Falta desplegar en el servidor la versión nueva de «modAlumno» (con «mover»): el comando está en el traspaso."); throw e; }
}
// ¿la función aún no está en el servidor? (un 404 del propio Firebase, no un «no» nuestro). 7-oct · POR CÓDIGO, del SDK de
// GamificaPro (GP_SDK.errores): antes, por palabras (sin tildes ni «recluta» ni «grupo»), y un «no» del servidor sin tildes
// —«No existe esa ficha»— pasaba por función sin desplegar y mandaba al camino viejo del navegador.
const sinDesplegar = e => SDK.errores.sinDesplegar(e);
async function darDeBaja(perId, fichaId) {
  // 🔴 Antes lo hacía el navegador, y las reglas solo dejan borrar fichas al DUEÑO del grupo: un
  // referente que no lo fuera se daba con «permiso denegado». Ahora, el servidor; si aún no está
  // desplegado, como antes.
  try { return await alumno(perId, fichaId, "baja"); } catch (e) { if (!sinDesplegar(e)) throw e; }
  const f = await getDoc(doc(db, "student_profiles", fichaId));
  if (!f.exists()) throw new Error("Esa ficha ya no está");
  if (f.data().projectId !== perId) throw new Error("Esa ficha no es de este grupo");
  try { await deleteDoc(doc(db, "student_profiles", fichaId, "privado", "datos")); } catch (e) {}
  await deleteDoc(doc(db, "student_profiles", fichaId));
  // y su alias queda libre para otro
  // 8-oct · en su sitio y, hasta contraer, también en la vieja (`antes`)
  try {
    const x = await ALISTARSE.reserva(perId, f.data().displayName);
    for (const ref of [x.ref, x.antes].filter(Boolean)) {
      const ra = await getDoc(ref).catch(() => null);
      if (ra && ra.exists() && ra.data().uid === f.data().userId) await deleteDoc(ra.ref).catch(() => {});
    }
  } catch (e) {}
}

/**
 * CAMBIAR EL ALIAS de una ficha (lo usa la corrección de ficha del profesorado): se reserva el nuevo
 * a nombre del alumno y se libera el viejo, todo en el mismo lote que la ficha.
 */
async function cambiarAlias(perId, fichaId, nuevo, extra) {
  // (7-oct · GP_SDK.alistarse: el nuevo, reservado a nombre de su dueño; el viejo, libre; y la ficha, en el mismo lote)
  await ALISTARSE.cambiarAlias(perId, fichaId, nuevo, extra, TEXTOS_ALIAS);
}

/** Cambiar el código de acceso del grupo. Se usa cuando se ha corrido más de la cuenta. */
/**
 * ════════════ EL BUZÓN DEL MANDO (15-sep) · «📡 Frecuencia de mando», buzon.html ════════════
 *
 * Norberto: «que los docentes tengan una página sencilla donde poner recomendaciones o problemas, y
 * que lo resuelvas sin que yo intervenga». El profesorado escribe (problema, duda o idea); cada cual
 * ve lo suyo y las respuestas; el Mando (los vitalicios) lo ve todo. Lo resuelve un asistente que
 * trabaja desde el servidor: aquí solo se escribe y se lee. Las reglas: `stargate_buzon`.
 * 8-oct (tanda 2c de «adelantar lo de Navidad», GamificaPro PLAN_CENTRALIZAR) · entero en `mod_buzon` (el mapa de GamificaPro:
 * `pasadaPara` con su mod), con los mismos ids: `SDK.sitio("stargate_buzon", null)` lo dice. Lo nuevo lleva su `mod`, lo que se
 * cambia quita lo del espejo y lo leído vuelve como lo daba la vieja.
 */
const BUZON = SDK.sitio("stargate_buzon", null);
/*
 * 7-oct · DEL SDK DE GAMIFICAPRO (GP_SDK.buzon, paso 10): escribir (las capturas, solo de nuestro almacén y hasta tres; la duda
 * del recluta con su alias y nunca urgente), lo mío, todo, contestar sin reescribir el hilo y «ya lo he leído». Aquí, la
 * colección y los textos de STARGATE.
 */
const BUZON_SDK = SDK.buzon.crear(Object.assign({}, CTX, { mod: "stargate" }), BUZON);
const TEXTOS_BUZON = { sinSesion: "Entra con tu cuenta para escribir al Mando.", sinMensaje: "Ese mensaje ya no existe.", estudiante: "Recluta" };
async function buzonEnviar(m) {
  // 28-sep · la duda de un RECLUTA (la que NEBULA no sabe): va con su alias, nunca urgente (reglas: tipo 'recluta')
  // 1-oct · las capturas (hasta tres direcciones de nuestro almacén), como las traía «Pregunta a NEBULA» de la Academia
  return BUZON_SDK.enviar(m, TEXTOS_BUZON);
}
/** Lo mío, lo último arriba (sin índices compuestos: se ordena aquí). */
async function buzonMios() {
  return BUZON_SDK.mios();
}
/** Todo (solo el Mando: las reglas no dejan a nadie más). */
async function buzonTodos() {
  return BUZON_SDK.todos();
}
/**
 * Contestar en un hilo. El docente añade una respuesta suya (y el mensaje vuelve a «nuevo»: el Mando
 * lo verá); el Mando responde como «mando» y le pone el estado que toque. Nada de lo anterior se toca.
 */
async function buzonResponder(id, texto, opciones) {
  await BUZON_SDK.responder(id, texto, opciones, TEXTOS_BUZON);
}
/** «Ya lo he leído»: se apaga el aviso de respuesta nueva. */
async function buzonVisto(id) { await BUZON_SDK.visto(id); }
/*
 * 8-oct · LAS CAPTURAS, PARA TODOS (Norberto: «cuando se contacta con el mando o ayuda, debes incluir la opción de adjuntar
 * captura de pantalla»; «escribas desde donde escribas, debería ir al mismo sitio»). Hasta hoy solo las tenía quien escribía
 * sobre la Academia, y a otra carpeta. Del SDK (GP_SDK.buzon), lo mismo para todos: comprimir en el navegador y subir a
 * teacher_profiles/<uid>/buzon/, la carpeta de la app; el docente, la Academia y el recluta.
 */
function buzonComprimir(fichero) { return SDK.buzon.comprimir(fichero); }
async function buzonAdjuntar(blob) { return BUZON_SDK.adjuntar(blob); }
// 1-oct · «¿Te ha resuelto la duda?»: las dos frases con las que el docente valora una respuesta del Mando, en el aviso de
// respuestas (aviso-buzon.js) y en el hilo del buzón (buzon.js). Viajan como una respuesta suya más (las reglas ya lo dejan) y
// la guardia las cuenta LEYENDO ESTA LÍNEA (mando/buzon.cjs → utilidad): un dato, un sitio. No la cambies de forma.
const BUZON_VALORA = {"si": "✓ Me ha resuelto la duda.", "mas": "Necesito algo más: "};

/**
 * ════════════ LAS REFLEXIONES DE LOS RETOS Y SUS COMENTARIOS (15-sep, noche) ════════════
 *
 * Norberto: «en los retos en los que tienen que compartir una breve reflexión… que lo respondan directamente
 * sobre el reto… y que puedan ver el del resto de sus compañeros así como el enlace (servirá de ejemplo) y
 * responderse/comentar». Una reflexión por recluta y reto (`mod_reflexiones/{grupo__reto__ficha}`, 8-oct; antes stargate_reflexiones): la escribe
 * su dueño, la ve el grupo por su alias (aquí no hay nombres ni correos) y la quita su dueño o el profesorado. Los
 * comentarios (`mod_comentarios`, 8-oct; antes stargate_comentarios), cortos: los quita su autor, el dueño de la reflexión o el profesorado. Las
 * reglas viven en GamificaPro (firestore.rules); qué retos la llevan, en `_site_data.py → REFLEXION_RETOS`.
 */
/*
 * 7-oct · DEL SDK DE GAMIFICAPRO (GP_SDK.retos, paso 8): guardar (conservando cuándo se creó), el enlace al día, leer, las
 * mías, borrar con sus comentarios, y los comentarios. Aquí, los textos de STARGATE.
 */
const idReflexion = SDK.retos.idReflexion;
async function guardarReflexion(perId, reto, fichaId, texto, enlace) {
  return RETOS.guardarReflexion(perId, reto, fichaId, texto, enlace, TEXTOS_RETOS);
}
/** El enlace de una reflexión que ya existe, al día (se cambió desde «Cambiar enlace»). Si no hay reflexión, nada. */
async function enlaceDeReflexion(perId, reto, fichaId, enlace) {
  await RETOS.enlaceDeReflexion(perId, reto, fichaId, enlace);
}
/** Todas las de un reto del grupo (o todas las del grupo), las más nuevas arriba (sin índices: se ordena aquí). */
async function reflexionesDe(perId, reto) {
  return RETOS.reflexionesDe(perId, reto);
}
async function misReflexiones(perId) {
  return RETOS.misReflexiones(perId);
}
/** Los comentarios de un reto del grupo, del más viejo al más nuevo (una conversación se lee así). */
async function comentariosDe(perId, reto) {
  return RETOS.comentariosDe(perId, reto);
}
async function comentar(perId, reflexionId, reto, fichaId, texto) {
  return RETOS.comentar(perId, reflexionId, reto, fichaId, texto, TEXTOS_RETOS);
}
/** 8-oct · con su grupo (`perId`), para quitarlo de su sitio (mod_comentarios) y, hasta contraer, de la vieja. */
async function borrarComentario(id, perId) { await RETOS.borrarComentario(id, perId); }
/**
 * Quitar una reflexión: primero sus comentarios (si no, se quedarían colgando de nada) y luego ella. Lo hace su dueño
 * (al deshacer el reto) o el profesorado (para moderar). Un comentario que no se pueda quitar no para lo demás.
 */
async function borrarReflexion(perId, reto, fichaId) {
  await RETOS.borrarReflexion(perId, reto, fichaId);
}

/**
 * ════════════ LOS LOGROS DE A BORDO (15-sep, noche) ════════════
 *
 * Los decide el servidor (`stargateHitos`): mira los datos, apunta el día, los hitos nuevos y el premio
 * de cada cubierta completa, y con las cinco da el Contramaestre. Aquí solo se pregunta, con la zona
 * horaria de quien pregunta (el servidor la apunta la primera vez y ya no la cambia). Devuelve lo que
 * hay y lo que es nuevo, para que la Nave lo celebre. Si el grupo aún no tiene la función, `null`.
 */
/**
 * ════════════ LAS VOTACIONES DEL AULA (16-sep) ════════════
 *
 * Norberto: «las votaciones en vivo deberían vivir en el mismo sitio que los cronómetros, es gestión de aula… cada
 * docente puede publicar una votación y la próxima semana se resuelve… y GamificaPro tiene algo divertido: comprar voto
 * extra». No hace falta función nueva: el motor trae `castVote` (voto gratis y voto de PAGO, que es el voto extra) y las
 * reglas dejan crear y cerrar la votación a cualquier docente del grupo. Aquí solo se le da forma de STARGATE.
 *
 * Cada votación vive en `projects/{grupo}/voting_events/{id}` con la forma que espera el motor (`options`, `isActive`,
 * `votesPerPerson`, `costPerVote`, `maxPaidVotesPerPerson`, `eligibleFactionId`) y tres campos nuestros: la semana en que
 * se lanzó, la semana en que se resuelve y quién la puso.
 */
/*
 * 7-oct · DEL SDK DE GAMIFICAPRO (GP_SDK.votacion, paso 7): las opciones (el id de cada una es su posición, «o1», «o2»…), crear,
 * cerrar, borrar, la lista, escuchar las activas, votar por el servidor (`castVote`) y la papeleta. Aquí quedan los campos de
 * STARGATE (la semana, en directo o en diferido, quién la puso, el voto extra) y los textos.
 */
const VOTACION = SDK.votacion.crear(CTX);
async function votaciones(perId) {
  return VOTACION.lista(perId);
}
/** Crear una votación. `opciones` son textos; el id de cada una es su posición, que no cambia nunca. */
async function crearVotacion(perId, v) {
  return VOTACION.nueva(perId, {
    title: String(v.pregunta || "").trim(), description: "",
    options: SDK.votacion.opciones(v.opciones), isActive: true,
    votesPerPerson: 1,
    costPerVote: Math.max(0, Math.floor(Number(v.extra) || 0)),
    maxPaidVotesPerPerson: Math.max(0, Math.floor(Number(v.maxExtra) || 0)),
    // 🔴 si la pone para SU escuadrón, el motor no deja votar a los demás (eligibleFactionId)
    eligibleFactionId: v.escuadron || "",
    factionVoteTotals: {},
    // 17-sep · en DIRECTO (se vota en clase, hasta que el docente la cierra) o en DIFERIDO (abierta unos días; cada cual vota
    // cuando entra, y se cierra sola a su hora)
    stargateModo: v.modo === "diferido" ? "diferido" : "directo",
    stargateCierra: v.modo === "diferido" ? Date.now() + Math.max(1, Math.min(14, Number(v.dias) || 3)) * 864e5 : null,
    stargateSemana: Number(v.semana) || null,
    stargateResuelve: Number(v.resuelve) || null, stargateProfe: String(v.profe || ""),
  });
}
const cerrarVotacion = (perId, id) => VOTACION.cerrar(perId, id, { cerrada: Date.now() });
const borrarVotacion = (perId, id) => VOTACION.borrar(perId, id);
/** Votar: gratis o pagando el voto extra. Lo cobra y lo cuenta el servidor. */
const votar = (perId, id, opcionId, tipo) => VOTACION.votar(perId, id, opcionId, tipo);

/**
 * 🔴 17-sep · LO EN VIVO. Norberto, en la prueba humana: «cuando inicio una votación, al estudiante no le aparece nada para
 * votar… Quizá podamos resolver estos problemas añadiendo una sección en vivo en la Nave: la presentación en vivo del
 * docente, temporizadores, preguntas… Siempre que haya una votación activa debe aparecer en Mi nave de forma automática.
 * Deberíamos distinguir entre votaciones en diferido o directo». Y: «además de votación me gustaría lanzar una pregunta en
 * directo; las respuestas van apareciendo en tiempo real, con su alias y avatar»; «si el docente pasa de diapo, al
 * estudiante le pasa también». Todo en tiempo real (onSnapshot), como la llamada a filas.
 *
 * - Las votaciones activas del grupo: se escuchan (antes se miraban UNA vez al abrir la Nave).
 * - `stargate_envivo/{grupo}`: una ficha por grupo que escribe el profesorado — la sesión que proyecta (semana y
 *   diapositiva) y la pregunta en directo abierta. La leen todos los del grupo.
 * - `stargate_respuestas/{grupo}__{pregunta}__{ficha}`: la respuesta de cada recluta (una por pregunta, la puede
 *   cambiar mientras está abierta), con su alias. Las reglas comprueban que la ficha es suya y la pregunta, abierta.
 */
function vigilarVotaciones(perId, alCambiar) {
  return VOTACION.vigilar(perId, alCambiar);
}
/**
 * 19-oct · LAS VOTACIONES DEL ALUMNADO, SIN N×N (GamificaPro: S1 de docs/AHORRO_MODS.md, functions/modVotacionSenal.js). Medido el
 * 19-oct: 398 votos en una clase, y cada uno llegaba a todas las Naves y sesiones abiertas (~80.000 lecturas). La Nave y la sesión
 * no pintan los recuentos («Los resultados se enseñan en clase cuando se resuelva»): escuchan la señal del grupo
 * (`mod_votacion/{grupo}`, que el servidor solo toca al abrir, cambiar o cerrar una votación) y entonces piden las activas. El
 * aula del docente sigue con `vigilarVotaciones`, con el recuento en vivo. Sin señal o apagada (`ligero: false`, GamificaPro
 * `scripts/votacion-ligera.mjs --apagar`), lo de siempre. Es `vigilarLigero` de sdk/votacion.js; mientras el SDK fijado no la
 * traiga, esta copia, igual (tests/sdk/votacion.test.ts y tests/emulador/mod-votacion-senal.test.ts, en GamificaPro).
 */
function vigilarVotacionesAlumno(perId, alCambiar) {
  if (VOTACION.vigilarLigero) return VOTACION.vigilarLigero(perId, alCambiar);
  const porCreado = (a, b) => Number(b.creado || 0) - Number(a.creado || 0);
  let parado = false, entero = null, vez = 0;
  const todo = () => { if (!entero) entero = vigilarVotaciones(perId, (l) => { if (!parado) alCambiar(l); }); };
  const pedir = () => {
    const mia = ++vez;
    getDocs(query(collection(db, "projects", perId, "voting_events"), where("isActive", "==", true))).then((r) => {
      if (!parado && mia === vez) alCambiar(r.docs.map((d) => Object.assign({ id: d.id }, d.data())).sort(porCreado));
    }, () => { if (!parado && mia === vez) alCambiar([]); });
  };
  const pararSenal = onSnapshot(doc(db, "mod_votacion", perId), (s) => {
    if (parado) return;
    if (!s.exists() || s.data().ligero === false) return todo();
    if (entero) { entero(); entero = null; }
    pedir();
  }, () => { if (!parado) todo(); });
  return () => { parado = true; pararSenal(); if (entero) { entero(); entero = null; } };
}
/**
 * 8-oct (tarde) · LO EN VIVO Y EL JUEGO DEL FINAL, EN `mod_*` (GamificaPro: la sala del mod, `clase.salas` de functions/mods/stargate.js;
 * PLAN_CENTRALIZAR, «adelantar lo de Navidad», tanda 1): `mod_envivo/{grupo}`, `mod_respuestas/{grupo}__{pregunta}__{ficha}` y
 * `mod_directo/{grupo}`, con los mismos ids y campos que las viejas (`stargate_envivo`, `stargate_respuestas`, `stargate_directo`). Lo
 * que pone el motor (su `mod` y, en lo copiado de antes por el espejo, `espejoDe`/`espejoHora`) se quita al leer: la pantalla ve lo
 * de siempre.
 */
const ENVIVO = "mod_envivo", RESPUESTAS = "mod_respuestas", DIRECTO = "mod_directo";
const comoAntes = (d) => { if (!d) return d; const x = Object.assign({}, d); delete x.mod; delete x.espejoDe; delete x.espejoHora; return x; };
/**
 * 🔴 11-nov · UNA SALA POR AULA (GamificaPro docs/SALAS_POR_AULA.md; Norberto: «puede darse el caso de que dos profesores tengan clase a la
 * misma hora»). En PER 16450 proyectan a la vez Norberto (Los Porqués) y Caridad (Los Cartógrafos): el aula es el ESCUADRÓN. Cada
 * Comandante escribe con sus escuadrones (`aulas`) y cada cual lee lo de su aula (GP.directo.vistaDeAula, assets/js/directo.js).
 *   aulasDe(perId) → { docente, aulas, aula }: `aulas`, a las que emite un Comandante (sus escuadrones: `teacherName` = su nombre en el
 *   equipo, o su correo en `assignedTeacherEmails`; sin ninguno, «_», todo el grupo); `aula`, la que lee (la 1.ª suya, o la de la ficha
 *   del recluta; sin ninguna, null: lo más reciente). Una vez por grupo y sesión.
 */
const AULAS = new Map();
function aulasDe(perId) {
  if (!perId) return Promise.resolve({ docente: false, aulas: [], aula: null });
  if (!AULAS.has(perId)) AULAS.set(perId, (async () => {
    const yo = await sesion();
    if (!yo) return { docente: false, aulas: [], aula: null };
    const proy = await getDoc(doc(db, "projects", perId)).then(s => (s.exists() ? s.data() : null), () => null);
    if (proy && esDelEquipoDe(proy, yo)) {
      const priv = await getDoc(doc(db, "projects", perId, "privado", "stargate")).catch(() => null);
      const docentes = (priv && priv.exists() ? priv.data().docentes : (proy.stargate || {}).docentes) || [];
      const mio = docentes.filter(d => String(d.correo || "").toLowerCase() === yo.correo)[0];
      const nombre = (mio && mio.nombre) || yo.nombre || "";
      const ids = (proy.factions || []).filter(f => f && f.id && ((nombre && f.teacherName === nombre) ||
        (f.assignedTeacherEmails || []).map(e => String(e).toLowerCase()).indexOf(yo.correo) >= 0)).map(f => String(f.id));
      const D = window.GP && window.GP.directo, aulas = D && D.aulasParaEmitir ? D.aulasParaEmitir(ids) : (ids.length ? ids : ["_"]);
      return { docente: true, aulas, aula: ids[0] || null };
    }
    const r = await getDocs(query(collection(db, "student_profiles"), where("projectId", "==", perId), where("userId", "==", yo.uid))).catch(() => null);
    const f = r && !r.empty ? r.docs[0].data() : {};
    return { docente: false, aulas: [], aula: String(f.squadId || f.factionId || "") || null };
  })().catch(() => { AULAS.delete(perId); return { docente: false, aulas: [], aula: null }; }));
  return AULAS.get(perId);
}
/** Lo de mi aula (sin GP.directo cargado, la sala tal cual: lo de antes). */
const deMiAula = (d, aula, partes) => { const D = window.GP && window.GP.directo; return D && D.vistaDeAula ? D.vistaDeAula(d, aula, partes) : d; };
const conAulas = async (perId, datos) => { const a = await aulasDe(perId); return a.docente && a.aulas.length ? Object.assign({ aulas: a.aulas }, datos) : datos; };
function vigilarEnVivo(perId, alCambiar) {
  // (11-nov · lo de mi aula: la sesión y la pregunta de MI Comandante; hasta saber mi aula, nada, para no enseñar la del otro)
  let aula, crudo = null, listo = false, llego = false;
  const dar = () => { if (listo && llego) alCambiar(crudo ? deMiAula(crudo, aula, ["sesion", "pregunta"]) : {}); };
  aulasDe(perId).then(a => { aula = a.aula; listo = true; dar(); });
  return onSnapshot(doc(db, ENVIVO, perId), s => { llego = true; crudo = s.exists() ? comoAntes(s.data()) : null; dar(); }, () => { llego = true; crudo = null; dar(); });
}
/**
 * 8-oct · LO EN VIVO LO ESCRIBE EL SERVIDOR (GamificaPro: `modClase`, sala «envivo» del mod; PLAN_CENTRALIZAR §1e y fase 6): los
 * mismos documentos y campos que escribía este navegador (`stargate_envivo/{grupo}` y `stargate_respuestas`), hechos por la
 * función. Leer sigue siendo directo (`onSnapshot`). `publicarEnVivo` va EN ORDEN, una llamada tras otra: antes, las escrituras de
 * Firestore salían en el orden en que se pedían; con llamadas sueltas, dos diapositivas seguidas podrían llegar al revés.
 */
let colaEnVivo = Promise.resolve();
function publicarEnVivo(perId, cambios) {
  const hecha = colaEnVivo.catch(() => {}).then(async () => {
    for (const parte of Object.keys(cambios || {}))
      await llamar("modClase", await conAulas(perId, { accion: "poner", projectId: perId, sala: "envivo", parte, valor: cambios[parte] }));
  });
  colaEnVivo = hecha;
  return hecha;
}
async function lanzarPregunta(perId, texto, por) {
  const t = String(texto || "").trim().slice(0, 300);
  if (!t) throw new Error("Escribe la pregunta.");
  const r = await llamar("modClase", await conAulas(perId, { accion: "pregunta", projectId: perId, sala: "envivo", texto: t, por: String(por || "").slice(0, 80) }));
  return r.id;
}
async function cerrarPregunta(perId) { await llamar("modClase", await conAulas(perId, { accion: "cerrarPregunta", projectId: perId, sala: "envivo" })); }
/**
 * 18-oct (publicado el 2-dic) · «PREGUNTA A NEBULA» (GamificaPro modDudaDirecto, modo privado): una duda suelta durante la clase en directo.
 * La respuesta vuelve solo a quien pregunta (no se escribe en ningún chat). → { respondido, texto? }; si NEBULA no tiene respuesta, respondido es false.
 */
async function preguntarANebula(perId, sesion, texto) {
  return llamar("modDudaDirecto", { projectId: String(perId), sesion: String(sesion), texto: String(texto || "").slice(0, 200) });
}
// (`alias` ya no viaja: el servidor pone el de la ficha, que es el que exigían las reglas)
async function responderPregunta(perId, preguntaId, fichaId, alias, texto) {
  const u = auth.currentUser;
  if (!u) throw new Error("Entra con tu cuenta para responder.");
  const t = String(texto || "").trim().slice(0, 280);
  if (!t) throw new Error("Escribe tu respuesta.");
  await llamar("modClase", { accion: "responder", projectId: perId, sala: "envivo", pregunta: preguntaId, fichaId, texto: t });
}
function vigilarRespuestas(perId, preguntaId, alCambiar) {
  return onSnapshot(query(collection(db, RESPUESTAS), where("projectId", "==", perId), where("pregunta", "==", preguntaId)),
    r => alCambiar(r.docs.map(d => ({ id: d.id, ...comoAntes(d.data()) })).sort((a, b) => (a.creado || 0) - (b.creado || 0))),
    () => alCambiar([]));
}
// (el id es `{grupo}__{pregunta}__{ficha}`: el grupo es lo de antes del primer «__»; los ids de grupo no llevan «__»)
async function quitarRespuesta(id) { await llamar("modClase", { accion: "quitarRespuesta", projectId: String(id).split("__")[0], sala: "envivo", id }); }
async function miRespuesta(perId, preguntaId, fichaId) {
  if (!fichaId || !preguntaId) return null;
  try { const d = await getDoc(doc(db, RESPUESTAS, perId + "__" + preguntaId + "__" + fichaId)); return d.exists() ? comoAntes(d.data()) : null; }
  catch (e) { return null; }
}
/** Lo que ya ha votado esta persona en esa votación (papeleta por ficha). */
async function miPapeleta(perId, id, fichaId) {
  return VOTACION.miPapeleta(perId, id, fichaId);
}

/**
 * LA BATALLA CONTRA EL SIMULADOR DE JORAN (16-sep). Todo lo decide el servidor: aquí solo se le pasa qué quiere hacer
 * el estudiante (empezar, responder, actuar, rendirse) y se devuelve lo que contesta. Ni una respuesta viaja antes de
 * tiempo, y el reloj del rival lo lleva él: cerrar la pestaña no lo para.
 */
const batalla = (accion, datos) => llamar("modBatalla", Object.assign({ accion }, datos || {}));

async function hitos(perId) {
  let tz = "";
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
  try { return await llamar("modLogros", { projectId: perId, tz }); }
  catch (e) { if (/not-found|NOT_FOUND|internal/i.test(String(e && (e.code || e.message)))) return null; throw e; }
}

/**
 * ════════════ AÑADIR A ALGUIEN AL EQUIPO DOCENTE ════════════
 *
 * 🔴 Faltaba, y se iba a notar en la primera semana: el equipo se fijaba al CREAR el grupo y no
 * había forma de tocarlo después. Un docente que se incorpora a mitad de curso, un cambio de última
 * hora, un co-referente — todo eso obligaba a volver a sembrar el grupo entero.
 *
 * Se escribe en los DOS sitios porque cada uno lo mira alguien distinto:
 *   · `coTeacherEmails` lo mira FIRESTORE, y es lo que decide si esa cuenta puede entrar.
 *   · `privado.docentes` lo mira la INTERFAZ, y es de donde salen el nombre y el rol.
 * Escribir solo en uno da un fallo mudo de los peores: o entra y no aparece por ningún lado, o
 * aparece en las listas y no puede entrar.
 *
 * No crea escuadrón. Quien se incorpora tarde recoge alumnado desde «pasar de un docente a otro»,
 * que ya existe; inventarle un escuadrón vacío a mitad de curso solo ensucia el ranking.
 */
async function anadirDocente(perId, persona) {
  // 🔴 15-sep · lo hace el SERVIDOR (`stargateEquipo`, solo para el referente): las reglas ya no dejan
  // que un codocente toque `coTeacherEmails` ni la lista de roles (antes, cualquiera podía hacerse
  // referente desde el navegador). Mientras la función no esté desplegada, el camino de antes.
  // (7-oct · la petición, de GP_SDK.equipo; «sin desplegar», por código)
  try {
    return await EQUIPO.anadirDocente(perId, persona);
  } catch (e) {
    if (!sinDesplegar(e)) throw e;
  }
  const correo = String(persona && persona.correo || "").toLowerCase().trim();
  if (!correo || correo.indexOf("@") < 0) throw new Error("Hace falta un correo válido.");
  const nombre = String(persona && persona.nombre || "").trim() || correo.split("@")[0];
  const rol = persona && persona.rol === "referente" ? "referente" : "docente";

  const ref = doc(db, "projects", perId);
  const p = await getDoc(ref);
  if (!p.exists()) throw new Error("No existe ese grupo.");
  const correos = Array.isArray(p.data().coTeacherEmails) ? p.data().coTeacherEmails.slice() : [];
  if (correos.indexOf(correo) < 0) correos.push(correo);

  const pref = doc(db, "projects", perId, "privado", "stargate");
  const pv = await getDoc(pref);
  const priv = pv.exists() ? pv.data() : { docentes: [] };
  const docentes = Array.isArray(priv.docentes) ? priv.docentes.slice() : [];
  const i = docentes.findIndex(d => String(d.correo || "").toLowerCase() === correo);
  if (i >= 0) docentes[i] = Object.assign({}, docentes[i], { nombre, rol });
  else docentes.push({ nombre, correo, rol, panel: "" });

  await updateDoc(ref, { coTeacherEmails: correos });
  await setDoc(pref, Object.assign({}, priv, { docentes }), { merge: true });
  return { correo, nombre, rol };
}

/**
 * 15-sep · QUITAR A ALGUIEN DEL EQUIPO. Solo por el servidor (`stargateEquipo` con `quitar`): las reglas no dejan
 * tocar `coTeacherEmails` desde el navegador. El servidor no deja quitar a un vitalicio, ni a uno mismo, ni al último
 * referente, ni a quien aún tenga alumnado a su nombre (la consola lo pasa antes a otro docente).
 */
async function quitarDocente(perId, correo) {
  return EQUIPO.quitarDocente(perId, correo);
}

/**
 * ════════════ CO-REFERENTE DE TODO ════════════
 *
 * 🔴 «De forma general» no puede ser una casilla en un ajuste suelto, y la razón es la misma que la
 * del referente vitalicio: `misPERs` pregunta a FIRESTORE por los grupos donde tu correo está en
 * `coTeacherEmails`. Una marca global guardada en otro sitio no le haría ver ni un grupo — vería
 * «esta cuenta no lleva ningún grupo» con todos los permisos del mundo.
 *
 * Así que «general» significa: se escribe en CADA grupo, uno por uno. Devuelve en cuáles ha podido
 * y en cuáles no, porque con varios grupos algo puede fallar a mitad y callarlo sería peor que el
 * fallo: creerías que alguien tiene acceso a ocho grupos cuando lo tiene a seis.
 */
async function referenteEnTodos(persona, perIds) {
  // (15-sep · de una vez, en el servidor; y si aún no está desplegado, grupo a grupo como antes)
  try {
    return await EQUIPO.referenteEnTodos(persona, perIds);
  } catch (e) {
    if (!sinDesplegar(e)) throw e;
  }
  const hechos = [], fallos = [];
  for (const id of perIds) {
    try { await anadirDocente(id, Object.assign({}, persona, { rol: "referente" })); hechos.push(id); }
    catch (e) { fallos.push({ per: id, error: e.message }); }
  }
  return { hechos, fallos };
}

/**
 * ════════ LOS HUEVOS DE PASCUA ════════
 *
 * Norberto: «me encantaría esconder un huevo de Pascua en cada presentación. Si el estudiante lo
 * encuentra gana un sobre de cromos, un avatar o una bolsa de dinero».
 *
 * 🔴 Y preguntó bien la parte difícil: «¿tendría que crear una recompensa por presentación y
 * limitar a 1 por persona? ¿O una semanal, pero entonces uno podría reclamar la misma cada semana
 * sin encontrar el resto?». Las dos opciones tienen el mismo fallo: atan el límite a la RECOMPENSA,
 * y lo que hay que contar no es cuántos premios se lleva alguien — es CUÁNTOS HUEVOS DISTINTOS ha
 * encontrado.
 *
 * Así que el límite va en el HUEVO, no en el premio:
 *   · cada escondite tiene su id (`p1`, `p2`… uno por presentación) y viaja en el enlace;
 *   · el perfil guarda qué huevos ha abierto ya (`stargateHuevos`);
 *   · el premio es solo una consecuencia, y se puede repetir entre huevos sin problema.
 *
 * Con esto sobra crear ocho recompensas, y reclamar dos veces el mismo escondite es imposible
 * aunque el enlace circule por WhatsApp: el segundo intento ve su propia marca y no paga.
 */
/**
 * EN QUÉ GRUPO ESTÁ ESTA PERSONA.
 *
 * 🔴 Esto es lo que permite que el enlace del huevo NO lleve el grupo dentro — y por tanto que se
 * monte UNA vez por presentación y valga para todos los grupos y todos los años. Es la misma idea
 * que ya usan la llamada a filas y validar retos: el grupo se deduce de quién pulsa.
 *
 * Las fichas se buscan por `userId`, que es lo que ata a una persona con su expediente, y no por
 * correo: alguien puede cambiarse el correo visible, pero no su identidad de Google.
 */
async function misGruposDeAlumno(uid) {
  const r = await getDocs(query(collection(db, "student_profiles"), where("userId", "==", uid)));
  // 18-sep · `profe` viene de balde (la ficha ya está leída) y sirve para firmar el mensaje de la semana con su Comandante
  // (5-oct · y si es una ficha en modo fantasma: la puerta lo dice en su tarjeta)
  const fichas = r.docs.map(d => ({ ficha: d.id, per: d.data().projectId, profe: d.data().stargateProfe || "", fantasma: d.data().fantasma === true })).filter(x => x.per);
  // El nombre del grupo, para que la pantalla de «¿cómo entras hoy?» diga «PRUEBA HUMANA» y no
  // «prueba-humana». Son una o dos lecturas: nadie está alistado en diez grupos a la vez.
  // Y solo grupos de STARGATE: una ficha de GamificaPro en otro proyecto no es una Nave.
  // 19-sep · y la fecha de inicio (semana 1), en la misma lectura: la puerta la enseña bajo el nombre del grupo
  const grupos = await Promise.all(fichas.map(f => leerGrupo(f.per)
    .then(p => (p.exists() && (p.data().stargate || {}).version) ? { nombre: p.data().name || f.per, inicio: p.data().stargate.inicio || "",
      estado: estadoDelPER(p.data().stargate).estado } : null)
    .catch(() => null)));
  // (el curso terminado se sigue listando: Norberto, 19-sep, «me parece bien que un estudiante pueda acceder a un grupo
  // terminado»; la puerta lo pone debajo y lo marca)
  return fichas.map((f, i) => Object.assign(f, { nombreGrupo: grupos[i] && grupos[i].nombre, inicio: grupos[i] ? grupos[i].inicio : "",
    estado: grupos[i] ? grupos[i].estado : "" })).filter(f => f.nombreGrupo);
}

/**
 * BUSCAR UN GRUPO POR SU CÓDIGO DE CLASE, sin saber cuál es.
 *
 * 🔴 Esta es la pieza que faltaba para la puerta única. Hasta ahora el código solo se COMPROBABA:
 * `alistarse.html?per=X&codigo=Y` ya sabía a qué grupo iba y solo miraba si la clave cuadraba. Pero
 * Norberto quiere que el código sea la puerta de verdad — «una vez iniciada sesión, si no detecta
 * usuario, le pide introducir código de clase» —, y para eso el código tiene que ENCONTRAR el
 * grupo, no confirmarlo.
 *
 * Por qué se puede preguntar desde el navegador: la regla de `projects` es `allow read: if
 * isSignedIn()`, la misma por la que `misPERs` busca los grupos de un docente por su correo. Solo
 * se llega aquí con sesión abierta, así que quien pregunta ya tiene nombre.
 *
 * Y por qué no es un agujero: el código no da acceso a nada. Da de alta en un grupo, que es
 * exactamente lo que hace hoy el enlace de alistamiento que el docente reparte en clase — solo que
 * sin tener que llevar el id del grupo pegado en la URL.
 */
async function grupoPorCodigo(codigo) {
  const c = String(codigo || "").trim().toUpperCase();
  if (!c) return null;
  // 10-oct (noche) · «TODO ES TODO»: el código ya no se busca entre los grupos (no se pueden leer), sino por sí mismo
  // (`mod_codigos/{CÓDIGO}`, solo el exacto); y el grupo, por su tarjeta
  const id = await ALISTARSE.porCodigo(c);
  if (!id) return null;
  const p = await leerGrupo(id);
  const g = p.exists() ? { id: id, nombre: p.data().name, stargate: p.data().stargate || {} } : null;
  return g && g.stargate.version ? g : null;
}

async function huevosDe(perId) {
  const p = await leerGrupo(perId);
  return ((p.exists() ? p.data().stargate : null) || {}).huevos || [];
}

/**
 * ════════ LOS ESCONDITES, EN EL SERVIDOR ════════
 *
 * 🔴 12-sep · LA PRIMERA VERSIÓN LOS COBRABA EL NAVEGADOR DEL ALUMNO, Y NO PODÍA. Marcaba el escondite
 * en su ficha y luego se pagaba el premio: el sobre escribiendo `inventory`, la bolsa con
 * `applyXpDelta` en nombre del docente. Las reglas y el servidor —con razón— se lo niegan a un
 * alumno. Resultado: el escondite quedaba MARCADO como encontrado y el premio no llegaba nunca. Y
 * el tope «solo los tres primeros» se contaba en el navegador, así que dos pulsando a la vez se
 * colaban los dos. Lo destapó el laboratorio.
 *
 * El principio no cambia —el límite va en el ESCONDITE, no en el premio—, pero ahora cada escondite
 * ES una recompensa de GamificaPro con reclamación por enlace (`claimLinkedReward`, ya desplegada):
 *   · una por persona (`claimLinkMaxPerUser: 1`): el mismo enlace no paga dos veces;
 *   · el tope total, si lo hay (`claimLinkMaxTotal`), dentro de una TRANSACCIÓN del servidor;
 *   · y el tope por escuadrón (`claimLinkMaxPerSquad`) — «los tres primeros de cada clase», lo que
 *     Norberto pidió como «límite por grupo»;
 *   · el premio va DENTRO: un consumible con el mismo cofre que el sobre o el héroe de la tienda, o
 *     con `addCoins` si es una bolsa. Se abre con `consumeItem`, como cualquier cosa comprada.
 *
 * La lista que edita el referente sigue siendo `stargate.huevos` —una sola fuente—, y cada vez que
 * se guarda se regeneran sus recompensas. `inStore: false`: no aparecen en el Mercado.
 */
const idPremioHuevo = (perId, huevoId) => window.SG.PAQUETE.idPremioHuevo(perId, huevoId);

/**
 * 🔴 17-sep · LOS PREMIOS POR ENLACE, PARA VARIOS GRUPOS Y CON CÓDIGO SECRETO. Norberto: «¿valen para cualquier grupo?
 * Sería maravilloso que fueran para cualquier grupo para poder reciclarlos… una opción para marcar a qué grupos afecta
 * (con opción de TODOS)». Y: «es importante usar direcciones más difíciles: un usuario avispado puede cambiar el 1 por
 * el 2 y ganar otra recompensa». Y lo que pasó al probarlo: creó uno, no pulsó «Guardar», y desapareció.
 *
 * Cómo queda:
 *   · UN premio, UN enlace para todos sus grupos: `huevo.html?h=<id>&c=<código>`. La página busca en qué grupo está
 *     quien lo pulsa, como siempre; el premio existe en cada grupo al que se aplica (su recompensa `<grupo>__huevo_<id>`).
 *   · El CÓDIGO no está en la recompensa (esa la puede leer cualquiera con sesión): va solo su huella
 *     (`claimLinkHash`), y el servidor la comprueba al reclamar. Sin código, el identificador solo no da nada.
 *   · El catálogo vive en la parte PRIVADA de cada grupo (`privado/stargate.premiosEnlace`, un mapa por id): solo lo
 *     lee su equipo docente. Un premio de «todos» está en todos los grupos que lleva quien lo guarda.
 *   · Se guarda cada premio suyo, al tocarlo. Nada de un «Guardar» para toda la lista que se olvida.
 */
/*
 * 7-oct · LA FONTANERÍA ES DEL SDK DE GAMIFICAPRO (GP_SDK.premios, paso 5): el azar de verdad, la huella del código (la que
 * comprueba el servidor), el catálogo privado, guardar y quitar en un lote, leer la recompensa y la ficha a la vez, reclamar
 * (con el motivo del «no») y abrir en serie. Aquí queda lo de STARGATE: qué es cada premio (motor/paquete.js), a qué grupos
 * va, los textos y cómo se enseña lo que ha tocado.
 */
const PREMIOS = SDK.premios.crear(CTX);
const CATALOGO_PREMIOS = "premiosEnlace";
const azar = (n, abc) => SDK.premios.azar(n, abc);
const huellaPremio = (id, codigo) => SDK.premios.huella(id, codigo);
function premioNuevo(datos) {
  return Object.assign({ id: azar(10), codigo: azar(18, SDK.premios.ABC_CODIGO),
    tipo: "recompensa", nombre: "", premio: "sobre", heroe: "", cantidad: 0, sorteo: "", grupos: "todos",
    desde: 0, hasta: 0, limite: 0, porEscuadron: 0, activo: true, creado: Date.now() }, datos || {});
}
/** El catálogo de premios por enlace de estos grupos (los que pueda leer quien mira), con dónde está cada uno. */
async function premiosEnlaceDe(perIds) {
  const porId = {};
  await Promise.all((perIds || []).map(async per => {
    (await PREMIOS.catalogo(per, CATALOGO_PREMIOS)).forEach(x => {
      const id = x.id, ya = porId[id];
      if (!ya || Number(x.actualizado || 0) > Number(ya.actualizado || 0)) porId[id] = Object.assign({}, x, { en: ya ? ya.en : [] });
      porId[id].en.push(per);
    });
  }));
  return Object.values(porId).sort((a, b) => Number(b.creado || 0) - Number(a.creado || 0));
}
/** A qué grupos va: «todos» son todos los que lleva quien guarda; si no, los marcados que lleve. */
function destinosDe(item, gestionados) {
  return item.grupos === "todos" ? gestionados.slice() : (item.grupos || []).filter(g => gestionados.indexOf(g) >= 0);
}
/**
 * Guardar UN premio: en la parte privada de cada grupo al que va, su recompensa en cada uno (con la huella del código),
 * y fuera de los grupos a los que ya no va. Devuelve { en: [grupos donde está], saltados: [{per, motivo}] }.
 */
async function guardarPremioEnlace(item, gestionados) {
  item = Object.assign({}, item, { actualizado: Date.now() });
  const antes = item.en || [];
  delete item.en;
  const destinos = destinosDe(item, gestionados);
  const saltados = [], en = [];
  for (const per of destinos) {
    // el cofre del sobre, del héroe, de las cápsulas: los de la tienda de ESE grupo (mismo sorteo, mismas cartas)
    const premios = (await getDocs(query(collection(db, "rewards"), where("projectId", "==", per)))).docs.map(d => ({ id: d.id, ...d.data() }));
    const conCofre = premios.filter(r => r.consumeEffects && r.consumeEffects.lootBox);
    const sobre = conCofre.find(r => r.stargateTipo === "cromo"), heroe = conCofre.find(r => r.stargateTipo === "heroe");
    const cofres = {};
    conCofre.forEach(r => { if (/^(sobre_|capsula_)/.test(r.stargateTipo || "") && r.inStore !== false) cofres[r.stargateTipo] = r; });
    if (/^(sobre_|capsula_)/.test(item.premio) && !cofres[item.premio]) { saltados.push({ per, motivo: "no tiene ese premio en su tienda" }); continue; }
    if (item.premio === "participaciones" && !premios.some(r => r.id === item.sorteo)) { saltados.push({ per, motivo: "ese sorteo no es de este grupo" }); continue; }
    // (la recompensa, con la huella del código y sin él, y su entrada en lo privado: en la misma escritura)
    await PREMIOS.guardar(per, { rid: idPremioHuevo(per, item.id), item, campo: CATALOGO_PREMIOS,
      recompensa: window.SG.PAQUETE.premioDeHuevo(per, item, sobre, heroe, cofres) });
    en.push(per);
  }
  for (const per of antes.filter(g => en.indexOf(g) < 0 && gestionados.indexOf(g) >= 0)) await quitarDeGrupo(per, item.id);
  return { en, saltados };
}
async function quitarDeGrupo(per, id) {
  // cerrado y marcado (borrar la recompensa solo lo puede el dueño principal): quien lo reclamó lo conserva
  await PREMIOS.quitar(per, idPremioHuevo(per, id), CATALOGO_PREMIOS, id);
}
async function borrarPremioEnlace(item, gestionados) {
  for (const per of (item.en || []).filter(g => gestionados.indexOf(g) >= 0)) await quitarDeGrupo(per, item.id);
}
/** El enlace de un premio (directo: la página de STARGATE; con `embed`: la caja suelta para el Genially). */
function enlacePremio(item, embed) {
  return location.origin + "/huevo.html?h=" + encodeURIComponent(item.id) + "&c=" + encodeURIComponent(item.codigo || "") +
    (item.tipo === "huevo" ? "&t=h" : "&t=r") + (embed ? "&embed=1" : "");
}

async function guardarHuevos(perId, lista) {
  // el cofre del sobre y el del héroe se copian de la tienda del grupo: mismo sorteo, mismas cartas
  const premios = await getDocs(query(collection(db, "rewards"), where("projectId", "==", perId)));
  const conCofre = premios.docs.map(d => ({ id: d.id, ...d.data() }))
                              .filter(r => r.consumeEffects && r.consumeEffects.lootBox);
  const sobre = conCofre.find(r => r.stargateTipo === "cromo");
  const heroe = conCofre.find(r => r.stargateTipo === "heroe");
  // 14-sep · y los sobres y cápsulas nuevos (la cápsula legendaria se puede esconder en un enlace)
  const cofres = {};
  conCofre.forEach(r => { if (/^(sobre_|capsula_)/.test(r.stargateTipo || "") && r.inStore !== false) cofres[r.stargateTipo] = r; });
  const antes = await huevosDe(perId);

  const lote = writeBatch(db);
  lista.forEach(h => {
    lote.set(doc(db, "rewards", idPremioHuevo(perId, h.id)), window.SG.PAQUETE.premioDeHuevo(perId, h, sobre, heroe, cofres), { merge: true });
  });
  // los que se han quitado de la lista se CIERRAN (borrar lo puede solo el dueño principal del grupo)
  antes.filter(a => !lista.some(h => String(h.id) === String(a.id))).forEach(a => {
    lote.set(doc(db, "rewards", idPremioHuevo(perId, a.id)), { claimLinkEnabled: false, stargateBorrado: true }, { merge: true });
  });
  lote.update(doc(db, "projects", perId), { "stargate.huevos": lista });
  await lote.commit();
  return lista;
}

/**
 * CÓMO ESTÁ UN PREMIO POR ENLACE AHORA MISMO, antes de pulsar nada: para que la página enseñe «se
 * abre el lunes a las 10:00» o «ya lo tenías» en vez de un botón que luego dice que no.
 * `estado`: abierto · pronto · cerrado · pausado · agotado · borrado. Quien decide de verdad es el
 * servidor al reclamar; esto solo lo cuenta antes.
 */
const estadoDePremio = (R, ahora = Date.now()) => SDK.premios.estado(R, ahora);
async function estadoHuevo(perId, huevoId, fichaId) {
  const rid = idPremioHuevo(perId, huevoId);
  const { R, F, mio: yaEra, sinAbrir } = await PREMIOS.leer(perId, rid, fichaId);
  const H = (R && R.stargateHuevo) || {};
  const inv = Array.isArray(F.inventory) ? F.inventory : [];
  // el héroe del enlace: cuántas copias tiene ya (la burbuja «×2» y la oferta de NEBULA)
  const heroeId = H.premio === "heroe_fijo" && H.heroe ? perId + "__heroe_" + H.heroe : "";
  return { R, H, yaEra, estado: estadoDePremio(R), desde: Number(R && R.claimLinkStartsAt) || 0,
           hasta: Number(R && R.claimLinkEndsAt) || 0, tope: Number(R && R.claimLinkMaxTotal) || 0,
           reclamados: Number(R && R.claimLinkTotalClaimed) || 0,
           // reclamado pero sin abrir: se fue a mitad de elegir, o no se pudo abrir en su momento
           sinAbrir,
           copias: heroeId ? inv.filter(x => x === heroeId).length : 0 };
}
/** «el lunes 15 de septiembre a las 10:00», en la hora de quien lo lee. */
function cuandoEs(ms) {
  try {
    const d = new Date(ms), hoy = new Date(), man = new Date(Date.now() + 864e5);
    const hora = d.toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit" });
    if (d.toDateString() === hoy.toDateString()) return "hoy a las " + hora;
    if (d.toDateString() === man.toDateString()) return "mañana a las " + hora;
    return "el " + d.toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" }) + " a las " + hora;
  } catch (e) { return new Date(ms).toISOString(); }
}

/**
 * Reclamar un escondite. Devuelve qué ha tocado, o por qué no — con palabras, no con códigos.
 */
async function reclamarHuevo(perId, huevoId, fichaId, codigo) {
  const yo = await sesion();
  if (!yo) throw new Error("Entra con tu cuenta para reclamarlo");
  const rid = idPremioHuevo(perId, huevoId);
  const [r, f] = await Promise.all([getDoc(doc(db, "rewards", rid)), getDoc(doc(db, "student_profiles", fichaId))]);
  if (!r.exists() || r.data().stargateBorrado) throw new Error("Este escondite no existe en tu grupo.");
  if (!f.exists()) throw new Error("No encuentro tu ficha");
  const R = r.data(), H = R.stargateHuevo || {};
  if (((f.data().linkedRewardClaims || {})[rid] || 0) >= 1) return { yaEra: true, premio: H.premio };
  const heroeId = H.premio === "heroe_fijo" && H.heroe ? perId + "__heroe_" + H.heroe : "";
  const copias = heroeId ? (f.data().inventory || []).filter(x => x === heroeId).length : 0;
  if (R.claimLinkEnabled === false) throw new Error("Este premio está en pausa: tu docente lo abrirá cuando toque.");
  const est = estadoDePremio(R);
  if (est === "pronto") throw new Error("Todavía no se puede: se abre " + cuandoEs(R.claimLinkStartsAt) + ".");
  if (est === "cerrado") throw new Error("Se cerró " + cuandoEs(R.claimLinkEndsAt) + ". Llegaste tarde a este.");

  let reclamo;
  try {
    // (17-sep · con su código: el servidor comprueba la huella antes de dar nada; el «no», con su motivo, del SDK)
    const r = await PREMIOS.reclamar(rid, codigo);
    if (r.ya) return { yaEra: true, premio: H.premio };
    reclamo = r.respuesta;
  } catch (e) {
    const m = String((e && e.message) || "");
    if (e && e.motivo === "agotado")
      throw new Error("Llegaste tarde: este ya lo encontraron " + (R.claimLinkMaxTotal || "todas las") + " personas que podían.");
    // la ventana, dicha por el servidor (si el reloj de este equipo no coincide con el suyo)
    if (e && e.motivo === "pronto") throw new Error("Todavía no se puede: se abre " + cuandoEs(R.claimLinkStartsAt) + ".");
    if (e && e.motivo === "cerrado") throw new Error("Se cerró " + cuandoEs(R.claimLinkEndsAt) + ". Llegaste tarde a este.");
    throw new Error(m.replace(/^Lo siento, /, "") || "No he podido reclamarlo.");
  }
  /**
   * 🔴 13-sep · EL HÉROE DEL ENLACE QUE YA TENÍAS NO SE ABRE SOLO. Norberto: «se le ofrece mantenerlo
   * aunque esté repetido, cobrar 40 créditos o un sobre». Queda reclamado y sin abrir, y la página
   * pregunta (`resolverHeroeRepetido`). Si se va sin elegir, al volver se le pregunta otra vez.
   */
  // 14-sep · participaciones del sorteo: no hay nada que abrir, ya están sumadas en su ficha
  if (H.premio === "participaciones") {
    const t = H.sorteo ? await getDoc(doc(db, "rewards", H.sorteo)).catch(() => null) : null;
    const S = (t && t.exists() && t.data().stargateSorteo) || {};
    return { ok: true, premio: "participaciones", nombre: R.title || "",
             detalle: { tipo: "participaciones", n: Number((reclamo && reclamo.participaciones) || H.cantidad || 1), sorteo: S.premio || "", fecha: Number(S.fecha || 0) } };
  }
  if (copias > 0) {
    const b = cartaDeBotin(heroeId);
    return { ok: true, premio: H.premio, repetido: true, copias: copias, nombre: R.title || "",
             detalle: { tipo: "heroe", clave: H.heroe, nombre: b.nombre, rareza: b.rareza } };
  }
  return abrirHuevo(perId, huevoId, fichaId, R);
}

/**
 * Abrir un premio por enlace ya reclamado: se consume (el sobre, tres veces) y se cuenta qué ha
 * tocado. Sirve al reclamar y también para el que se quedó sin abrir.
 */
async function abrirHuevo(perId, huevoId, fichaId, R_) {
  const rid = idPremioHuevo(perId, huevoId);
  const R = R_ || (await getDoc(doc(db, "rewards", rid))).data() || {};
  const H = R.stargateHuevo || {};
  // Y se abre en el momento: es un regalo, no un paquete que haya que ir a buscar al álbum. En serie (a la vez se pisarían);
  // lo que no se abra queda en el inventario y se abre desde el álbum.
  const usos = Math.max(1, Number(R.maxUses || 1));
  const { abiertos, resultados } = await PREMIOS.abrir(perId, rid, fichaId, usos);
  const sacadas = botines(resultados);
  let detalle = null;
  // 14-sep · los sobres nuevos se enseñan como el sobre; las cápsulas, como el héroe
  if (H.premio === "sobre" || /^sobre_/.test(H.premio || "")) detalle = { tipo: "sobre", cartas: sacadas.map(cartaDeBotin) };
  else if (H.premio === "heroe" || H.premio === "heroe_fijo" || /^capsula_/.test(H.premio || "")) {
    const b = sacadas[0] ? cartaDeBotin(sacadas[0]) : (H.heroe ? cartaDeBotin(perId + "__heroe_" + H.heroe) : null);
    detalle = { tipo: "heroe", nombre: b ? b.nombre : "", clave: b ? b.clave : "", rareza: b ? b.rareza : "" };
  } else if (H.premio === "bolsa") detalle = { tipo: "bolsa", creditos: Number(H.cantidad || H.creditos || 50) };
  else if (H.premio === "xp") detalle = { tipo: "xp", xp: Number(H.cantidad || 100) };
  // 🔴 Si no se ha podido abrir, se dice: el premio está en su inventario y se abre desde la Nave. Lo
  // contrario —«+50 ◈, ya está en tu cuenta» con el saldo quieto— es lo que pasó la primera vez.
  if (usos > 0 && !abiertos) detalle = Object.assign({}, detalle || {}, { sinAbrir: true });
  return { ok: true, premio: H.premio, detalle: detalle, nombre: R.title || "" };
}

/**
 * EL HÉROE REPETIDO DE UN ENLACE: lo que elige el recluta en la oferta de NEBULA.
 *   · 'quedar'   → se abre como cualquier otro (una copia más, la burbuja pasa a ×2);
 *   · 'creditos' → 40 ◈, en el servidor (`stargateHeroeRepetido`), sin abrirlo;
 *   · 'sobre'    → un sobre de cromos que se abre aquí mismo, carta a carta.
 */
async function resolverHeroeRepetido(perId, huevoId, fichaId, opcion) {
  const rid = idPremioHuevo(perId, huevoId);
  if (opcion === "quedar") return abrirHuevo(perId, huevoId, fichaId);
  const r = await llamar("stargateHeroeRepetido", { projectId: perId, rewardId: rid, opcion: opcion });
  if (opcion === "creditos") return { ok: true, premio: "bolsa", detalle: { tipo: "bolsa", creditos: Number(r.creditos || 40) } };
  const sacadas = botines((await PREMIOS.abrir(perId, r.rewardId, fichaId, Number(r.usos || 3))).resultados);
  return { ok: true, premio: "sobre", detalle: { tipo: "sobre", cartas: sacadas.map(cartaDeBotin), sinAbrir: !sacadas.length } };
}

/** Lo que ha salido de cada `consumeItem` (el botín, o lo obtenido), sin los que no dan nada. */
const botines = (resultados) => (resultados || []).map(c => c && (c.botin || c.obtenido)).filter(Boolean);
/** Lo que devuelve un cofre, dicho como lo espera la pantalla del escondite: {clave, nombre, rareza}. */
function cartaDeBotin(b) {
  // `consumeItem` devuelve el botín como el ID de la recompensa, en cadena («grupo__cromo_P1_bran»)
  const id = typeof b === "string" ? b : String((b && (b.rewardId || b.id)) || "");
  const clave = id.split("__").pop().replace(/^(cromo|heroe)_/, "");
  const cat = window.SG_CATALOGO || {};
  const x = (cat.cromos || []).concat(cat.heroes || []).find(c => c.clave === clave) || {};
  const tipo = id.split("__").pop().indexOf("heroe_") === 0 ? "heroe" : "cromo";
  return { clave: clave, tipo: tipo, nombre: x.nombre || (b && (b.title || b.nombre)) || clave, rareza: x.rareza || "" };
}

async function nuevoCodigo(perId) {
  // (7-oct · GP_SDK.equipo; la receta del código, la de STARGATE)
  return EQUIPO.nuevoCodigo(perId, window.SG.PAQUETE.codigoNuevo);
}

/**
 * ════════════ PREMIOS A MANO ════════════
 * Lo que el docente reparte en clase: unos xp por una intervención buena, unos créditos por ayudar,
 * una carta de regalo. No sustituye a los retos — los complementa: es la gasolina de la clase en
 * directo, y es lo que convierte «participar» en algo que pasa de verdad.
 */
async function premiar(perId, fichaId, { xp = 0, creditos = 0, motivo = "" } = {}) {
  const f = await getDoc(doc(db, "student_profiles", fichaId));
  if (!f.exists()) throw new Error("No encuentro la ficha");
  const d = f.data();
  await llamar("applyXpDelta", {
    projectId: perId, studentProfileId: fichaId, userId: d.userId,
    deltaXp: Number(xp) || 0, deltaCoins: Number(creditos) || 0,
    source: AJUSTE_DOCENTE, details: motivo || "Premio en clase"
  });
}

/**
 * PREMIAR EN CLASE, a uno o a varios: una carta, un sobre, un héroe (al azar o elegido) o un adorno.
 * Lo hace el servidor (`stargateRegalar`), una transacción por estudiante. Devuelve, por ficha, qué
 * le ha tocado ya con nombre: [{ ficha, piezas: [{clave, nombre, rareza, tipo}], ya?, error? }].
 */
async function regalarEnClase(perId, fichas, regalo) {
  const r = await llamar("stargateRegalar", { projectId: perId, fichas: fichas, regalo: regalo });
  const nombreAdorno = { marco: "Marco dorado", fondo: "Fondo de ficha", titulo: "Título de recluta" };
  return (r.resultados || []).map(x => Object.assign({}, x, {
    piezas: (x.piezas || []).map(id => regalo.tipo === "adorno"
      ? { clave: regalo.cual, nombre: nombreAdorno[regalo.cual] || "Adorno", tipo: "adorno" }
      : cartaDeBotin(id))
  }));
}

/**
 * QUIÉN ESTÁ EN CLASE HOY: quien ha respondido a una llamada a filas del grupo desde las 00:00.
 * Norberto: «un sitio donde se vean los que han respondido a la llamada, los que tengo en clase en
 * directo, para seleccionar uno o varios y premiarlos, o sacar uno al azar y preguntarle». Vale
 * aunque la llamada ya se haya cerrado: la clase sigue. Devuelve los uid, en orden de llegada.
 */
/**
 * 22-dic · LAS LLAMADAS A FILAS DEL GRUPO, para «Tu clase en tres pasos» de la consola: solo cuándo se abrió cada una (ni quién fichó).
 * Son dos lecturas; la consola las pide una vez por visita.
 */
async function historialLlamadas(perId) {
  return ((await ASISTENCIA.historial(perId)) || {}).llamadas || [];
}
async function presentesDeHoy(perId) {
  const hoy = new Date(); hoy.setHours(0, 0, 0, 0);
  // 27-oct · solo los fichajes de hoy, no el curso entero en cada cambio (GamificaPro, docs/AHORRO_MODS.md §1.1, S5; índice
  // projectId + registeredAt). Sin el índice todavía, como antes: el filtro de abajo deja lo mismo
  const r = await getDocs(query(collection(db, FICHAJES), where("projectId", "==", perId), where("registeredAt", ">=", hoy)))
    .catch(() => getDocs(query(collection(db, FICHAJES), where("projectId", "==", perId))));
  const t = x => { const v = x.registeredAt; return v && v.toDate ? v.toDate() : new Date(v || 0); };
  const vistos = {};
  return r.docs.map(d => d.data()).filter(x => t(x) >= hoy)
    .sort((a, b) => t(a) - t(b))
    .filter(x => x.userId && !vistos[x.userId] && (vistos[x.userId] = true))
    .map(x => x.userId);
}

/**
 * ════════ EL ZOCO ESTELAR ════════ (el trueque entre reclutas; lo hace el servidor: functions/stargateZoco.js)
 * Aquí solo se LEE —lo puesto en el Zoco del grupo y mis tratos— y se PIDE: poner, ofertar,
 * responder. Nada de esto toca créditos ni inventario desde el navegador.
 */
/** 8-oct · el Zoco y los tratos del grupo, en su sitio (`sitioDe`); cada uno, como lo daba la vieja. */
const delZoco = async (perId) => {
  const [Z, T] = await Promise.all([sitioDe("stargate_zoco", perId), sitioDe("stargate_tratos", perId)]);
  return { Z, T, z: collection(db, Z.coleccion), t: collection(db, T.coleccion) };
};
const conId = (s) => (d) => ({ id: d.id, ...s.leer(d.data()) });
async function zocoDatos(perId) {
  const yo = await sesion();
  const C = await delZoco(perId), T = C.t;
  const [anuncios, vendo, compro] = await Promise.all([
    getDocs(query(C.z, where("projectId", "==", perId), where("estado", "==", "abierto"))),
    yo ? getDocs(query(T, where("projectId", "==", perId), where("vende.uid", "==", yo.uid))) : Promise.resolve({ docs: [] }),
    yo ? getDocs(query(T, where("projectId", "==", perId), where("compra.uid", "==", yo.uid))) : Promise.resolve({ docs: [] })
  ]);
  let tratos = vendo.docs.concat(compro.docs).map(conId(C.T));
  // un trato mío que caducó sin respuesta: se le pide al servidor que lo cierre (y devuelva lo
  // apartado) antes de enseñarlo. Sin tareas programadas: la caducidad es perezosa.
  const caducados = tratos.filter(t => t.estado === "abierto" && Number(t.caduca || 0) < Date.now());
  if (caducados.length && !zocoDatos._cerrando) {
    zocoDatos._cerrando = true;
    try {
      await llamar("stargateZocoResponder", { tratoId: caducados[0].id, accion: "caducar" }).catch(() => null);
      return await zocoDatos(perId);
    } finally { zocoDatos._cerrando = false; }
  }
  tratos = tratos.sort((a, b) => Number(b.actualizado || b.creado || 0) - Number(a.actualizado || a.creado || 0));
  return { uid: yo ? yo.uid : "", anuncios: anuncios.docs.map(conId(C.Z))
    .sort((a, b) => Number(b.creado || 0) - Number(a.creado || 0)), tratos };
}
/** Todos los tratos del grupo (el docente): el registro y deshacer. */
async function zocoTratosGrupo(perId) {
  const C = await delZoco(perId), r = await getDocs(query(C.t, where("projectId", "==", perId)));
  return r.docs.map(conId(C.T)).sort((a, b) => Number(b.actualizado || 0) - Number(a.actualizado || 0));
}
/**
 * 20-sep · LO PUESTO EN EL ZOCO DE UN GRUPO, para el profesorado. La ficha de cada recluta dice qué tiene puesto a
 * cambiar (Norberto: «si miro la ficha de un estudiante, ¿veo… lo que ha puesto en el Zoco?»), y la pantalla del
 * Zoco lo cruza con los tratos. Lo abierto y lo cerrado: retirar algo también es parte de la historia.
 */
async function zocoAnunciosGrupo(perId) {
  const C = await delZoco(perId), r = await getDocs(query(C.z, where("projectId", "==", perId)));
  return r.docs.map(conId(C.Z)).sort((a, b) => Number(b.creado || 0) - Number(a.creado || 0));
}
const zocoPoner = (perId, piezas) => llamar("stargateZocoPoner", { projectId: perId, piezas });
const zocoRetirar = (anuncioId) => llamar("stargateZocoRetirar", { anuncioId });
const zocoOfertar = (anuncioId, ofrece, mensaje) => llamar("stargateZocoOfertar", { anuncioId, ofrece, mensaje: mensaje || "" });
const zocoResponder = (tratoId, accion, extra) => llamar("stargateZocoResponder", Object.assign({ tratoId, accion }, extra || {}));
const zocoDeshacer = (tratoId) => llamar("stargateZocoDeshacer", { tratoId });

/**
 * ════════ EL GRAN SORTEO ════════ (14-sep). Un sorteo son dos recompensas —el premio y la
 * participación— que arma `SG.PAQUETE.docsDeSorteo` (la misma receta que al crear el grupo). Crearlo
 * y cambiarlo lo hace el docente (las reglas le dejan escribir sus recompensas); SORTEARLO, el
 * servidor (`stargateSortear`): elige él, con peso por participaciones y sin repetir ganador.
 */
async function crearSorteo(perId, s) {
  const p = await getDoc(doc(db, "projects", perId));
  if (!p.exists()) throw new Error("No existe el grupo «" + perId + "»");
  const S = p.data().stargate || {};
  const [premio, ticket] = window.SG.PAQUETE.docsDeSorteo(s, { inicio: S.inicio, pausas: S.pausas || [],
    tipo: S.tipo === "PUA" ? "PUA" : "REGULAR", cat: window.SG_CATALOGO });
  const lote = writeBatch(db);
  [premio, ticket].forEach(x => {
    const { id, ...resto } = x;
    lote.set(doc(db, "rewards", perId + "__" + id), Object.assign({}, resto, conIdsDeDocumento(perId, x)));
  });
  await lote.commit();
  return { ticket: perId + "__" + ticket.id, premio: perId + "__" + premio.id };
}
/** Cambiar un sorteo que aún no se ha hecho: el premio y la participación, en una escritura. */
async function guardarSorteo(perId, ticketDoc, c) {
  const [t, p] = await Promise.all([getDoc(doc(db, "rewards", ticketDoc)), getDoc(doc(db, "projects", perId))]);
  const S = (p.exists() && p.data().stargate) || {};
  c = Object.assign({ inicio: S.inicio, pausas: S.pausas || [] }, c);
  if (!t.exists() || t.data().projectId !== perId) throw new Error("Ese sorteo no existe en este grupo.");
  if (t.data().isRaffleCompleted) throw new Error("Este sorteo ya se ha hecho: no se puede cambiar.");
  const premio = String(c.premio || "").trim() || "El premio del sorteo";
  const ganadores = Math.max(1, Math.floor(Number(c.ganadores) || 1));
  const lote = writeBatch(db);
  lote.update(doc(db, "rewards", ticketDoc), {
    title: "Participación · " + premio, description: String(c.descripcion || ""),
    cost: Math.max(0, Math.floor(Number(c.coste) || 0)), maxPerUser: Number(c.maximo) > 0 ? Math.floor(Number(c.maximo)) : null,
    availableFrom: Number(c.desde), availableUntil: Number(c.fecha), ticketDeadline: Number(c.fecha),
    "stargateSorteo.premio": premio, "stargateSorteo.ganadores": ganadores, "stargateSorteo.fecha": Number(c.fecha),
    "stargateSorteo.desde": Number(c.desde), "stargateSorteo.fijo": true, "stargateSorteo.semanaSorteo": null,
    // la Nave lo enseña desde la semana de su fecha de venta
    stargateSemana: Math.max(1, SDK.semanas.semanaDelCurso(c.inicio || "", c.pausas || [], Number(c.desde)) || 1) });
  lote.update(doc(db, "rewards", t.data().linkedItemId), { title: premio, description: String(c.descripcion || ""),
    globalStock: ganadores, globalStockInitial: ganadores });
  await lote.commit();
}
/**
 * 🌐 17-sep · SORTEOS PARA VARIOS GRUPOS. Norberto: «lo mismo con ofertas y sorteos: comparten la misma página de
 * configuración, pero puedo ajustar individualmente a qué grupos afecta (todos o unos pocos)». Un sorteo es el MISMO en
 * todos sus grupos porque lleva el mismo identificador (`stargateId`): cada grupo tiene su bombo, su venta y su sorteo en
 * directo (así lo hace el servidor), y la configuración se escribe en todos a la vez.
 */
async function sorteosDeGrupos(perIds) {
  const porId = {};
  for (const per of perIds || []) {
    let r; try { r = await getDocs(query(collection(db, "rewards"), where("projectId", "==", per), where("systemEffect", "==", "lottery_ticket"))); } catch (e) { continue; }
    r.docs.forEach(d => {
      const x = Object.assign({ docId: d.id }, d.data()), k = x.stargateId || d.id.split("__").pop();
      (porId[k] = porId[k] || { id: k, grupos: [] }).grupos.push({ per: per, ticket: x });
    });
  }
  return Object.values(porId);
}
async function participacionesEn(per, ticketDoc) {
  const r = await getDocs(query(collection(db, "student_profiles"), where("projectId", "==", per)));
  return r.docs.reduce((a, d) => a + Number(((d.data().lotteryEntries) || {})[ticketDoc] || 0), 0);
}
/** Crear o cambiar un sorteo en estos grupos (en los que ya lo tienen se cambia; en los demás se crea). Los hechos no se tocan. */
async function sorteoEnGrupos(s, destinos) {
  const ya = {}; (await sorteosDeGrupos(destinos)).filter(x => x.id === s.id).forEach(x => x.grupos.forEach(g => { ya[g.per] = g.ticket; }));
  const hechos = [];
  for (const per of destinos) {
    const t = ya[per];
    if (t && t.isRaffleCompleted && !t.stargateRetirado) { hechos.push(per); continue; }
    if (t && !t.stargateRetirado) await guardarSorteo(per, t.docId, s);
    else if (t && t.stargateRetirado) { await updateDoc(doc(db, "rewards", t.docId), { isRaffleCompleted: false, stargateRetirado: false, raffleResolvedBy: null, raffleResolvedAt: null }); await guardarSorteo(per, t.docId, s); }
    else await crearSorteo(per, s);
  }
  return { hechos };
}
/**
 * Quitar un sorteo de UN grupo: solo si allí nadie tiene participaciones (si no, habría papeletas pagadas sin sorteo).
 * Se marca «retirado» (cerrado y sin ganadores): la Nave deja de venderlo y el servidor no lo sortea.
 */
async function retirarSorteo(per, ticketDoc) {
  const n = await participacionesEn(per, ticketDoc);
  if (n > 0) throw new Error("Ahí ya hay " + n + (n === 1 ? " participación" : " participaciones") + ": no se puede quitar (haz el sorteo o regálalo).");
  await updateDoc(doc(db, "rewards", ticketDoc), { isRaffleCompleted: true, raffleWinnerIds: [], raffleWinnerNames: [], raffleResolvedAt: Date.now(),
    raffleResolvedBy: "retirado", stargateRetirado: true, availableUntil: Date.now() });
}
/**
 * 🌐 LAS OFERTAS PARA VARIOS GRUPOS. Las crea el servidor en cada grupo (con sus unidades según SUS inscritos); se atan
 * con `stargateComun` y lo que se haga con una (alargar, unidades, cancelar) se hace en todas.
 */
async function ofertasDeGrupos(perIds) {
  const porId = {};
  for (const per of perIds || []) {
    let r; try { r = await getDocs(query(collection(db, "rewards"), where("projectId", "==", per), where("stargateTipo", "==", "oferta"))); } catch (e) { continue; }
    r.docs.forEach(d => {
      const x = Object.assign({ docId: d.id }, d.data()), k = x.stargateComun || d.id;
      (porId[k] = porId[k] || { id: k, comun: !!x.stargateComun, grupos: [] }).grupos.push({ per: per, oferta: x });
    });
  }
  return Object.values(porId);
}
async function crearOfertaEnGrupos(datos, destinos) {
  const comun = "of" + azar(10), fallos = [];
  for (const per of destinos) {
    try {
      const r = await oferta(per, "crear", datos);
      if (r && r.oferta && destinos.length > 1) await updateDoc(doc(db, "rewards", r.oferta), { stargateComun: comun });
    } catch (e) { fallos.push({ per: per, motivo: e.message }); }
  }
  return { comun, fallos };
}
async function ofertaEnGrupos(docs, accion, datos) {
  const fallos = [];
  for (const g of docs) { try { await oferta(g.per, accion, Object.assign({ ofertaId: g.docId }, datos || {})); } catch (e) { fallos.push({ per: g.per, motivo: e.message }); } }
  return { fallos };
}
/*
 * 7-oct · VALES, SORTEOS Y OFERTAS, del SDK de GamificaPro (GP_SDK.economia, paso 11): lo que mueve créditos lo decide el
 * servidor; aquí solo se pide. Sortear va por `modSortear`, el sorteo del motor: el mismo `sortearAhora` que `stargateSortear`
 * (en un grupo de STARGATE, con el mod «stargate» de siempre) y el mismo candado (solo el referente).
 */
const sortear = (perId, ticketDoc) => ECONOMIA.sortear(perId, ticketDoc);
// 14-sep · los sorteos que ya han pasado su fecha se resuelven solos al entrar cualquiera del grupo
const sorteosPendientes = (perId) => ECONOMIA.sorteosPendientes(perId);
// 14-sep · las ofertas de la semana: la automática (la pide la Nave al entrar), comprar, y lo del referente
const oferta = (perId, accion, datos) => ECONOMIA.oferta(perId, accion, datos);

/** Quién ha fichado en una llamada, para verlo en directo desde el puesto de mando. */
/**
 * 18-sep · ¿YA FICHÉ EN ESTA LLAMADA? Norberto: «la llamada a filas aparece todo el rato si el estudiante cierra la
 * ventana o cambia». Es que «ya he fichado» solo vivía en la memoria de la pestaña. Esto lo pregunta al servidor.
 * (Dos igualdades y una de ellas es su uid: es lo que dejan leer las reglas, y no hace falta índice nuevo.)
 */
/**
 * 22-dic · FICHAR VIENDO LA GRABACIÓN (GamificaPro sdk/diferido.js y la función `modDiferido`). El docente pone en una clase ya dada una
 * pregunta que solo se contesta viendo la grabación; quien no pudo venir la responde y ficha. La respuesta no llega nunca a la web.
 */
let DIFERIDO = null;
function diferido() {
  const G = window.GP && window.GP.diferido;
  if (!DIFERIDO && G) DIFERIDO = G.crear({ fs: CTX.fs, llamar });
  if (!DIFERIDO) throw new Error("No se ha podido cargar. Recarga la página.");
  return DIFERIDO;
}
/** Las clases que esta persona puede fichar con la grabación (`mia`: si esa llamada es de su escuadrón). Casi siempre, ninguna. */
async function diferidosPendientes(perId, mia) {
  const yo = await sesion();
  return yo ? diferido().pendientes(perId, yo.uid, { mia: mia }) : [];
}
/** Las clases recientes en las que YO pasé lista, con su pregunta si la tienen puesta. */
async function misClasesGrabadas(perId) {
  const yo = await sesion();
  return yo ? diferido().clases(perId, { mia: (s) => s.teacherId === yo.uid }) : [];
}
async function abrirDiferido(perId, sesionId, o) { return diferido().abrir(perId, sesionId, o); }
async function cerrarDiferido(perId, sesionId) { return diferido().cerrar(perId, sesionId); }
async function ficharDiferido(perId, sesionId, fichaId, respuesta) { return diferido().fichar(perId, sesionId, fichaId, respuesta); }

async function yaFiche(sesionId, uid) {
  return ASISTENCIA.yaFiche(sesionId, uid);
}

async function fichajesDe(sesionId) {
  return ASISTENCIA.fichajes(sesionId);
}

/**
 * ════════ 15-sep · LOS PROFES REFERENTES, SUS INVITACIONES Y LAS CONEXIONES DEL PROFESORADO ════════
 * Norberto: «no sé con qué email iniciarán sesión, ¿podrías autodetectarlo y convertirlas en referentes?» y
 * «una página de profesores: veo todos los profes que son o han sido, los convierto (o quito) de referente…».
 * Por nombre NO se puede (cualquiera se pone ese nombre en Google): el Mando crea una INVITACIÓN de un solo
 * uso, y quien la abre con su cuenta queda como referente (las reglas lo atan en una sola escritura).
 * Referente = puede crear grupos y ve lo de referente. Los vitalicios lo son siempre.
 */
async function referenteGlobal(correo) {
  return EQUIPO.referenteGlobal(correo, (c) => REFERENTES_VITALICIOS.indexOf(c) >= 0);
}
async function crearInvitacion(nombre) {
  return EQUIPO.crearInvitacion(nombre, (t) => location.origin + "/invitacion.html?t=" + t, TEXTOS_EQUIPO);
}
async function leerInvitacion(t) {
  return EQUIPO.leerInvitacion(t);
}
async function canjearInvitacion(t) {
  const r = await EQUIPO.canjearInvitacion(t, TEXTOS_EQUIPO);
  if (r.ok && !r.ya) {
    try { localStorage.setItem("sgEsReferente", "1"); localStorage.setItem("sgEsDocente", "1"); document.dispatchEvent(new CustomEvent("sg:rol")); } catch (e) {}
    anotarConexion().catch(() => {});
  }
  return r;
}
/** Solo el Mando: la lista de invitaciones, la de referentes, poner o quitar uno, y las conexiones. */
async function invitaciones() {
  return EQUIPO.invitaciones();
}
async function referentes() {
  return EQUIPO.referentes();
}
async function ponerReferente(correo, activo, nombre) {
  await EQUIPO.ponerReferente(correo, activo, nombre, TEXTOS_EQUIPO);
}
async function profes() {
  // 8-oct (tanda 2b) · en mod_profes, solo las de STARGATE (lo que deja leer la regla), cada una como la daba la vieja
  const q = PROFES.nueva ? query(collection(db, PROFES.coleccion), where("mod", "==", PROFES.mod)) : collection(db, PROFES.coleccion);
  return (await getDocs(q)).docs.map(d => ({ id: PROFES.idViejo(d.id), ...PROFES.leer(d.data()) }));
}
async function anotarConexion() {
  const yo = await sesion(); if (!yo) return;
  const k = "sgConexion:" + yo.uid;
  try { if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, "1"); } catch (e) {}
  const ref = fichaDocenteRef(yo.uid), d = await getDoc(ref), x = d.exists() ? d.data() : {}, ahora = Date.now();
  // 🔴 23-sep · CON `merge`. Sin él, cada sesión nueva REESCRIBÍA la ficha entera y se llevaba lo que el docente había
  // guardado en ella: su comandante (`avatar`), sus mensajes del foro (`foros`) y su modo (`modo`). Así salía el
  // Capitán en «El mensaje» de Norberto aunque hubiera elegido comandante.
  await setDoc(ref, fichaDocenteDatos({ uid: yo.uid, correo: yo.correo, nombre: yo.nombre || x.nombre || "", foto: yo.foto || x.foto || "",
    primera: x.primera || ahora, ultima: ahora, n: (x.n || 0) + 1, ultimas: (x.ultimas || []).concat(ahora).slice(-20) }), { merge: true });
}
/**
 * 18-sep · EL PANEL DEL DOCENTE. Norberto: «que los docentes también puedan coger avatares… un panel del docente con sus
 * grupos, su avatar, sus datos, algunas estadísticas». El avatar es una clave de assets/img/avatares/comandantes/ (c1…),
 * guardada en su propia ficha de conexión (stargate_profes/{uid}; 8-oct, tanda 2b: en mod_profes), que solo lee él y el Mando.
 */
async function miFichaDocente() {
  const yo = await sesion(); if (!yo) return null;
  const d = await getDoc(fichaDocenteRef(yo.uid));
  return Object.assign({ uid: yo.uid, correo: yo.correo, nombre: yo.nombre || "", foto: yo.foto || "" }, d.exists() ? PROFES.leer(d.data()) : {});
}
/**
 * 🔴 23-sep · TU COMANDANTE EN TU GRUPO. El rótulo de «El mensaje», la orden de la semana y la tarjeta de «Quiénes somos»
 * llevan tu retrato, y los ve tu alumnado, que no puede leer tu ficha: la clave se copia al grupo
 * (`stargate.avatares[tu nombre en su equipo]`). Solo escribe si falta o ha cambiado. Lo usan la Nave del Comandante
 * (en todos tus grupos al entrar o al cambiar de comandante) y la sesión (si proyectas y aún no estaba).
 */
async function avatarEnGrupo(perId, nombre, clave) {
  nombre = String(nombre || "").trim(); clave = String(clave || "").trim();
  if (!perId || !nombre || !clave) return false;
  const ref = doc(db, "projects", perId), pd = await getDoc(ref);
  const A = Object.assign({}, ((((pd.exists() ? pd.data() : {}) || {}).stargate) || {}).avatares || {});
  if (A[nombre] === clave) return false;
  A[nombre] = clave;
  await updateDoc(ref, { "stargate.avatares": A });
  return true;
}
/** 28-sep · LA CITA DEL COMANDANTE en el grupo (`stargate.citas[tu nombre]`), igual que el retrato: vacía, se quita. */
async function citaEnGrupo(perId, nombre, cita) {
  nombre = String(nombre || "").trim(); cita = String(cita || "").replace(/\s+/g, " ").trim().slice(0, 160);
  if (!perId || !nombre) return false;
  const ref = doc(db, "projects", perId), pd = await getDoc(ref);
  const C = Object.assign({}, ((((pd.exists() ? pd.data() : {}) || {}).stargate) || {}).citas || {});
  if ((C[nombre] || "") === cita) return false;
  if (cita) C[nombre] = cita; else delete C[nombre];
  await updateDoc(ref, { "stargate.citas": C });
  return true;
}
/**
 * 🔴 29-sep · LA ACADEMIA DE LA CERO (academia.html), el curso del profesorado. Norberto: «los profes se unirán a través de un
 * enlace, así ya les obligamos a usar una cuenta de Google… así cuando cree un grupo nuevo, puedo ver ya la lista de profes
 * registrados y marcar con tic para añadirlos». Cada docente, SU documento: `stargate_formacion/{uid}` con sus hitos (`pasos`),
 * su diseño, sus preguntas, lo que opina de cada juego y cuánto lleva (`avance`). `claude` (las respuestas y los ajustes de su
 * camino) solo lo escribe la revisión diaria, con la cuenta de servicio: las reglas no dejan tocarlo desde el navegador.
 * 8-oct (tanda 2c) · entera en `mod_formacion/stargate__{uid}` (`SDK.sitio("stargate_formacion", null)`): la suya se lee de ahí y
 * vuelve como la daba la vieja; la escribe el servidor (`modFormacion`), como desde esta mañana.
 */
const FORMACION = SDK.sitio("stargate_formacion", null);
const academiaRef = (uid) => doc(db, FORMACION.coleccion, FORMACION.id(uid));
const ACADEMIA_CAMPOS = ["alias", "pasos", "diseno", "preguntas", "feedback", "avance"];
async function academiaMia() {
  const yo = await sesion(); if (!yo) return null;
  const d = await getDoc(academiaRef(yo.uid));
  return d.exists() ? FORMACION.leer(d.data()) : null;
}
async function academiaGuardar(campos, opciones) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta de Google.");
  const limpio = {};
  ACADEMIA_CAMPOS.forEach((k) => { if (campos[k] !== undefined) limpio[k] = campos[k]; });
  // 8-oct · lo guarda el servidor (GamificaPro: `modFormacion`, mod «stargate»): el mismo documento, con su correo verificado.
  // 9-oct · la primera vez, solo con invitación (su correo autorizado por Norberto o `invitacion`, el token de su enlace)
  const inv = opciones && opciones.invitacion ? { invitacion: String(opciones.invitacion) } : {};
  // 9-oct · «¿Eres DOCENTE o ESTUDIANTE?»: quien dice ser docente pide entrar (y espera la bendición de Norberto)
  if (opciones && opciones.solicitud === "docente") inv.solicitud = "docente";
  await llamar("modFormacion", Object.assign({ mod: "stargate", accion: "guardar", campos: limpio, nombre: String(yo.nombre || "") }, inv));
}
/**
 * 🔴 9-oct · INVITAR A LA ACADEMIA (solo el Mando). Norberto: «La Academia es SOLO para docentes: los que yo añado manualmente o
 * a través de un enlace». Con `correo`, ese correo queda autorizado → { correo }; sin él, un enlace de UN solo uso que caduca
 * → { token, caduca } (va en academia.html?inv=<token>).
 */
async function academiaInvitar(correo) {
  return llamar("modFormacion", Object.assign({ mod: "stargate", accion: "invitar" }, correo ? { correo: String(correo).trim().toLowerCase() } : {}));
}
function academiaEscuchar(fn) {
  // (si no se puede leer —las reglas sin desplegar, sin red—, se avisa igual: la Academia se pinta y lo dice, no se queda colgada)
  return sesion().then((yo) => (yo ? onSnapshot(academiaRef(yo.uid), (d) => fn(d.exists() ? FORMACION.leer(d.data()) : null), (e) => fn(null, e)) : null));
}
/** El profesorado registrado en la Academia, para añadirlo a un grupo con un clic (lo leen el Mando y los referentes). */
/** 29-sep (noche) · el panel del organizador (academia.html): todo lo de cada docente inscrito. Lo dejan leer las reglas al Mando y a los vitalicios. */
async function academiaTodos() {
  const r = await llamar("modFormacion", { mod: "stargate", accion: "todos" });   // 8-oct · la lista la da el servidor (con el `uid` de cada una)
  return ((r && r.lista) || []).map((x) => Object.assign({}, x)).filter((x) => x.correo);
}
/**
 * 30-sep · QUIEN ORGANIZA LA ACADEMIA corrige y echa (Norberto: «ver los emails, modificarlos, echar a un profesor antiguo que ya
 * no puede hacerlo»). Las reglas solo se lo dejan al Mando: corregir el nombre, el alias o el correo, y borrar el registro. Su
 * ficha de recluta en el grupo de la Academia se quita aparte, con la baja de siempre (stargateAlumno).
 */
async function academiaEditar(uid, campos) {
  const c = {};
  ["nombre", "alias", "correo"].forEach((k) => { if (campos && campos[k] != null) c[k] = String(campos[k]).trim(); });
  if (c.correo != null) {
    c.correo = c.correo.toLowerCase();
    if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/.test(c.correo)) throw new Error("Ese correo no parece un correo.");
  }
  await llamar("modFormacion", { mod: "stargate", accion: "editar", uid, campos: c });   // 8-oct · lo hace el servidor
}
/** 🔴 9-oct · la BENDICIÓN DEL COMANDANTE (solo el Mando): desde ese momento entra en la Academia y se alista en su grupo. */
async function academiaBendecir(uid) { await llamar("modFormacion", { mod: "stargate", accion: "bendecir", uid }); }
async function academiaQuitar(uid) { await llamar("modFormacion", { mod: "stargate", accion: "quitar", uid }); }
/**
 * 30-sep · …y le RESPONDE en su hilo (Norberto: «un botón Responder en el hilo de cada docente»). Va a `mando.mensajes`, que
 * solo escribe el Mando (las reglas); el docente lo ve en su hilo, firmado con el nombre de quien organiza.
 */
async function academiaResponder(uid, texto, de) {
  const t = String(texto || "").trim().slice(0, 2000);
  if (t.length < 2) throw new Error("Escribe algo antes de enviar.");
  // 8-oct · lo hace el servidor (`modFormacion`, acción «responder»): el mismo mensaje en `mando.mensajes.<ms>`; devuelve su hora
  return (await llamar("modFormacion", { mod: "stargate", accion: "responder", uid, texto: t, de })).t;
}
/** Las fichas de recluta del grupo de la Academia, con su nombre y su correo (solo las lee su equipo docente). */
async function academiaFichas(perId) {
  const r = await getDocs(query(collection(db, "student_profiles"), where("projectId", "==", perId)));
  return Promise.all(r.docs.map(async (d) => {
    const x = d.data(); let p = {};
    try { const q = await getDoc(doc(db, "student_profiles", d.id, "privado", "datos")); p = q.exists() ? q.data() : {}; } catch (e) { /* sin sus datos */ }
    return { id: d.id, userId: x.userId || "", alias: x.displayName || "", nombre: [p.firstName, p.lastName].filter(Boolean).join(" "), correo: String(p.email || "").toLowerCase(),
             retos: (x.completedMissionIds || []).length, creado: Number(x.createdAt) || 0 };
  }));
}
async function academiaProfes() {
  const r = await llamar("modFormacion", { mod: "stargate", accion: "todos" });   // 8-oct · la lista la da el servidor
  return ((r && r.lista) || []).map((x) => { x = x || {};
    return { uid: x.uid, correo: String(x.correo || "").toLowerCase(), nombre: String(x.nombre || x.alias || ""), avance: x.avance || null, t: Number(x.t) || 0 }; })
    .filter((x) => x.correo).sort((a, b) => a.nombre.localeCompare(b.nombre, "es"));
}
/**
 * 19-sep · TUS NOTAS DEL GRUPO. Norberto: «una caja de texto por si tiene algo pendiente». Van en
 * projects/{grupo}/privado/notas_{uid}: `privado` solo lo lee y escribe el equipo docente del grupo (reglas de
 * siempre, sin desplegar nada) y nunca el alumnado. Una por docente.
 */
async function misNotas(perId) {
  const yo = await sesion(); if (!yo || !perId) return { texto: "" };
  const d = await getDoc(doc(db, "projects", perId, "privado", "notas_" + yo.uid));
  return d.exists() ? d.data() : { texto: "" };
}
async function guardarNotas(perId, texto) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  const t = String(texto || "").slice(0, 4000);
  await setDoc(doc(db, "projects", perId, "privado", "notas_" + yo.uid), { texto: t, uid: yo.uid, cuando: Date.now() }, { merge: true });
  return true;
}
/**
 * 19-sep · EL MODO DEL DOCENTE. Norberto: «el docente raso, modo simple o modo avanzado. El simple se limita a seguir lo
 * que el referente ha creado, sin complicaciones… quiero evitar que docentes nuevos se agobien y permitir a los
 * experimentados DISFRUTAR». «Piloto automático» (por defecto) o «Mando manual», en su ficha: le sigue a cualquier equipo.
 */
async function ponerModoDocente(modo) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  if (modo !== "piloto" && modo !== "manual") throw new Error("Ese modo no existe");
  await setDoc(fichaDocenteRef(yo.uid), fichaDocenteDatos({ uid: yo.uid, correo: yo.correo, modo: modo }), { merge: true });
}
/**
 * 🔴 20-sep · QUÉ SE PROYECTA DEL TICKET Y QUÉ NO. Norberto: «utiliza un botón de ocultar (no saldrá en la sesión en
 * vivo) o fijar (saldrá seguro). Los no marcados saldrán los que quepan en la diapositiva». Es una decisión de cada
 * docente en cada grupo —lo que uno quiere leer en voz alta no es lo que quiere otro—, así que vive en
 * `projects/{grupo}/privado/tickets_{uid}`: lo lee y lo escribe el equipo docente del grupo, nunca el alumnado.
 */
/**
 * 🔴 20-sep · LOS TICKETS QUE VIVEN CON SU GRUPO (la Nave Escuela). El ticket de salida de verdad es ANÓNIMO a
 * propósito: un formulario de Google que deja las respuestas en una hoja, y de ahí las lee el panel. El grupo de
 * exploración no puede usar esa hoja —meterle cien respuestas inventadas sería ensuciar con datos falsos el sitio
 * donde el alumnado escribe en confianza—, así que las suyas se guardan con él, en `privado/tickets`.
 *
 * Devuelve [] para un grupo normal (el documento no existe) y también si Firestore dice que no: quien lee esto es
 * quien da la clase, y si algo falla la sesión tiene que seguir por la hoja de siempre.
 */
async function ticketsGuardados(perId) {
  if (!perId) return [];
  try {
    const d = await getDoc(doc(db, "projects", perId, "privado", "tickets"));
    const v = d.exists() ? d.data() : null;
    return (v && Array.isArray(v.filas)) ? v.filas : [];
  } catch (e) { return []; }
}
/**
 * 🔴 5-oct · EL TICKET DEL MOTOR (GamificaPro `modTicket`, colección `mod_tickets`). Sustituye al Google Form: las
 * respuestas sin nombre de cada tema, que lee el equipo docente. `assets/js/tkcomun.js` las convierte en las mismas filas
 * que daba la hoja, así la sesión y la Nave del Comandante las pintan igual. [] si no hay o si Firestore dice que no.
 */
async function ticketsDelMotor(perId) {
  if (!perId) return [];
  try {
    const q = await getDocs(query(collection(db, "mod_tickets"), where("projectId", "==", perId)));
    return q.docs.map((d) => d.data());
  } catch (e) { return []; }
}
async function marcasTicket(perId) {
  const yo = await sesion(); if (!yo || !perId) return { fijadas: [], ocultas: [] };
  const d = await getDoc(doc(db, "projects", perId, "privado", "tickets_" + yo.uid));
  const v = d.exists() ? d.data() : {};
  return { fijadas: v.fijadas || [], ocultas: v.ocultas || [] };
}
/** `estado`: "fija", "oculta" o "" (quitarle la marca). Devuelve las marcas ya actualizadas. */
async function marcarTicket(perId, id, estado) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  const m = await marcasTicket(perId);
  const fuera = (L) => L.filter((x) => x !== id);
  const nuevas = { fijadas: fuera(m.fijadas), ocultas: fuera(m.ocultas) };
  if (estado === "fija") nuevas.fijadas.push(id);
  if (estado === "oculta") nuevas.ocultas.push(id);
  await setDoc(doc(db, "projects", perId, "privado", "tickets_" + yo.uid),
    { fijadas: nuevas.fijadas, ocultas: nuevas.ocultas, uid: yo.uid, cuando: Date.now() }, { merge: true });
  return nuevas;
}
/**
 * 🔴 20-sep · TUS MENSAJES DEL FORO. Norberto: «los docentes pueden personalizar sus propios mensajes si quieren y
 * guardarlos para todos sus grupos». Así que NO van en el grupo (como el panel o la sesión a medida): van en la ficha
 * del docente —`stargate_profes/{uid}.foros`—, una entrada por semana. El oficial (el del calendario, firmado con su
 * nombre) sigue siendo el que se ve mientras no escriba el suyo; borrar el suyo devuelve el oficial.
 */
async function guardarForo(sem, texto) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  const k = String(Number(sem) || 0); if (k === "0") throw new Error("No sé de qué semana es ese mensaje");
  const d = await getDoc(fichaDocenteRef(yo.uid));
  const foros = Object.assign({}, (d.exists() ? d.data() : {}).foros || {});
  const t = String(texto || "").trim().slice(0, 4000);
  if (t) foros[k] = t; else delete foros[k];
  await setDoc(fichaDocenteRef(yo.uid), fichaDocenteDatos({ uid: yo.uid, correo: yo.correo, foros: foros }), { merge: true });
  return foros;
}
/**
 * 🔴 16-oct · Y QUE LO VEA SU ALUMNADO. Anita: «si modifica el mensaje, a los estudiantes no les cambia». Ahora su escuadrón lo
 * recibe en la Nave y en el foro del grupo (`modForoSemana`, GamificaPro: functions/modForo.js). En cada grupo, un interruptor:
 * «el mío» (lo de siempre si ha escrito el de esa semana) o «el genérico». Va en su ficha (`modForoGenerico: { <grupo>: true }`).
 */
async function guardarForoModo(perId, generico) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  const g = String(perId || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 80); if (!g) throw new Error("No sé de qué grupo es");
  await setDoc(fichaDocenteRef(yo.uid), fichaDocenteDatos({ uid: yo.uid, correo: yo.correo,
    modForoGenerico: { [g]: generico ? true : deleteField() } }), { merge: true });
  const d = await getDoc(fichaDocenteRef(yo.uid));
  return (d.exists() ? d.data() : {}).modForoGenerico || {};
}
async function ponerAvatarDocente(clave) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  if (!/^[a-z0-9_-]{1,40}$/.test(String(clave || ""))) throw new Error("Ese avatar no existe");
  await setDoc(fichaDocenteRef(yo.uid), fichaDocenteDatos({ uid: yo.uid, correo: yo.correo, avatar: clave }), { merge: true });
}

/**
 * 🔴 23-sep · TU NOMBRE, EN TODOS TUS GRUPOS (Norberto: «cada docente, el suyo»). Lo hace el servidor (`stargateMiNombre`):
 * el nombre es la llave de tu alumnado, tu escuadrón, tu panel y tus diapositivas, y hay que moverlo todo a la vez.
 */
async function cambiarMiNombre(nombre) {
  const yo = await sesion(); if (!yo) throw new Error("Entra con tu cuenta");
  return llamar("modMiNombre", { nombre: String(nombre || "").trim() });
}

/** Solo el Mando: TODOS los grupos de STARGATE (con su equipo, si se deja leer) y cuántos alistados tiene cada uno. */
async function todosLosGrupos() {
  // 10-oct (noche) · «TODO ES TODO»: listar todos los grupos ya solo puede el dueño; el Mando y los vitalicios, los de STARGATE por
  // sus tarjetas, y cada uno entero por su id (GP_SDK.grupos.todos)
  const r = await GRUPOS.todos("stargate");
  const gs = r.map(d => ({ id: d.id, nombre: d.datos.name, stargate: d.datos.stargate || {}, coTeacherEmails: d.datos.coTeacherEmails || [] }))
    .filter(x => x.stargate.version).map(x => Object.assign(x, estadoDelPER(x.stargate)));
  await Promise.all(gs.map(async x => {
    try { const pv = await getDoc(doc(db, "projects", x.id, "privado", "stargate")); x.equipo = (pv.exists() ? pv.data().docentes : null) || x.stargate.docentes || []; }
    catch (e) { x.equipo = x.stargate.docentes || []; }
    try { x.reclutas = Math.max(0, (await getCountFromServer(query(collection(db, "student_profiles"), where("projectId", "==", x.id)))).data().count - await fantasmasEn(x.id)); }
    catch (e) { x.reclutas = null; }
  }));
  return gs;
}

/**
 * 15-sep · LA INVITACIÓN Y EL CÓDIGO PARA GENIALLY, EN UN SOLO SITIO. Los usa la consola (sus botones) y el
 * Capitán del buzón (que los da al instante cuando alguien pregunta «¿cuál es el código de invitación?»):
 * si cada uno tuviera su copia del texto, un día dirían cosas distintas.
 */
// 🔴 28-sep · SOLO EL ENLACE. Norberto: «cuando copio la invitación copia palabras de "te esperamos en STARGATE"; quiero que
// solo se copie el link, nada más». El código de clase ya va dentro del enlace (&codigo=), así que no hace falta decirlo.
function invitacion(p) {
  return location.origin + "/alistarse.html?per=" + encodeURIComponent(p.id) + "&codigo=" + encodeURIComponent(p.codigo);
}
/** El código para insertar en Genially (Insertar → Otros → Código): llena la caja que le des. */
function codigoGenially(ruta, titulo) {
  return '<iframe src="' + location.origin + '/' + ruta + '" width="1200" height="675" style="border:0;width:100%;height:100%" ' +
    'allow="fullscreen; clipboard-write; autoplay; encrypted-media" allowfullscreen title="' + titulo + '"></iframe>';
}

/**
 * 🔴 28-sep · EN DIRECTO: el juego del final de la clase, por Firestore (juegos/directo/canal.js lo usa desde su marco).
 * Una sala por grupo: mod_directo/{grupo} (8-oct; antes stargate_directo: el estado, lo escribe la pantalla del docente), jugadores/{ficha} (cada
 * recluta la suya) y eventos (sabotajes, el final, retomar). Mismo idioma que el canal del borrador (mensajes {t, …}):
 * la pantalla recibe «hola» y «pts» de cada jugador; los móviles, «estado» y los eventos. 🔴 Firestore aguanta ~1
 * escritura por segundo en cada documento: aquí se agrupan (la última gana) para no pasarse.
 */
async function directoYo(perId) {
  const u = auth.currentUser; if (!u) return null;
  const r = await getDocs(query(collection(db, "student_profiles"), where("projectId", "==", perId), where("userId", "==", u.uid)));
  if (r.empty) return null;
  const f = r.docs[0], p = f.data(), alias = String(p.displayName || "");
  let src = ""; try { src = window.SG.avatarSrc(p.stargateAvatar || {}, alias, Number(p.totalPoints) || 0).src; } catch (e) { /* sin avatar */ }
  return { id: f.id, alias, avatar: src, fantasma: p.fantasma === true };
}
function directoCanal(perId, esDocente, yo, alMensaje) {
  const u = auth.currentUser, t0 = Date.now(), fuera = [];
  const sala = doc(db, DIRECTO, perId);
  let ultimo = 0, pendiente = null, reloj = null, miDoc = null, cola = Promise.resolve(), ultimoEstado = "", parado = false;
  // escribir como mucho una vez por segundo por documento (se guarda solo lo último)
  const tanda = (fn) => { pendiente = fn; if (reloj) return; const t = Math.max(0, 1000 - (Date.now() - ultimo));
    reloj = setTimeout(() => { reloj = null; ultimo = Date.now(); const f = pendiente; pendiente = null; f && f().catch(() => {}); }, t); };
  /*
   * 🔴 11-nov · POR AULA (GamificaPro docs/SALAS_POR_AULA.md): cada Comandante juega con SU escuadrón aunque otro juegue a la vez en el
   * mismo grupo. Su pantalla escribe el estado y lo suyo con sus `aulas`, y solo cuenta a los jugadores y los sabotajes de ellas; cada
   * móvil lee el estado de su aula y no atiende lo que el otro Comandante manda a su clase. Hasta saber el aula, no se atiende nada.
   */
  const D = window.GP && window.GP.directo, esMia = (a, mias) => (D && D.esDeMisAulas ? D.esDeMisAulas(a, mias) : true);
  let A = null;
  const listo = aulasDe(perId).then((a) => { A = a; return a; });
  const misAulas = () => (A ? (esDocente ? A.aulas : (A.aula ? [A.aula] : [])) : []);
  // (las escuchas se abren ya; lo que llega se atiende cuando se sabe el aula, en el orden en que llegó)
  const tras = (f) => listo.then(() => { if (!parado) f(); });
  fuera.push(onSnapshot(sala, (s) => { const d0 = s.exists() ? s.data() : null; tras(() => {
    const d = d0 ? deMiAula(d0, A.aula, ["estado"]) : null; if (d && d.estado) alMensaje(Object.assign({ t: "estado" }, d.estado)); }); }, () => {}));
  fuera.push(onSnapshot(query(collection(db, DIRECTO, perId, "eventos"), where("creado", ">", t0 - 2000)), (r) => {
    const nuevos = r.docChanges().filter((c) => c.type === "added").map((c) => c.doc.data());
    tras(() => nuevos.forEach((e) => {
      // lo del Comandante, si es para mis aulas; lo del alumnado (un sabotaje), si es de mi aula
      if (Array.isArray(e.aulas) && e.aulas.length && !e.aulas.some((a) => esMia(a, misAulas()))) return;
      if (e.aula && !esMia(e.aula, misAulas())) return;
      alMensaje(Object.assign({}, e.datos || {}, { t: e.t })); }));
  }, () => {}));
  if (esDocente) fuera.push(onSnapshot(collection(db, DIRECTO, perId, "jugadores"), (r) => {
    const js = r.docChanges().filter((c) => c.type !== "removed").map((c) => c.doc.data());
    tras(() => js.forEach((j) => {
      if (Date.now() - (Number(j.actualizado) || 0) > 20 * 60 * 1000) return;   // (restos de otra clase)
      if (!esMia(j.aula, A.aulas)) return;   // (11-nov · de otro escuadrón: juega con su Comandante)
      alMensaje({ t: "hola", id: j.fichaId, alias: j.alias, avatar: j.avatar, listo: j.listo === true });
      alMensaje({ t: "pts", id: j.fichaId, puntos: j.puntos || 0, stats: j.stats || {} }); }));
  }, () => {}));
  const limpio = (o) => JSON.parse(JSON.stringify(o));
  /**
   * 8-oct · LO ESCRIBE EL SERVIDOR (GamificaPro: `modClase`, sala «directo» del mod; PLAN_CENTRALIZAR fase 6): los mismos documentos
   * y campos que escribía este navegador. Leer (arriba) sigue siendo directo. El estado y lo del jugador (lo que se escribe «en
   * tanda») van EN ORDEN, una llamada tras otra: antes las escrituras de Firestore salían en el orden en que se pedían, y con
   * llamadas sueltas un estado viejo podría pisar a uno nuevo. Los sucesos son independientes, como cuando eran addDoc.
   */
  const alServidor = (datos) => listo.then(() => llamar("modClase", Object.assign({ projectId: perId, sala: "directo" }, esDocente && A && A.aulas.length ? { aulas: A.aulas } : {}, datos)));
  const enOrden = (f) => { const hecha = cola.catch(() => {}).then(f); cola = hecha; return hecha; };
  function enviar(m) {
    if (!u || !m || !m.t) return;
    if (esDocente) {
      if (m.t === "estado") {
        const e = limpio(m); delete e.t;
        /*
         * 19-oct (P10 de GamificaPro docs/COSTES_POR_CLASE.md §9.3) · el proyector manda su estado dos veces por segundo y cada
         * escritura la leen todos los móviles. En la sala de espera y en el final, si no ha cambiado nada, no se escribe (los móviles ya
         * tienen ese estado: lo da su escucha al entrar). En la partida, sí, siempre: es el latido del móvil («Reconectando…» a los 3 s).
         */
        const k = JSON.stringify(e);
        if (k === ultimoEstado && (e.fase === "preparar" || e.fase === "fin")) return;
        ultimoEstado = k;
        tanda(() => enOrden(() => alServidor({ accion: "poner", parte: "estado", valor: e })).catch((err) => { if (ultimoEstado === k) ultimoEstado = ""; throw err; }));
        return;
      }
      alServidor({ accion: "evento", t: m.t, datos: limpio(m) }).catch(() => {});
      return;
    }
    if (!yo) return;
    // 5-oct · EL MODO FANTASMA: juega en su móvil como todos, pero no escribe en la sala; la pantalla de la clase no lo ve
    // ni le cuenta en el podio, los equipos o los sabotajes
    if (yo.fantasma) return;
    if (m.t === "sabotaje") { alServidor({ accion: "evento", t: "sabotaje", datos: { id: yo.id }, fichaId: yo.id }).catch(() => {}); return; }
    // (el alias, el grupo, el uid y la hora los pone el servidor, de la ficha: el mismo alias que exigían las reglas)
    miDoc = Object.assign({ fichaId: yo.id, avatar: String(yo.avatar || "").slice(0, 300), listo: false, puntos: 0, stats: {} }, miDoc || {});
    if (m.t === "hola") miDoc.listo = m.listo !== false;
    if (m.t === "pts") { miDoc.puntos = Math.max(0, Math.min(100000, Math.round(Number(m.puntos) || 0))); miDoc.stats = limpio(m.stats || {}); }
    const d = Object.assign({}, miDoc);
    tanda(() => enOrden(() => alServidor({ accion: "responder", fichaId: d.fichaId, avatar: d.avatar, listo: d.listo, puntos: d.puntos, stats: d.stats })));
  }
  // al volver, lo mío (si ya estaba jugando): lo usa el móvil para retomar sin esperar a la pantalla
  async function mio() {
    if (!yo) return null;
    try { const s = await getDoc(doc(db, DIRECTO, perId, "jugadores", yo.id)); if (!s.exists()) return null;
      const d = comoAntes(s.data()); if (Date.now() - (Number(d.actualizado) || 0) > 20 * 60 * 1000) return null;
      if (!miDoc) miDoc = { fichaId: yo.id, avatar: String(yo.avatar || "").slice(0, 300), listo: d.listo === true, puntos: Number(d.puntos) || 0, stats: d.stats || {} };
      return d; } catch (e) { return null; }
  }
  // (11-nov · `aulas`: las de este Comandante, para el premio del final —stargateDirecto paga solo a los suyos—)
  return { enviar, mio, aulas: () => listo.then((a) => (a.docente ? a.aulas : [])), cerrar: () => { parado = true; fuera.forEach((f) => { try { f(); } catch (e) { /* nada */ } }); } };
}

/**
 * 9-oct · CAMBIAR EL CORREO CON EL QUE ENTRO (GamificaPro sdk/cuenta.js → assets/js/cuenta.js, y `modCuenta` en el servidor). Caso de
 * «Ave fenix»: se alistó con su Gmail personal y quería entrar con el del máster. La ventana y los pasos son del motor: aquí solo se
 * le dan Firebase, `llamar` y la piel. Al terminar, la Nave recarga y ya entra con el Google nuevo (la misma ficha).
 */
let CUENTA = null;
function cuenta() {
  if (!window.GP || !window.GP.cuenta) throw new Error("falta assets/js/cuenta.js");
  if (!CUENTA) CUENTA = window.GP.cuenta.crear({
    firebase: { initializeApp, getAuth, GoogleAuthProvider, signInWithPopup, signOut, reauthenticateWithPopup, connectAuthEmulator,
                signInWithCredential, deleteApp },
    app, auth, llamar, emu: EMU ? "http://127.0.0.1:" + ((window.SG_EMU_PUERTOS && window.SG_EMU_PUERTOS.auth) || 9099) : null,
    clases: { boton: "btn", secundario: "btn ghost" },
  });
  return CUENTA;
}
/** Abre la ventana. 🔴 En el clic del botón y sin esperas antes: abre la de Google. */
function cambiarCuenta() { return cuenta().abrir(); }

window.SG = window.SG || {};
if (EMU) window.SG.EMU = { entrarComo, cuenta };
window.SG.MOTOR = { entrar, salir, sesion, credencial, miPapel, cambiarCuenta, leerPER, tablero, misPERs, sembrarPER, alistar, llamar, entrarInvitado, mapaEscuchar,
                    guardarAjustes, guardarCalendario, otorgarReto, anularReto, traspasar, cambiarComandante, avisarRecluta, vigilarMensajes, mensajeLeido, historialMensajes, vigilarMensajesDelSistema, resolverVale,
                    llamadaAbierta, abrirLlamada, cerrarLlamada, ficharLlamada, venderRepes, fundirRepes, fichajesDe, yaFiche, diferidosPendientes, misClasesGrabadas, abrirDiferido, cerrarDiferido, ficharDiferido, vigilarLlamada, traerPalabra, miFichaDocente, ponerAvatarDocente, avatarEnGrupo, citaEnGrupo, academiaMia, academiaGuardar, academiaInvitar, academiaEscuchar, academiaProfes, academiaTodos, academiaEditar, academiaQuitar, academiaBendecir, academiaResponder, buzonComprimir, buzonAdjuntar, academiaFichas, cambiarMiNombre, ponerModoDocente, misNotas, guardarNotas,
                    premiar, regalarEnClase, presentesDeHoy, historialLlamadas, darDeBaja, moverRecluta, alumno, nuevoCodigo, guardarForo, guardarForoModo, ticketsGuardados, ticketsDelMotor, marcasTicket, marcarTicket,
                    huevosDe, guardarHuevos, premioNuevo, premiosEnlaceDe, guardarPremioEnlace, borrarPremioEnlace, enlacePremio, destinosDe, huellaPremio, reclamarHuevo, abrirHuevo, resolverHeroeRepetido, estadoHuevo, estadoDePremio, cuandoEs, misGruposDeAlumno, grupoPorCodigo, codigoEs, leerGrupo, esDelEquipoDe, pasarAFantasma, miNombreDeComandante,
                    anadirDocente, quitarDocente, referenteEnTodos, aliasOcupado, cambiarAlias, cambiarMiComandante, guardarFrase,
                    zocoDatos, zocoTratosGrupo, zocoAnunciosGrupo, zocoPoner, zocoRetirar, zocoOfertar, zocoResponder, zocoDeshacer,
                    crearSorteo, guardarSorteo, sortear, sorteosPendientes, oferta, sorteosDeGrupos, sorteoEnGrupos, retirarSorteo, participacionesEn,
                    ofertasDeGrupos, crearOfertaEnGrupos, ofertaEnGrupos,
                    buzonEnviar, buzonMios, buzonTodos, buzonResponder, buzonVisto, BUZON_VALORA, invitacion, codigoGenially,
                    guardarReflexion, enlaceDeReflexion, reflexionesDe, misReflexiones, comentariosDe, comentar, borrarComentario,
                    borrarReflexion, idReflexion, hitos, batalla,
                    votaciones, crearVotacion, cerrarVotacion, borrarVotacion, votar, miPapeleta,
                    vigilarVotaciones, vigilarVotacionesAlumno, vigilarEnVivo, publicarEnVivo, apuntarFallo, lanzarPregunta, cerrarPregunta, responderPregunta, preguntarANebula, vigilarRespuestas, quitarRespuesta, miRespuesta,
                    referenteGlobal, crearInvitacion, leerInvitacion, canjearInvitacion, invitaciones, referentes, ponerReferente,
                    profes, anotarConexion, fichaDocenteRef, fichaDocenteDatos, todosLosGrupos, VITALICIOS: REFERENTES_VITALICIOS,
                    directoYo, directoCanal, aulasDe, pasarEscuadron, escuadronNuevo, apoyarEscuadron,
                    db, auth, doc, getDoc, setDoc, updateDoc, deleteDoc, collection, query, where, getDocs, writeBatch };
document.dispatchEvent(new CustomEvent("sg:motor"));
