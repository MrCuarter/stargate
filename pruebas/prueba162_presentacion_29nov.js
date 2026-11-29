/**
 * BATERÍA 162 · LA PRESENTACIÓN DEL TEMA 5 (29-nov)
 * ------------------------------------------------------------------------------------------------
 * Norberto, preparando la clase del tema 5:
 *   1. «Parece que el mensaje se corta! Revisa, y pon siempre los mensajes enteros. Estoy en la presentación del tema 5,
 *      hace referencia (o debería) al del tema 4.»
 *   2. «Añade botón para poder ver el reto al que hace referencia, si no, voy perdido (aplica a todo).»
 *   3. «Lo del escuadrón debe ser proporcional al número de estudiantes… si no, es INJUSTO.» (ya era la media: ahora se dice)
 *   4. «Creo que se ha quedado colgado. Ahora estoy preparando la clase y aparece eso (el tablero).»
 *   5. «Este prompt debería aparecer antes de la tarea, ¿no?» y «¿es reto o es tarea de clase?» (eso, en la 155).
 */
const fs = require("fs"), path = require("path"), vm = require("vm");
const raiz = path.join(__dirname, "..");
const leer = f => fs.readFileSync(path.join(raiz, f), "utf8");
let ok = 0; const fallos = [];
const c = (cond, txt, dato) => { if (cond) ok++; else fallos.push(txt); console.log("   " + (cond ? "✓" : "✗") + " " + txt + (cond || dato === undefined ? "" : "  →  " + dato)); };
const SES = leer("assets/js/sesion.js"), CSS = leer("assets/css/stargate.css"), RJ = leer("assets/js/recluta.js");
const trozo = re => (SES.match(re) || [""])[0];
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

