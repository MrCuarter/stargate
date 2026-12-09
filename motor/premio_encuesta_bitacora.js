'use strict';
/**
 * 9-dic-2026 · LA MISIÓN DE LA ENCUESTA BITÁCORA (la encuesta de la UNIR en el campus, no el ePortfolio de STARGATE).
 *
 * Norberto: «Añade una recompensa épica, un personaje legendario por ejemplo, añade la misión en la propia diapositiva de
 * recordatorio y la recompensa». Decidido el mismo día: cierra el 14-dic, va para todos los grupos de STARGATE y se cobra
 * por PALABRA DE HONOR (un botón «Ya la he respondido»: ni captura, ni palabra secreta, ni ver las respuestas; nunca nota).
 *
 * No hay pieza nueva: es un PREMIO POR ENLACE de los de la consola (huevo.html?h=…&c=…&t=r), con la misma forma que escribe la
 * consola al guardar (`premioDeHuevo`, motor/paquete.js; la huella del código, como `GP_SDK.premios.guardar`). El servidor
 * (`claimLinkedReward`, functions/claimLinks.js) cobra una vez por persona y cierra solo a la hora de `hasta`.
 * El premio: la CÁPSULA LEGENDARIA del grupo (un héroe legendario seguro, el mismo cofre que la del Hangar). Si ya lo tenía,
 * huevo.js le ofrece quedárselo, 40 ◈ o un sobre, como con cualquier héroe de enlace.
 *
 * Queda también en el catálogo privado de cada grupo (`privado/stargate.premiosEnlace`): su equipo docente lo ve en la consola,
 * con su enlace y quién lo ha reclamado, y puede pausarlo o quitarlo desde allí.
 *
 *   node motor/premio_encuesta_bitacora.js            → producción (idempotente: el mismo id y el mismo código)
 *   node motor/premio_encuesta_bitacora.js --simular  → solo dice qué haría
 * El enlace (el de la diapositiva, `_site_data.py → NOVEDADES_SESION`, clave `encuesta-bitacora`): ENLACE, abajo.
 */
const path = require("path");
const crypto = require("crypto");
const GP = "/Users/nor/Claude/vibewebs/gamificapro";
const admin = require(path.join(GP, "node_modules", "firebase-admin"));
const { premioDeHuevo, idPremioHuevo } = require("./paquete.js");

const GRUPOS = ["per-16450", "per-16457", "demo-stargate"];   // los dos grupos de verdad y la demo (para «Ver cómo se ve»)
const ID = "9tn4da9pe5", CODIGO = "VraYS842xyJDzGEgVg";
const HASTA = Date.parse("2026-12-14T23:59:59+01:00");        // 14-dic, fin del día en España
const ENLACE = "https://stargate.mistercuarter.es/huevo.html?h=" + ID + "&c=" + CODIGO + "&t=r";
const CATALOGO = "premiosEnlace";
const SIMULAR = process.argv.includes("--simular");

const item = {
  id: ID, codigo: CODIGO, tipo: "recompensa", nombre: "Misión · La Encuesta Bitácora", premio: "capsula_legendaria",
  heroe: "", cantidad: 0, sorteo: "", grupos: GRUPOS.slice(), desde: 0, hasta: HASTA, limite: 0, porEscuadron: 0,
  activo: true, creado: Date.parse("2026-12-09T12:00:00+01:00"), actualizado: Date.now(),
};
const huella = crypto.createHash("sha256").update(ID + ":" + CODIGO).digest("hex");

if (!SIMULAR) admin.initializeApp({ credential: admin.credential.cert(require(path.join(GP, "service-account.json"))) });

(async () => {
  if (SIMULAR) { console.log("simulación:", GRUPOS.join(", "), "\nenlace:", ENLACE); process.exit(0); }
  const db = admin.firestore();
  for (const per of GRUPOS) {
    const premios = (await db.collection("rewards").where("projectId", "==", per).get()).docs.map(d => Object.assign({ id: d.id }, d.data()));
    const conCofre = premios.filter(r => r.consumeEffects && r.consumeEffects.lootBox);
    const sobre = conCofre.find(r => r.stargateTipo === "cromo"), heroe = conCofre.find(r => r.stargateTipo === "heroe");
    const cofres = {};
    conCofre.forEach(r => { if (/^(sobre_|capsula_)/.test(r.stargateTipo || "") && r.inStore !== false) cofres[r.stargateTipo] = r; });
    if (!cofres[item.premio]) { console.log("✗", per, "· no tiene la cápsula legendaria en su tienda: saltado"); continue; }
    const R = Object.assign({}, premioDeHuevo(per, item, sobre, heroe, cofres), { claimLinkHash: huella, stargateBorrado: false });
    const lote = db.batch();
    lote.set(db.collection("rewards").doc(idPremioHuevo(per, ID)), R, { merge: true });
    lote.set(db.collection("projects").doc(per).collection("privado").doc("stargate"), { [CATALOGO]: { [ID]: item } }, { merge: true });
    await lote.commit();
    console.log("✓", per, "·", R.title, "·", R.stargateHuevo.premio, "· cierra", new Date(HASTA).toISOString());
  }
  console.log("enlace:", ENLACE);
  process.exit(0);
})().catch(e => { console.error("✗", e.message); process.exit(1); });