console.log("\n  Batería 162 · La presentación del tema 5 (29-nov)\n");
console.log("  1 · El ticket: los mensajes, enteros; y el rótulo dice de qué tema es");
c(!/x\.v\.length>240\?x\.v\.slice\(0,237\)/.test(SES) && /\+esc\(x\.v\)\+'<\/blockquote>'/.test(SES), "🔴 los mensajes de «Lo que escribisteis» van enteros (antes, cortados a 240 letras)");
c(/\.tk-ecos\.largos blockquote\{font-size:clamp\(/.test(CSS) && /tk-ecos'\+\(largos\?' largos':''\)/.test(SES), "   si alguno es largo, la letra baja un punto para que quepan");
const fT = trozo(/  function diasTicket\(lista, i\)\{[\s\S]*?\n  \}\n/);
c(!!fT, "sesion.js tiene diasTicket");
const ctxDe = () => vm.createContext({ window: { SG_TICKETS_API: "x" }, st: { per: "per-16450" }, esc, diaTicketEscuadron: () => ({ k: "ticket_escuadron", html: "" }), montarTicket: () => null, esDelTema: () => true });
const ctxT = ctxDe();
vm.runInContext(fT + ";r=diasTicket([{sem:7,tema:'Tema 4 · Umbral',tema_n:4},{sem:8,tema:'Tema 4 · Umbral (cont.)',tema_n:4},{sem:9,tema:'Tema 5 · Ludo',tema_n:5}], 2)", ctxT);
const T = ctxT.r || [];
c(T.length === 3 && T.filter(x => x.k !== "ticket_escuadron").every(x => x.html.indexOf("El ticket del tema 4 · Umbral</div>") > 0), "🔴 en el tema 5, «El ticket del tema 4 · Umbral» (antes: «el tema anterior»)", JSON.stringify(T.map(x => (x.html.match(/alt> ([^<]*)<\/div>/) || [])[1])));
const ctxP = ctxDe();
vm.runInContext(fT + ";r=diasTicket([{sem:0}], 1)", ctxP);
c(((ctxP.r || [])[0] || { html: "" }).html.indexOf("El ticket del tema anterior") > 0 && /x\.html=x\.html\.replace\('El ticket del tema anterior','El ticket del embarque'\)/.test(SES), "   el del embarque (sin número de tema) sigue diciendo «El ticket del embarque»");

console.log("  2 · «Ver el reto», donde se nombra un reto");
c(/function botonReto\(id, txt\)\{/.test(SES) && /function abrirReto\(id\)\{/.test(SES) && /closest\('\[data-ver-reto\]'\)/.test(SES), "el botón y la ventana con el enunciado (se abre al pulsar)");
c(/\+botonReto\(f\.id\)\+'<span class="ant-n">/.test(SES), "   en «¿Quién las ha superado?», junto a cada misión");
c(/esc\(RF\[r\.id\]\.titulo\|\|'Lo que dijisteis'\)\+' '\+botonReto\(r\.id\)/.test(SES), "   en «Lo que dijisteis» (las reflexiones de un reto)");
c(/html:function\(d\)\{ return lcRetoDeLaPractica\(d\)\+lcPracticaHtml\('manos'\); \}/.test(SES), "   y en «Manos a la obra», con a qué reto sirve (lo comprueba la 155)");
const fA = trozo(/  function abrirReto\(id\)\{[\s\S]*?\n  \}\n/);
c(/AYU\[id\]/.test(fA) && /Qué hay que hacer/.test(fA) && /ejemplo\.html\?reto=/.test(fA) && /cerrarFicha/.test(fA), "   la ventana: qué hay que hacer (lo mismo que en la Nave), su ejemplo, y se cierra como la ficha");
c(/\.ver-reto\{[^}]*min-height:40px/.test(CSS), "   zona de pulsar de 40 px");

console.log("  3 · Escuadrones: la media por recluta, y dicho");
const fE = trozo(/  function diaEscuadrones\(\)\{[\s\S]*?\n  \}\n/);
const gente = [].concat(Array(10).fill({ profe: "A", xp: 100 }), Array(2).fill({ profe: "B", xp: 300 }));
const ctxE = vm.createContext({ esc, st: { d: { escuadrones: [{ comandante: "A", nombre: "Grande" }, { comandante: "B", nombre: "Pequeño" }] }, miNombre: "" }, vivos: () => gente, montarCarrera: () => null });
vm.runInContext(fE + ";r=diaEscuadrones()", ctxE);
const hE = (ctxE.r || {}).html || "";
c(/data-media="300" data-lider/.test(hE) && /data-media="100"/.test(hE), "🔴 2 reclutas con 300 ganan a 10 con 100: cuenta la media, no la suma");
c(/xp por recluta<\/div>/.test(hE) && /<em>por recluta<\/em>/.test(hE) && /title="1\.?000 xp entre 10 reclutas"/.test(hE), "   el rótulo, cada fila y el detalle (xp total entre reclutas) lo dicen");
c(/<p class="esc-pie">Cuenta la <b>media<\/b>/.test(hE), "   y el pie lo explica");

console.log("  4 · El tablero de «Manos a la obra» de otra clase no se enseña como si fuera de hoy");
const bloque = trozo(/  var LC_PRAC=[\s\S]*?\n  function montarPractica\(modo\)\{[\s\S]*?\n  \}\n/);
c(/var LC_PRAC_VIEJO=6\*36e5/.test(bloque) && /function practicaVieja\(p\)/.test(bloque), "un tablero abierto hace más de 6 horas es de otra clase");
const caja = () => { const o = { innerHTML: "", at: {}, getAttribute: k => o.at[k], setAttribute: (k, v) => { o.at[k] = v; }, addEventListener: (t, f) => { o.click = f; }, querySelector: () => o }; return o; };
const pinta = (t, modo) => {
  let alEnVivo = null, alResp = null;
  const M = { vigilarEnVivo: (per, f) => { alEnVivo = f; return () => {}; }, vigilarRespuestas: (per, id, f) => { alResp = f; return () => {}; }, lanzarPregunta: () => Promise.resolve("q2"), cerrarPregunta: () => Promise.resolve() };
  const ctx = { window: { SG_PRACTICA: { prefijo: "Manos a la obra · ", texto: "", atascado: "Me he atascado", voy: "Voy bien" }, SG: { MOTOR: M } }, st: { per: "per-16450", miNombre: "Norberto Cuartero" }, DIFERIDO: false, URL, Date, esc };
  vm.runInNewContext(bloque + ";this.F={montarPractica};", ctx);
  const cj = caja(); ctx.F.montarPractica(modo)({ querySelector: () => cj });
  alEnVivo({ pregunta: { id: "q1", texto: "Manos a la obra · ", abierta: true, t } });
  if (alResp) alResp([{ alias: "Kelastia", texto: "Me he atascado" }, { alias: "Altais", texto: "https://sites.google.com/x" }]);
  return cj.innerHTML;
};
const hace2d = Date.now() - 2 * 864e5, ahora = Date.now() - 10 * 60e3;
const v = pinta(hace2d, "manos"), n = pinta(ahora, "manos");
c(/Sigue abierto el tablero de otra clase/.test(v) && /data-lc-pr="abrir"[^>]*>Abrir el de hoy/.test(v) && !/A ayudar/.test(v) && !/lc-pr-cifras/.test(v), "🔴 el de hace dos días: «de otra clase», sin sus cifras ni su «A ayudar», y «Abrir el de hoy»", v.slice(0, 200));
c(/lc-pr-cifras/.test(n) && /A ayudar:<\/b> <span>Kelastia/.test(n), "   el de hace 10 minutos: sus cifras y a quién ayudar, como siempre", n.slice(0, 200));
const gv = pinta(hace2d, "galeria"), gn = pinta(ahora, "galeria");
c(!/sites\.google\.com/.test(gv) && /Aún no ha llegado ningún enlace/.test(gv) && /sites\.google\.com/.test(gn), "   la galería tampoco enseña los enlaces de otra clase (los de hoy, sí)");
c(/if\(esPracticaEV\(p\)\)\{ var ms=msEV\(p\.t\); if\(ms&&Date\.now\(\)-ms>6\*36e5\) return null; \}/.test(RJ), "   y en la Nave del recluta, el tablero viejo deja de salir como «en directo»");

console.log("\n  " + ok + " comprobaciones, " + fallos.length + " fallos");
console.log("RESULTADO: " + ok + " ok, " + fallos.length + " mal");
process.exit(fallos.length ? 1 : 0);
