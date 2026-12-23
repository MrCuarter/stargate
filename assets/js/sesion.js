// STARGATE — LA SESIÓN DE LA SEMANA. sesion.html?per=<id>[&sem=N]
//
// 🔴 POR QUÉ EXISTE (pedido por Norberto el 11-sep): el temario, los vídeos, los retos, las insignias
// y el hito de cada semana son LOS MISMOS para todo el profesorado. Hasta hoy cada docente se montaba
// su Genially para explicarlo en clase. Esta página proyecta esa semana ya montada: el docente
// comparte pantalla y va pasando. Lo que cada uno añade de su cosecha son SUS ejemplos, y para eso
// está la diapositiva en blanco del final.
//
// Dos zonas, y la diferencia importa:
//   · la TIRA DE PREPARACIÓN (arriba) es para el docente: el consejo del Capitán y el mensaje del
//     foro. No se proyecta — al entrar en pantalla completa desaparece.
//   · el MAZO es lo que se ve en clase.
// Si el consejo saliera proyectado, el docente estaría enseñando a sus alumnos cómo les va a dar
// la clase. Por eso son dos zonas y no una.
(function(){
  var API=(window.SG_TABLERO_API||"").trim(), SEM=window.SG_SEMANAS||[],
      PLAN=window.SG_PLANETAS||[], AYU=window.SG_AYUDA_RETOS||{}, RET=window.SG_RETOS||{},
      ACTS=window.SG_ACTIVIDADES||[],
      root=document.getElementById('sesion-app');
  if(!root) return;
  var q=new URLSearchParams(location.search);
  /**
   * 🔴 ?embed=1 · LA PROYECCIÓN, DENTRO DEL GENIALLY. Norberto: «¿tenemos embed de la proyección de
   * clase para ponerla en Genially a pantalla completa?». No lo tenía — y era el MISMO fallo que ya
   * tuvieron el aula y la llamada a filas: la hoja de estilos sabe esconder cabecera, hero y pie
   * (`body.embed .nav{display:none}`) y nadie ponía la clase. Sin esto, al incrustarla salía el menú
   * entero de la web encima de la diapositiva.
   */
  if (q.get('embed') === '1') document.body.classList.add('embed');
  var EMBED = q.get('embed') === '1';
  /**
   * 🔴 17-sep · ?ventana=1 · LA SESIÓN EN SU PROPIA VENTANA. Norberto: «¿es posible un botón para que se abra la sesión
   * en una ventana dedicada, sin barra de navegación o con los mínimos elementos posibles, para dar protagonismo a la
   * presentación?». Va sin la web alrededor (como el embed), pero NO está dentro de un Genially: el tramo del medio
   * lleva el Genially del grupo embebido, como proyectando desde la web.
   */
  var VENTANA = EMBED && q.get('ventana') === '1';
  /**
   * 🔴 16-sep · ?tramo=apertura | cierre · LA CLASE TIENE TRES TIEMPOS, NO UNO. Norberto: «el embed de
   * clase es continuo; deberíamos separarlo en dos bloques. Primero animar la gamificación, el vídeo,
   * revisar el ticket de salida. Después la presentación de Genially con la teoría y la práctica
   * guiada. Después el reto relámpago de cierre, con el vídeo si toca».
   *
   * Se resuelve con el MISMO embed pegado dos veces en el Genially (`?tramo=apertura` en la primera
   * diapositiva y `?tramo=cierre` después de la teoría), para no tener que navegar por dentro del
   * panel delante de la clase. Sin el parámetro, el mazo sale entero y con el Genially del grupo
   * embebido en medio: es el modo de quien proyecta desde la web, sin Genially.
   */
  var TRAMO = /^(apertura|ap)$/.test(q.get('tramo') || '') ? 'ap'
            : /^(cierre|ci)$/.test(q.get('tramo') || '') ? 'ci' : '';
  var st={per:q.get('per')||'', d:null, sem:0, i:0, f:0, slides:[], tipo:'REGULAR', nombre:'', inicio:'', aviso:'', miNombre:'', fuera:null};
  /**
   * 🔴 17-sep · LA SESIÓN, SINCRONIZADA. Norberto: «si un estudiante abre ese embed o tiene ese enlace, que detecte que es un
   * estudiante y le deje visualizarlo. ¿Sería posible que, si se detecta docente de un grupo y estudiante de un grupo a la vez,
   * los estudiantes sigan el ritmo del docente? Si el docente pasa de diapo, al estudiante le pasa también. Esto permitiría
   * que los estudiantes pudieran fichar directamente sobre la presentación, lanzar votaciones, preguntas o repartir premios».
   *   · El DOCENTE que proyecta (en su Genially, o con «Proyectar» / pantalla completa) emite en qué diapositiva está:
   *     `stargate_envivo/{grupo}.sesion` (semana, clave de la diapositiva y cuál de ellas). Un botón «En directo» lo apaga.
   *   · El RECLUTA que la abre (el mismo embed del Genially, o desde «En vivo» de su Nave, `?seguir=1`) la ve en modo
   *     alumno: va a la misma diapositiva, ficha en la llamada a filas, vota en la votación y responde la pregunta en
   *     directo ahí mismo. Si se mueve por su cuenta, deja de seguir hasta que pulsa «Volver al ritmo».
   */
  var SEGUIR = q.get('seguir') === '1';
  /**
   * 🔴 20-sep · EL ENLACE DEL CHAT (?seguir=1&fichar=1). Norberto: «añade un enlace rápido para compartir por el chat
   * de Teams [para que] se puedan unir a la sesión (fichaje + se abre presentación)». Quien lo abre entra con su
   * cuenta, ve la presentación al ritmo de la clase y ficha SOLO en cuanto la llamada está abierta: sin botones.
   */
  var FICHAR = q.get('fichar') === '1';
  /**
   * 🔴 25-sep · EN DIFERIDO (?diferido=1). Norberto: «quiero que los estudiantes puedan ver las sesiones que vemos en clase
   * (para los estudiantes de diferido)… un estudiante en la semana 6 podrá ver todas las sesiones hasta la 6». Se abre
   * desde El Archivo de su Nave, una por semana. Entra como recluta pero NO sigue al docente (va a su ritmo), nunca pasa
   * de la semana en curso, lleva el panel de Genially de SU Comandante y quita lo que solo tiene sentido en directo.
   */
  var DIFERIDO = q.get('diferido') === '1';
  // 30-nov · LA RUEDA DEL PANEL TRAE AQUÍ (Norberto: «debería verse siempre, no quiero rastros de cosas viejas»): la consola abría su
  // ventana de siempre (secciones con una captura fija, sin ojo). Ahora abre esta sesión con ?configurar=1, que abre sola
  // «Configurar diapositivas» con las diapositivas de verdad y su ojo; al cerrarla, de vuelta a donde estabas.
  var CONFIGURAR = q.get('configurar') === '1', CONFIGURAR_ABIERTA = false;
  // 28-sep · desde el Archivo de la Nave se llega con la sesión ya elegida (&sem= / &pres= / &act=): se abre EN ella, no en
  // el índice de semanas (que sigue siendo la diapositiva 0, a un paso atrás o en la barra de abajo)
  var DIF_ELEGIDA = DIFERIDO && !!(q.get('sem') || q.get('pres') || q.get('act'));
  var SOLO_EN_DIRECTO = ['llamada', 'unete', 'alistaos'];
  var DIRECTO = { on:false, em:null, fallos:0 }, SEG = { on:true, d:{}, parar:null, mia:null, miaDe:'', mazoDe:'' };

  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function cargando(t,p){return '<div class="cargando"><div class="txt">'+t+'</div><div class="barra"><i></i></div>'+(p?'<div class="pista">'+p+'</div>':'')+'</div>';}

  // ---------- datos ----------
  // La vista PUA fusiona las semanas de cada tema: el mismo motor que el foro y la Nave, para que
  // nadie tenga que mantener dos calendarios.
  function semanas(){ return window.SGCAL.vista(st.tipo, SEM); }
  function planeta(n){ return PLAN[(Number(n)||1)-1] || null; }
  // `lanza` (el calendario) y el catálogo de retos nombran la misma misión con textos PARECIDOS pero
  // no idénticos: el calendario añade la coletilla de turno — «Reto B «La chispa» (imagen con IA)»
  // frente a «Reto B «La chispa»». Cruzarlos por igualdad exacta dejaba 9 de 19 misiones sin su
  // «qué hay que hacer», y sin ruido: la diapositiva salía, solo que muda. Lo cazó la batería 48.
  // Se cruza por el TÍTULO ENTRECOMILLADO, que es lo estable, y las Actividades —que no lo llevan—
  // por su número. Siempre contra el catálogo REGULAR: los PUA reutilizan los mismos ids.
  function nucleo(txt){
    var t=String(txt||'');
    var m=t.match(/«([^»]+)»/);
    if(m) return m[1].toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
    var a=t.match(/actividad\s+(\d)/i);
    return a?('actividad '+a[1]):'';
  }
  var _idx=null, _idxTipo=null;
  function idDeReto(txt){
    // 🔴 21-dic · primero el catálogo del tipo del grupo: en el PUA súper ligero, «Mide con método» es B5 (en REGULAR, L5)
    var t=st.tipo==='PUA'?'PUA':'REGULAR';
    if(!_idx||_idxTipo!==t){
      _idx={}; _idxTipo=t;
      (RET[t]||[]).concat(RET[t==='PUA'?'REGULAR':'PUA']||[]).forEach(function(r){
        var k=nucleo(r[1]); if(k&&!_idx[k]) _idx[k]=r[0];
      });
    }
    return _idx[nucleo(txt)]||'';
  }
  function badge(k){ return (window.SG&&window.SG.BADGE&&window.SG.BADGE[k])||null; }

  // ---------- piezas visuales ----------
  function yt(v,cuando){
    return '<div class="yt grande" data-id="'+esc(v.id)+'" role="button" tabindex="0">'
      +'<img src="https://i.ytimg.com/vi/'+esc(v.id)+'/maxresdefault.jpg" alt="" '
      +'onerror="this.src=\'https://i.ytimg.com/vi/'+esc(v.id)+'/hqdefault.jpg\'">'
      +'<span class="play">▶</span>'
      +(cuando?'<div class="cap"><b>'+esc(v.titulo)+'</b><em>'+esc(cuando)+'</em></div>':'')+'</div>';
  }
  function wireYt(scope){
    Array.prototype.forEach.call(scope.querySelectorAll('.yt'),function(el){
      el.onclick=function(){
        if(el.classList.contains('on')) return;
        var f=document.createElement('iframe');
        f.src='https://www.youtube-nocookie.com/embed/'+el.getAttribute('data-id')+'?autoplay=1&rel=0';
        f.allow='autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen=true;
        el.insertBefore(f,el.firstChild); el.classList.add('on');
      };
    });
  }

  // ---------- el mazo ----------
  // Cada diapositiva es {k:clave, rot:rótulo de la tira de pasos, html}. El rótulo se usa en el
  // índice y en la barra inferior: así el docente sabe siempre cuánto queda.
  /**
   * ════════ EL OPENING DE LA CLASE ════════
   *
   * Brief de Norberto: «debe servir de opening… sitúa al estudiante: antes, misiones hechas,
   * ranking, tip semanal o invitación, vídeo de inicio, retos que vamos a ver, y acaba con el
   * Genially embebido del grupo para iniciar la clase». Y sobre los datos del grupo: «TODA ESTA
   * INFO ES ORO Y ANIMA A VENCER».
   *
   * 🔴 Y tiene razón en el porqué, que es lo que hace que esto no sea decoración: un ranking
   * genérico no le importa a nadie, pero «esta semana Tritón, Nova y Orion han sacado la insignia
   * de Amara» es gente que está SENTADA EN ESA CLASE. Proyectar eso treinta segundos antes de
   * empezar hace más por la participación que cualquier discurso.
   *
   * Todo sale del tablero que ya se pide para saber la semana: cero peticiones nuevas.
   */
  /**
   * ════════ 14-sep · LA SESIÓN, REHECHA PARA PROYECTAR ════════
   *
   * Norberto, viéndola: «embellécela, usa animaciones y apóyate en los personajes e imágenes que
   * tenemos… tiene mucho aire… "Nómbralos en voz alta, la ceremonia la haces tú" rompe la magia: esto
   * se proyecta». Y el orden, que eligió él:
   *   Portada → Llamada a filas (se ve entrar a cada uno) → vídeo de intro → misiones de la semana
   *   pasada y quién las hizo → han movido ficha → ranking semanal 3º, 2º, 1º → top 5 → escuadrones →
   *   ticket de salida de tu escuadrón → lo nuevo + el simulador con NEBULA → misiones de hoy con su
   *   insignia → tu ejemplo → vídeo de cierre (siempre lo último).
   * Nada de lo que se proyecta le habla al docente: lo que es para él va en la tira de arriba.
   * Cada bloque se calla solo si no tiene datos: un podio de dos personas o un «0 %» no animan.
   */
  function vivos(){ return (st.d && st.d.reclutas) || []; }
  /** Mi escuadrón (la gente sentada en ESTA clase); si no sé quién mira, el grupo entero. */
  function miGente(){
    var t=vivos(); if(!st.miNombre) return t;
    var mios=t.filter(function(p){ return String(p.profe||'')===st.miNombre; });
    return mios.length ? mios : t;
  }
  function cara(p, cls){
    var src=''; try{ src=(window.SG&&SG.avatarSrc)?SG.avatarSrc(p.avatar,p.alias,p.xp,st.tipo).src:''; }catch(e){}
    return '<span class="cara'+(cls?' '+cls:'')+'" data-quien="'+esc(p.fid||p.ficha||p.alias||'')+'" title="Ver la ficha de '+esc(p.alias||'')+'">'+(src?'<img src="'+esc(src)+'" alt="" loading="lazy">'
      :'<b>'+esc(String(p.alias||'?').charAt(0).toUpperCase())+'</b>')+'</span>';
  }
  /**
   * 15-sep · LA FICHA DE CADA RECLUTA, AL PULSAR SU CARA. Norberto: «en el embed de clase, si pulso sobre
   * un estudiante debería abrirse su ficha (sin datos personales) para mostrar las insignias, cromos,
   * etc., así como los retos conseguidos». Las mismas reglas que la ficha del tablero, que también se
   * proyecta: su alias, su personaje, nivel y xp, insignias, cartas y retos. Ni créditos, ni correo, ni
   * nombre. Se abre DENTRO del mazo: en pantalla completa lo que queda fuera no se ve.
   */
  function quienEs(k){ return vivos().filter(function(p){ return (p.fid||p.ficha||p.alias||'')===k; })[0]||null; }
  function cerrarFicha(){ var o=root.querySelector('.ses-ficha'); if(o) o.remove(); }
  function abrirFicha(p){
    var mazo=root.querySelector('#mazo'); if(!mazo||!p) return;
    cerrarFicha();
    var av={src:'',rango:''}; try{ av=SG.avatarSrc(p.avatar,p.alias,p.xp,st.tipo)||av; }catch(e){}
    var pos=vivos().slice().sort(function(a,b){ return (b.xp||0)-(a.xp||0); }).indexOf(p)+1;
    var CR=window.SG_CROMOS||[], cat=(RET[st.tipo==='PUA'?'PUA':'REGULAR']||RET.REGULAR||[]), col=p.coleccion||{};
    var ins=(p.insignias||[]).map(function(k){ var b=badge(k);
      return '<span class="fr-ins"><img src="assets/img/insignias/'+esc(k)+'.webp" alt=""><em>'+esc((b&&b.nombre)||(window.SG_BADGE_NAMES||{})[k]||k)+'</em></span>'; }).join('');
    var cro=Object.keys(p.cromos||{}).map(function(k){ var c=CR.filter(function(x){ return x[0]===k; })[0], n=(p.cromos||{})[k]||1;
      return '<span class="fr-cro"><img src="assets/img/tarjetas/'+esc(k)+'_carta.png'+(window.SG_CARDV||'')+'" alt=""><em>'+esc(c?c[1]:k)+(n>1?' ×'+n:'')+'</em></span>'; }).join('');
    var retos=(p.hechos||[]).map(function(id){ var r=cat.filter(function(x){ return x[0]===id; })[0];
      return r?'<li><span class="ant-et">'+etiquetaReto(r[1])+'</span> «'+esc(tituloReto(r[1]))+'»</li>':''; }).join('');
    mazo.insertAdjacentHTML('beforeend','<div class="ses-ficha" role="dialog" aria-label="Ficha de '+esc(p.alias)+'"><div class="ses-ficha-fondo"></div>'
      +'<div class="fr-caja"><button type="button" class="ses-ficha-x" aria-label="Cerrar">×</button>'
      +'<div class="fr-cab">'+(av.src?'<img class="fr-av" src="'+esc(av.src)+'" alt="">':'')
      +'<div><div class="eyebrow amber">'+esc(av.rango||p.rango_nombre||'')+(pos>0?' · puesto '+pos:'')+'</div><h3>'+(p.corona?'<img class=ico src=assets/img/iconos/p/corona.png alt> ':'')+esc(p.alias)+'</h3>'
      +(p.titulo?'<div class="titulo-recluta">«'+esc(p.titulo)+'»</div>':'')
      +'<div class="small muted">Nivel '+(SG.nivel?SG.nivel(p.xp,st.tipo):(p.nivel||1))+' · '+(p.xp||0)+' xp'+(p.planeta?' · planeta '+esc(p.planeta):'')+(p.racha>=3?' · <img class=ico src=assets/img/iconos/p/fuego.png alt> '+p.racha+' semanas seguidas':'')+'</div></div></div>'
      +(p.bio?'<p class="fr-bio">«'+esc(p.bio)+'»</p>':'')
      +'<div class="fr-kpis"><div><b>'+(p.n||0)+'</b><span>de '+(Object.keys(window.SG_BADGE_NAMES||{}).length||27)+' insignias</span></div>'
      +'<div><b>'+(col.cromos?col.cromos.tengo:0)+'</b><span>de '+(col.cromos?col.cromos.total:26)+' cartas</span></div>'
      +'<div><b>'+(p.hechos||[]).length+'</b><span>retos conseguidos</span></div></div>'
      +(retos?'<h4>Retos conseguidos</h4><ul class="ses-ficha-retos">'+retos+'</ul>':'')
      +(ins?'<h4>Insignias</h4><div class="fr-lista">'+ins+'</div>':'')
      +(cro?'<h4>Cartas del álbum</h4><div class="fr-lista">'+cro+'</div>':'')
      +'</div></div>');
    var o=mazo.querySelector('.ses-ficha');
    o.querySelector('.ses-ficha-fondo').onclick=cerrarFicha; o.querySelector('.ses-ficha-x').onclick=cerrarFicha;
  }
  root.addEventListener('click',function(e){
    var t=e.target; if(!t||!t.closest||t.closest('a,.ses-ficha')) return;
    var c=t.closest('.cara[data-quien]'); if(!c) return;
    var p=quienEs(c.getAttribute('data-quien')); if(p){ e.stopPropagation(); abrirFicha(p); }
  });

  /** Una rejilla de caras con su alias (y lo que se quiera debajo). Si no caben, «y N más». */
  function caras(lista, max, pie, attr){
    var vis=lista.slice(0,max), resto=lista.length-vis.length;
    return '<div class="ses-caras">'+vis.map(function(p,i){
      return '<figure style="--i:'+i+'"'+(attr?attr(p):'')+'>'+cara(p)+'<figcaption>'+esc(p.alias)+(pie?pie(p):'')+'</figcaption></figure>';
    }).join('')+(resto>0?'<figure class="mas" style="--i:'+vis.length+'"><span class="cara"><b>+'+resto+'</b></span><figcaption>y '+resto+' más</figcaption></figure>':'')+'</div>';
  }
  /** La insignia de una misión: el relámpago del tema N da la del personaje (P N), el principal la del reto (R N). */
  function insigniaDe(id){
    // 16-sep · primero el catálogo (L1 lleva «La chispa»; XS, «Listo para la batalla»); si no, la regla de siempre
    var fila=(((window.SG_CATALOGO||{}).retos||{}).REGULAR||[]).filter(function(r){ return r.id===id; })[0];
    if(fila&&Array.isArray(fila.insignias)&&fila.insignias.length) return fila.insignias[0];
    var m=String(id||'').match(/^([ABL])(\d)$/); if(!m) return '';
    var pre=(m[1]==='B'?'R':'P')+m[2]+'_', ks=Object.keys((window.SG&&SG.BADGE)||{});
    for(var i=0;i<ks.length;i++) if(ks[i].indexOf(pre)===0) return ks[i];
    return '';
  }
  function tituloReto(txt){ var m=String(txt||'').match(/«([^»]+)»/); return m?m[1]:String(txt||''); }
  function etiquetaReto(txt){ var t=String(txt||''); return /^Reto principal/.test(t)?'Reto principal':/^Reto A/.test(t)?'Reto A':/^Reto B/.test(t)?'Reto B':/^Reto (\u26A1|rel[aá]mpago)/i.test(t)?'Reto relámpago':/^Actividad/.test(t)?'Actividad':/^Reto/.test(t)?'Reto':'Misión'; }
  /**
   * LOS VÍDEOS, CADA UNO EN SU SITIO. Norberto: «no pongas el vídeo de intro y el de cierre a
   * continuación… vídeo intro al principio, vídeo final siempre lo último». Con un tema de dos
   * semanas ya salía así (la intro en la 1.ª, el cierre en la 2.ª); en los de una sola semana (el 5 y
   * el 6) iban los tres seguidos. Los de misión («Misión · Actividad 1») van con las misiones.
   */
  function tipoVideo(v){
    var t=String((v[0]&&v[0].titulo)||''), c=String(v[1]||'');
    /**
     * 18-sep · Norberto, de la semana 1: «el docente explica la asignatura, después el tema 1»; «el vídeo del ePortfolio
     * intercámbialo por el del primer planeta». El momento lo dice el propio dato (`cuando` en _site_data.py): lo que
     * empieza por «Apertura» va antes del despegue; lo que empieza por «Tras el despegue», justo después, antes de los retos.
     */
    if(/^Apertura\b/i.test(c)) return 'inicio';
    if(/^Tras el despegue\b/i.test(c)) return 'tema';
    if(/^Fragmento/i.test(t)) return 'fragmento';
    if(/·\s*(cierre|finale)\b/i.test(t)) return 'cierre';   // 24-sep · el finale de Liminar ES su cierre
    if(/^Misi[oó]n|Plan de Ataque/i.test(t)) return 'mision';
    return 'inicio';
  }
  function diaVideo(v, i, kicker, rot){
    // 24-sep · cada vídeo, con su nombre en la barra («Cierre del planeta», «La misión»…): llamándose todos «Vídeo»,
    // el cierre de cada tema no se distinguía (Norberto: «todos los temas tienen un cierre y no aparece en las sesiones»)
    return {k:'video', rot:rot||'Vídeo', html:'<div class="dia video"><div class="kicker">'+kicker+'</div>'
      +'<h2>'+esc(v[0].titulo)+'</h2>'+yt(v[0],'')+'</div>'};
  }

  // ── 1 · la portada
  /**
   * 🔴 23-sep · EL COMANDANTE, DE CUERPO ENTERO: su pose (duda · reto · saludo) con el comandante que eligió el docente
   * (el del grupo, que ve también el alumnado que sigue la sesión). Si la pose no estuviera, cae al retrato en alta.
   */
  function cmdCuerpo(pose, cls){
    var k=window.SG.claveComandante(st.d, elComandante());
    return '<img class="cmd-cuerpo cmd-'+pose+(cls?' '+cls:'')+'" data-pose="'+pose+'" data-hd="'+esc(window.SG.comandanteHd(k))+'" src="'
      +esc(window.SG.comandanteCuerpo(k, pose))+'" alt="" onerror="if(this.dataset.hd&&this.src.indexOf(this.dataset.hd)<0){this.src=this.dataset.hd}">';
  }
  var conRetrato=function(f){ return function(el){ retratoAlVuelo(el); return f?f(el):null; }; };
  /**
   * 🔴 24-sep · LA BIBLIOTECA, EN LA SESIÓN. Norberto: «tenemos muchísimas imágenes generadas y no las estamos explotando…
   * muchas se convirtieron en vídeo… (sin sobrecargar, solo cuando enriquezca)». Cada semana tiene su fondo —la superficie
   * de su planeta (assets/img/fondos, de KIT_STARGATE/fondos); la primera semana de cada tema, la nave aterrizada; la 15,
   * las flotas— y la portada su clip de 5 s (assets/video: la nave aterrizando o el planeta girando), que se reproduce UNA
   * vez y se queda quieto. Detrás de la pregunta, los retos, la llamada y la despedida, el mismo fondo, muy suave.
   */
  function fondoSemana(s){
    var pl=Number(s.tema_n)?planeta(s.tema_n):null, L=semanas(), i=iDe(L, s);
    return window.SG.fondoSemana(pl&&pl[0], i>=0&&primeraDelTema(L, i));
  }
  function capaFondo(s, cls){ return '<div class="dia-fondo'+(cls?' '+cls:'')+'" style="background-image:url(\''+esc(fondoSemana(s).img)+'\')" aria-hidden="true"></div>'; }
  var SIN_MOVIMIENTO=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  /**
   * ════════ 🔴 2-oct · LO QUE SE DESCUBRE PULSANDO ════════
   *
   * Norberto, desde las sesiones de Mythos: «las cartas que se voltean, lo que se descubre pulsando y las animaciones».
   * La receta es la de Mythos (mythosclaude/docs/RECETA_MOVIMIENTO_Y_SONIDO.md); el motor, el de los fragmentos que ya
   * tenía el podio: lo escondido lleva `data-f="1"` y la diapositiva `frag:1`. Como mucho UNA cosa por diapositiva (con
   * más pasos, la clase se alarga), salvo el podio y la rueda de la nota (5-oct: «que se llene con cada nota»). Se descubre pulsándolo (`data-revelable`), con → / espacio / el mando
   * (primero descubre y a la siguiente pasa) o con R (descubre o vuelve a esconder). Al volver atrás se ve entera.
   * Lo que no tiene datos no sale escondido: sale como siempre.
   *   · rev-antes: se ve hasta descubrir · rev-despues: se ve al descubrir (los dos, con `data-f`)
   */
  /** 17-oct · la rejilla de «Las insignias en juego»: columnas iguales y filas uniformes (--c, --r), para que llenen la diapositiva. */
  function insRejilla(n){
    var c=n<=4?n:(n<=6?3:4), r=Math.ceil(n/c);
    return ' style="--c:'+c+';--r:'+r+'"';
  }
  function pistaRev(txt, ico){ return '<span class="rev-pista"><img class=ico src=assets/img/iconos/p/'+(ico||'ojo')+'.png alt> '+txt+'</span>'; }
  /** La carta de dos caras, en la misma celda de rejilla: mide lo que la cara más alta. `todo`=false si la pulsa otro. */
  function cartaRev(dorso, cara, cls, todo){
    return '<div class="carta'+(cls?' '+cls:'')+'"'+(todo===false?'':' data-revelable data-f="1" role="button" tabindex="0" aria-label="Voltear la carta"')+'>'
      +'<div class="carta-giro"><div class="carta-a">'+dorso+'</div><div class="carta-b">'+cara+'</div></div></div>';
  }
  function dorsoRev(txt, pista){
    return '<div class="carta-dorso"><span class="cd-sello"><img src="assets/img/iconos/p/pregunta.png" alt=""></span>'
      +(txt?'<b class="cd-txt">'+txt+'</b>':'')+(pista===false?'':pistaRev(pista||'Pulsa para descubrirlo'))+'</div>';
  }
  /** El sello: lo de dentro está en su sitio, invisible; el sello encima. */
  function selladoRev(dentro, txt){
    return '<div class="rev-sellado" data-revelable data-f="1" role="button" tabindex="0" aria-label="Romper el sello">'
      +'<div class="rev-dentro">'+dentro+'</div>'
      +'<div class="rev-sello"><span class="rs-cera"><img src="assets/img/iconos/p/candado.png" alt=""></span>'
      +'<b>'+(txt||'Sellado')+'</b>'+pistaRev('Pulsa para romper el sello', 'candado')+'</div></div>';
  }
  /**
   * 2-oct · EL SONIDO DE LA SESIÓN (SG.FIESTA, la misma preferencia «sgSonido» de toda la web; M o el altavoz lo quitan).
   * Suena solo en la pantalla que proyecta —nunca en la de quien sigue al docente— y solo con lo que alguien acaba de hacer
   * (al abrir no suena nada). Si se pasa deprisa, lo que estaba por sonar de la diapositiva anterior se cancela.
   */
  var SON={t:[]};
  function sonar(n, ms){
    if(st.alumno) return; var F=window.SG&&window.SG.FIESTA; if(!F||!F.sonar) return;
    if(ms) SON.t.push(setTimeout(function(){ F.sonar(n); }, ms)); else F.sonar(n);
  }
  function callarPendientes(){ SON.t.forEach(clearTimeout); SON.t=[]; }
  function sonarRev(sl, antes, f){
    if(f<=antes) return;   // volver a esconder, en silencio
    if(sl.k==='semanal') return sonar(f>=sl.frag?'nivel':'pop');
    if(sl.k==='anteriores') return sonar('chispa');
    if(sl.k==='retos-semana'||sl.k==='reto') return sonar('sello');
    sonar('volteo'); if(sl.k==='hasta') sonar('chispa', 380);
  }
  function suenaSesion(){ var F=window.SG&&window.SG.FIESTA; return !F||!F.suena||F.suena(); }
  var IC_SON='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var IC_MUDO='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4zM22 9l-6 6M16 9l6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function pintarSon(){
    var b=root.querySelector('#ses-son'); if(!b) return; var on=suenaSesion();
    b.innerHTML=(on?IC_SON:IC_MUDO)+'<span>'+(on?'Quitar el sonido':'Poner el sonido')+'</span>'; b.classList.toggle('mudo', !on);
    b.title=on?'Quitar el sonido (M)':'Poner el sonido (M)'; b.setAttribute('aria-label', b.title);
  }
  function alternarSon(){
    try{ localStorage.setItem('sgSonido', suenaSesion()?'no':'si'); }catch(e){}
    pintarSon(); if(suenaSesion()) sonar('pop');
  }
  /** El recuerdo empañado: intentan recordarlo antes de verlo. */
  function empanadoRev(dentro, pregunta){
    return '<div class="rev-empanado" data-revelable data-f="1" role="button" tabindex="0" aria-label="Mostrar el recuerdo">'
      +'<div class="rev-texto">'+dentro+'</div>'
      +'<div class="rev-velo"><b>'+pregunta+'</b>'+pistaRev('Pulsa para recordarlo')+'</div></div>';
  }
  /** El clip de la portada: se carga al llegar a ella, se reproduce una vez y se queda en su último fotograma. */
  function arrancaClip(el){
    var v=el.querySelector('video.pt-video'); if(!v||SIN_MOVIMIENTO) return null;
    if(!v.getAttribute('src')) v.setAttribute('src', v.getAttribute('data-src'));
    try{ v.currentTime=0; }catch(e){}
    var p=v.play(); if(p&&p.catch) p.catch(function(){});
    return function(){ try{ v.pause(); }catch(e){} };
  }
  /**
   * 🔴 23-sep · LA PREGUNTA DE LA CLASE. Del calendario oficial de la asignatura («Resolución de problemas en las clases en
   * directo»), una por clase. Norberto: «solo lanzamos la pregunta de reflexión y el docente la va respondiendo durante la
   * clase» y «aparece el comandante recortado con la pregunta en grande. No pongas nada más, sin explicaciones». Va tras la
   * portada y la llamada a filas (24-sep); en las semanas de dos clases con pregunta, sale una detrás de otra.
   */
  function diasPregunta(s){
    return ((s&&s.preguntas)||[]).map(function(q){
      return {k:'pregunta', sec:'pregunta', rot:'La pregunta', montar:conRetrato(null), html:
        '<div class="dia pregunta-clase con-fondo">'+capaFondo(s)+cmdCuerpo('duda')+'<p class="pc-q">'+esc(q[1])+'</p></div>'};
    });
  }
  /** Los retos de la semana, antes de sus misiones: el comandante con cara de desafío y lo que toca, en clase y en casa. */
  function diaRetosSemana(s){
    var ls=(s.lanza||[]).map(function(txt){ return {txt:txt, id:idDeReto(txt)}; }).filter(function(r){ return r.id && !/^X/.test(r.id); });
    if(!ls.length) return null;
    // 2-oct · sellados: se rompe el sello pulsándolo, con → o con R
    return {k:'retos-semana', sec:'misiones', rot:'Los retos', frag:1, montar:conRetrato(null), html:
      '<div class="dia retos-semana con-fondo">'+capaFondo(s)+cmdCuerpo('reto')
      +'<div class="rs-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/diana.png alt> Esta semana</div><h2>Vuestros retos</h2>'
      +selladoRev('<ul class="rs-lista">'
      +ls.map(function(r, i){ var rel=/^L\d$/.test(r.id);
        return '<li style="--i:'+i+'"><span class="rs-donde'+(rel?' clase':'')+'">'+(rel?'En clase':'En casa')+'</span><b>«'+esc(tituloReto(r.txt))+'»</b></li>'; }).join('')
      // 26-sep · el relámpago, en clase… o después, cuando cada cual quiera (Norberto)
      +'</ul>'+(ls.some(function(r){ return /^L\d$/.test(r.id); })?'<p class="rs-despues">El relámpago, en clase… <b>o después, cuando tú quieras</b>.</p>':''),
        ls.length===1?'Un reto sellado':ls.length+' retos sellados')+'</div></div>'};
  }
  /** La despedida: el comandante saluda. En la última clase del viaje, la cita para después de la batalla (el examen). */
  function diaHastaPronto(fin, aDonde, sig){
    if(aDonde==='forge') return {k:'hasta', sec:'cierre', rot:'Hasta Fôrge', montar:conRetrato(null), html:
      '<div class="dia hasta-pronto con-fondo"><div class="dia-fondo" style="background-image:url(\'assets/img/pres/perfil_en_vuelo.webp\')" aria-hidden="true"></div>'+cmdCuerpo('saludo')
      +'<div class="hp-txt"><h2>Nos vemos en Fôrge</h2><p class="sub">En la <b>sesión 2</b> empieza el Tema 1: vuestra hoja de ruta, con la IA como ayudante.</p></div></div>'};
    /**
     * 2-oct · «¿QUÉ PASARÁ LA SEMANA QUE VIENE?», en una carta boca abajo: al voltearla, el tema de la semana siguiente y
     * su planeta (del calendario, como la portada de esa semana). Cierre con intriga. Si no hay semana siguiente, sin carta.
     */
    var pl=!fin&&sig?(Number(sig.tema_n)?planeta(sig.tema_n):(sig.planeta&&sig.planeta.length?sig.planeta:null)):null;
    var carta=!fin&&sig&&sig.tema?cartaRev(dorsoRev('¿Qué pasará la semana que viene?'),
      '<div class="hp-sig">'+(pl?'<img class="hp-pl" src="assets/img/planetas/'+esc(pl[0])+'.png'+(window.SG_IMGV||'')+'" alt="">':'')
      +'<div class="hp-sig-t"><span class="hp-sem">La semana '+esc(String(sig.sem))+'</span><b>'+esc(sig.tema)+'</b>'
      +(sig.sub?'<span class="hp-sub">'+esc(sig.sub)+'</span>':'')
      +(sig.capitulo?'<span class="hp-cap">Nuevo capítulo: «'+esc(sig.capitulo)+'»</span>':'')+'</div></div>', 'hp-carta'):'';
    return {k:'hasta', sec:'cierre', rot:fin?'Tras la batalla':'Hasta pronto', frag:carta?1:0, montar:conRetrato(null), html:
      '<div class="dia hasta-pronto con-fondo'+(fin?' fin-viaje':'')+'"><div class="dia-fondo" style="background-image:url(\'assets/img/pres/'+(fin?'flotas':'perfil_en_vuelo')+'.webp\')" aria-hidden="true"></div>'+cmdCuerpo('saludo')+'<div class="hp-txt">'
      +(fin?'<h2>Vuelve después de la batalla para ver el desenlace</h2>'
           +'<p class="sub">Cuando acabe el viaje se abren en tu Nave, en El Archivo, <b>la batalla de la Ciudadela Gris</b> y, detrás, el último fragmento.</p>'
           :'<h2>Hasta la próxima, recluta</h2>'+carta)+'</div></div>'};
  }
  /**
   * 🔴 24-sep · EL TRIPULANTE DE LA SEMANA. Norberto: «haz hincapié en el fragmento. Dedica una página entera al personaje,
   * su misión y haz referencia al fragmento prohibido para que lo desbloqueen». Sale la semana que se lanza el relámpago
   * que lo recupera (L1–L8): su carta, quién era, su historia y su lección (NARRATIVA_V3_LA_CERO.md), su frase, y que su
   * fragmento está prohibido hasta que se gana con ese relámpago.
   */
  function diaTripulante(s){
    // 🔴 21-dic · en un PUA lo recupera el reto principal de su semana (`reto_pua` de su fragmento), no un relámpago
    var FRP=st.tipo==='PUA'?(window.SG_FRAGMENTOS||[]).filter(function(f){ return f.reto_pua; }):[];
    var nDe=function(id){ if(/^L[1-8]$/.test(id)) return id.slice(1); var f=FRP.filter(function(x){ return x.reto_pua===id; })[0]; return f?String(f.n):''; };
    var ls=(s.lanza||[]).map(function(txt){ return {txt:txt, id:idDeReto(txt)}; }).filter(function(r){ return !!nDe(r.id); });
    if(!ls.length) return null;
    var r=ls[0], n=nDe(r.id), T=window.SG_TRIPULANTES||{}, k=Object.keys(T).filter(function(x){ return x.indexOf('P'+n+'_')===0; })[0], t=k&&T[k];
    if(!t) return null;
    /**
     * 2-oct · Y LLEGA BOCA ABAJO: «¿Quién es?». Sale una sola vez en todo el viaje (la semana de su relámpago), así que
     * siempre es la primera. Antes de voltearla se ven su papel y su frase; su nombre, su cara y su retrato, al voltearla
     * (pulsándola, con → o con R). Por eso la barra de abajo ya no dice su nombre: lo destripaba.
     */
    return {k:'tripulante', sec:'tripulante', rot:'¿Quién es?', frag:1, html:
      '<div class="dia tripulante con-fondo"><div class="dia-fondo tp-retrato rev-despues" data-f="1" style="background-image:url(\'assets/img/tripulacion/'+esc(k)+'.webp\')" aria-hidden="true"></div>'
      +cartaRev(dorsoRev('¿Quién es?'), '<img src="'+esc(t.carta)+'" alt="La carta de '+esc(t.nombre)+'">', 'tp-carta')
      +'<div class="tp-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/gente.png alt> La Tripulación Cero · Tema '+esc(n)+'</div>'
      +'<div class="tp-capas"><div class="tp-antes rev-antes" data-f="1"><h2>¿Quién es?</h2><p class="tp-rol">'+esc(t.rol)+'</p>'
      +(t.cita?'<blockquote class="tp-cita">«'+esc(t.cita)+'»</blockquote>':'<p class="tp-lec"><b>Su lección:</b> '+esc(t.leccion)+'</p>')+'</div>'
      +'<div class="tp-despues rev-despues" data-f="1">'
      +'<h2>'+esc(t.nombre)+'</h2><p class="tp-rol">'+esc(t.rol)+'</p>'
      +'<p class="tp-hist">'+esc(t.historia)+'</p>'
      +'<p class="tp-lec"><b>Su lección:</b> '+esc(t.leccion)+'</p>'
      +(t.cita?'<blockquote class="tp-cita">«'+esc(t.cita)+'»</blockquote>':'')
      +'<div class="tp-frag"><img class=ico src=assets/img/iconos/p/candado.png alt><div><b>Su fragmento está prohibido</b> hasta que alguien lo recupere. '
      +'Haz el '+(/^L/.test(r.id)?'relámpago':'reto')+' <b>«'+esc(tituloReto(r.txt))+'»</b> y su vídeo se abrirá en tu Nave, en El Archivo. Solo lo ve quien lo gana.</div></div>'
      +'</div></div></div></div>'};
  }
  function diaPortada(s, n){
    // 24-sep · la semana sin tema (la 15) lleva el planeta de la Estática (ojo: planeta(0) daba Fôrge)
    var pl=Number(s.tema_n)?planeta(s.tema_n):(s.planeta&&s.planeta.length?s.planeta:null), F=fondoSemana(s);
    return {k:'portada', rot:'Portada', html:
      '<div class="dia portada con-fondo'+(F.clip?' con-clip':'')+(pl?' con-planeta':'')+'">'
      +'<div class="pt-fondo" style="background-image:url(\''+esc(F.img)+'\')" aria-hidden="true"></div>'
      +(F.clip?'<video class="pt-video" muted playsinline preload="none" data-src="'+esc(F.clip)+'" poster="'+esc(F.img)+'" aria-hidden="true"></video>':'')
      +(pl?'<img class="planeta" src="assets/img/planetas/'+esc(pl[0])+'.png'+(window.SG_IMGV||'')+'" alt="">':'')
      +cmdCuerpo('saludo', 'pt-cmd')
      +'<div class="txt"><div class="kicker">Semana '+s.sem+' de '+n+(st.nombre?' · '+esc(st.nombre):'')+'</div>'
      +'<h1>'+esc(s.tema)+'</h1><p class="sub">'+esc(s.sub||'')+'</p>'
      +(pl?'<p class="planeta-nom">Planeta <b>'+esc(pl[1])+'</b> · '+esc(pl[2])+'</p>':'')
      +rutaCurso(Number(s.sem)||0, n)
      +(s.capitulo?'<p class="pill amber">Nuevo capítulo de la historia: «'+esc(s.capitulo)+'»</p>':'')
      /**
       * 🔴 20-sep · EL ENLACE PARA EL CHAT. Norberto: «añade un enlace rápido para compartir por el chat de Teams
       * [para que] se puedan unir a la sesión (fichaje + se abre presentación). En la primera diapositiva debería
       * estar, botón de copiar». Solo lo ve quien da la clase (al recluta no le sirve de nada).
       */
      +(!st.alumno&&st.per&&st.yo?'<p class="pt-chat"><button type="button" class="btn min" id="ses-chat">Copiar el enlace para el chat</button> <span class="small" id="ses-chat-m">Entran con su cuenta, fichan solos y ven esta presentación.</span></p>':'')
      +'</div></div>', montar: conRetrato(function(el){ var a=montarPortada(el), b=arrancaClip(el); return function(){ if(a) a(); if(b) b(); }; })};
  }
  /**
   * 5-oct · EL CURSO ENTERO EN UNA LÍNEA (Norberto: gráficas en lo que se proyecta). Las semanas como marcas, cada planeta
   * en la semana en que empieza su tema, lo recorrido en color y la nave en esta semana: «semana 3 de 16», a la vista.
   */
  function rutaCurso(sem, n){
    var L=semanas(); n=Number(n)||L.length; if(!sem||!n) return '';
    var x=function(k){ return ((k-.5)/n*100).toFixed(2)+'%'; }, vistos={}, pls='';
    L.forEach(function(w){ var t=Number(w.tema_n), k=Number(w.sem); if(!t||vistos[t]) return; vistos[t]=1; var p=planeta(t); if(!p) return;
      pls+='<img class="rc-pl'+(k<=sem?' hecho':'')+(Number(w.tema_n)===Number((L.filter(function(z){ return Number(z.sem)===sem; })[0]||{}).tema_n)?' aqui':'')
        +'" style="left:'+x(k)+'" src="assets/img/planetas/'+esc(p[0])+'.png'+(window.SG_IMGV||'')+'" alt="'+esc(p[1])+'" title="Tema '+t+' · '+esc(p[1])+'">'; });
    var marcas=''; for(var k=1;k<=n;k++) marcas+='<i class="rc-m'+(k<=sem?' hecho':'')+'" style="left:'+x(k)+'"></i>';
    return '<div class="ruta-curso" style="--hasta:'+x(sem)+'" aria-label="Semana '+sem+' de '+n+'"><div class="rc-linea"><span class="rc-hecho"></span>'+marcas+pls
      +'<img class="rc-nave" src="assets/img/iconos/p/cohete.png" alt=""></div><p class="rc-txt">Semana <b>'+sem+'</b> de '+n+(n>sem?' · quedan '+(n-sem):'')+'</p></div>';
  }
  /** El enlace que se pega en el chat: sigue la clase y ficha solo en cuanto la llamada está abierta. */
  function enlaceClase(){
    var u=new URL('sesion.html', location.href); u.search='';
    u.searchParams.set('per', st.per); u.searchParams.set('seguir','1'); u.searchParams.set('fichar','1');
    return u.href;
  }
  function montarPortada(el){
    var b=el.querySelector('#ses-chat'), m=el.querySelector('#ses-chat-m'); if(!b) return null;
    b.onclick=function(){
      var txt='Clase de hoy'+(st.nombre?' · '+st.nombre:'')+': entra aquí, fichas solo y ves la presentación al mismo ritmo que en clase.\n'+enlaceClase();
      (navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(txt):Promise.reject())
        .then(function(){ m.textContent='✓ Copiado: pégalo en el chat de Teams.'; },
              function(){ m.textContent='No he podido copiarlo: '+enlaceClase(); });
    };
    return null;
  }

  // ── 2 · la llamada a filas, con la gente entrando en directo
  var MINUTOS=[10, 30, 60, 120];
  // 17-sep · el recluta ficha AQUÍ, sobre la presentación (Norberto: «que los estudiantes pudieran fichar directamente sobre la presentación»)
  function llamadaAlumno(M, mando){
    if(!M||!M.llamadaAbierta||!M.ficharLlamada||!st.ficha){ mando.innerHTML='<p class="sub">Ficha desde tu Nave.</p>'; return null; }
    var vivo=true, hecho=false, yendo=false;
    // 11-nov · su tripulación en el globo (la que ya ha dicho de dónde es) y, al fichar, su ciudad si aún no la ha dicho
    var dia=mando.closest&&mando.closest('.dia.llamada'), globo=dia&&dia.parentNode ? globoDeLaLlamada(dia.parentNode, { vacio:'Aún no hay nadie de tu tripulación en el globo.' }) : null;
    if(globo) globo.gente(vivos());
    var trasFichar=function(){ if(window.SG&&SG.origen) SG.origen.alFichar(st.per); };
    // 🔴 20-sep · quien entra por el enlace del chat (?fichar=1) NO pulsa nada: ficha «solo, en cuanto la
    // llamada está abierta». El botón se queda para quien abre la presentación por su cuenta.
    var fichar=function(){
      if(!vivo||hecho||yendo) return; yendo=true;
      mando.innerHTML='<p class="sub">Fichando…</p>';
      M.ficharLlamada(st.per, st.ficha).then(function(){
        hecho=true; if(vivo) mando.innerHTML='<p class="sub"><b>Presente.</b> Ya estás en la lista de hoy.</p>'; trasFichar();
      },function(err){ yendo=false; if(vivo) mando.innerHTML='<p class="ses-err">No he podido ficharte: '+esc(String((err&&err.message)||err))+'</p>'; });
    };
    var mira=function(){
      if(!vivo||hecho) return;
      M.llamadaAbierta(st.per).then(function(s){
        if(!vivo||hecho) return;
        if(!s){ if(!yendo) mando.innerHTML='<p class="sub">Tu Comandante aún no ha tocado la llamada.</p>'; return; }
        if(FICHAR) return fichar();
        if(mando.querySelector('#ses-al-presente')) return;
        mando.innerHTML='<button type="button" class="btn primary grande" id="ses-al-presente">Presente</button><p class="ses-err" id="ses-al-err"></p>';
        mando.querySelector('#ses-al-presente').onclick=function(e){
          var b=e.currentTarget; b.disabled=true; b.textContent='Fichando…';
          M.ficharLlamada(st.per, st.ficha).then(function(){ hecho=true; mando.innerHTML='<p class="sub"><b>Presente.</b> Ya estás en la lista de hoy.</p>'; trasFichar(); })
            .catch(function(err){ b.disabled=false; b.textContent='Presente'; mando.querySelector('#ses-al-err').textContent=String(err&&err.message||err); });
        };
      }).catch(function(){});
    };
    mira(); var iv=setInterval(mira, 5000);
    return function(){ vivo=false; clearInterval(iv); if(globo) globo.fin(); };
  }
  /**
   * 19-sep · ÚNETE A LA CLASE, en las semanas 1 y 2. Norberto: «en la sesión de la semana 1 y semana 2, deberías añadir una
   * diapositiva con el enlace para unirse a la clase y el código, junto con botón de copiar invitación directa para que el
   * docente pueda pasarlo por el chat de forma sencilla». El código, en grande (se proyecta: lo copian de la pantalla); el
   * botón copia el mensaje con el enlace directo (el mismo de «Copiar invitación» de la consola). El código no viaja en el
   * tablero público: lo lee aquí la cuenta del docente, del documento del grupo.
   */
  // 24-sep · Norberto: «que en la llamada a filas también salga el avatar del docente en vez del capitán». Las dos (Únete
  // y la llamada) llevan ahora al comandante del docente de cuerpo entero: saludando al entrar, señalando al pasar lista.
  function diaUnete(){
    return {k:'unete', sec:'unete', rot:'Únete a la clase', html:
      '<div class="dia llamada unete">'+cmdCuerpo('saludo','ll-cap')
      +'<div class="ll-cuerpo"><div class="kicker"><img class=ico src=assets/img/iconos/p/gente.png alt> Primeras semanas</div><h2>Únete a la tripulación</h2>'
      +'<p class="sub">Entra en <b>'+esc(location.host)+'</b>, pulsa <b>Iniciar sesión con Google</b> y, cuando te lo pida, escribe el código de clase:</p>'
      +'<div class="un-cod" id="ses-un-cod" aria-live="polite">······</div>'
      +'<p class="un-pie"><button type="button" class="btn primary" id="ses-un-copiar" disabled>Copiar el enlace para alistarse</button> <span class="small" id="ses-un-msg"></span></p>'
      +'</div></div>', montar: conRetrato(montarUnete)};
  }
  function montarUnete(el){
    var M=window.SG&&window.SG.MOTOR, cod=el.querySelector('#ses-un-cod'), b=el.querySelector('#ses-un-copiar'), msg=el.querySelector('#ses-un-msg');
    // 16-oct · el recluta la ve cuando sigue al docente en directo: él ya está dentro (el código no lo lee: es del equipo docente)
    if(st.alumno){ cod.textContent='✓'; if(b) b.hidden=true; msg.textContent='Tú ya estás a bordo: tu Comandante está dando el código a quien aún no ha entrado.'; return null; }
    if(!M||!M.getDoc||!st.per){ cod.textContent='—'; msg.textContent='Entra con tu cuenta de docente para verlo.'; return null; }
    M.getDoc(M.doc(M.db,'projects',st.per)).then(function(d){
      var c=d&&d.exists()?String(d.data().joinCode||''):'';
      if(!c){ cod.textContent='—'; msg.textContent='Este grupo no tiene código de clase: pídeselo a tu referente.'; return; }
      cod.textContent=c;
      var txt=M.invitacion({id:st.per, codigo:c});
      b.disabled=false;
      b.onclick=function(){
        (navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(txt):Promise.reject())
          .then(function(){ msg.textContent='✓ Enlace copiado: pégalo en el chat.'; },function(){ msg.textContent='No he podido copiarla: selecciona el código de la pantalla.'; });
      };
    }).catch(function(){ cod.textContent='—'; msg.textContent='No he podido leer el código.'; });
    return null;
  }
  function diaLlamada(){
    return {k:'llamada', rot:'Llamada a filas', html:
      '<div class="dia llamada">'+cmdCuerpo('reto','ll-cap')
      +'<div class="ll-cuerpo"><div class="kicker"><img class=ico src=assets/img/iconos/p/clase.png alt> Para empezar</div><h2>Llamada a filas</h2>'
      +'<p class="sub">Entra en tu Nave y pulsa <b><img class=ico src=assets/img/iconos/p/gente.png alt> Presente</b>.</p>'
      +'<div class="ll-mando" id="ses-ll"><p class="sub">Un momento…</p></div>'
      +'<div id="ses-ll-gente"></div></div>'
      +'<div class="ll-mapa" id="ses-ll-mapa" hidden><div class="ll-mapa-lienzo"></div><p class="ll-mapa-n" id="ses-ll-mapa-n" aria-live="polite"></p></div></div>', montar: conRetrato(montarLlamada)};
  }
  /**
   * 11-nov · EL GLOBO DE LA LLAMADA A FILAS (GamificaPro `GP.mapaMundo` con `globo`; los puntos, de la pieza `origen`). Norberto: «que
   * cuando entren en directo ya aparezca el mapa… la pantalla de espera mientras se unen sea el mapa 3D y vayan apareciendo destellos
   * desde las ciudades que se conectan». Mientras esperas, el globo gira solo; cada recluta que ficha se enciende en su ciudad con un
   * destello (la de `mod_mapa/{grupo}`: una lectura para toda la sala, ninguna por recluta), y el globo se mece sobre la tripulación.
   * Quien aún no ha dicho de dónde es, se le pregunta al fichar (origen-sg.js) y aparece en cuanto contesta. Se arrastra para girarlo.
   * Al recluta que sigue la sesión, su tripulación entera (la que ya ha dicho de dónde es). Sin canvas, el plano; sin la pieza, las caras.
   * Para verlo sin clase: `sesion.html?per=demo-stargate&mapa=prueba` (ciudades de mentira; no toca el servidor).
   */
  var MAPA_PRUEBA = q.get('mapa')==='prueba';
  var CIUDADES_PRUEBA = [[40.42,-3.7,'ES','Madrid'],[19.43,-99.13,'MX','Ciudad de México'],[4.71,-74.07,'CO','Bogotá'],[37.39,-5.98,'ES','Sevilla'],
    [-12.05,-77.04,'PE','Lima'],[-34.6,-58.38,'AR','Buenos Aires'],[-33.45,-70.66,'CL','Santiago'],[41.39,2.17,'ES','Barcelona'],
    [-0.23,-78.52,'EC','Quito'],[38.72,-9.14,'PT','Lisboa'],[39.47,-0.38,'ES','Valencia'],[10.49,-66.88,'VE','Caracas'],
    [18.48,-69.9,'DO','Santo Domingo'],[43.26,-2.93,'ES','Bilbao'],[14.63,-90.51,'GT','Guatemala'],[28.12,-15.43,'ES','Las Palmas'],
    [-16.5,-68.15,'BO','La Paz'],[9.93,-84.08,'CR','San José'],[37.18,-3.6,'ES','Granada'],[42.88,-8.54,'ES','Santiago de Compostela']];
  function globoDeLaLlamada(el, o){
    var caja=el.querySelector('#ses-ll-mapa'), dia=el.querySelector('.dia.llamada'), M=window.SG&&window.SG.MOTOR;
    if(!caja||!dia||!window.GP||!window.GP.mapaMundo||(!MAPA_PRUEBA&&!(M&&M.mapaEscuchar&&st.per))) return null;
    var puntos={}, gente=[], mapa=null, quita=null, vivo=true, n=el.querySelector('#ses-ll-mapa-n');
    var pin=function(p, x){ var src=''; try{ src=(window.SG&&SG.avatarSrc)?SG.avatarSrc(p.avatar,p.alias,p.xp,st.tipo).src:''; }catch(e){}
      return { id:p.fid, alias:p.alias||'Recluta', img:src, lat:x.la, lon:x.lo, pais:x.p, ciudad:x.c||'' }; };
    var pintar=function(){
      if(!vivo) return;
      if(!mapa){
        caja.hidden=false; dia.classList.add('con-mapa');
        mapa=window.GP.mapaMundo.crear(caja.querySelector('.ll-mapa-lienzo'), { llenar:true, avisar:true, animarAlEmpezar:true, minAncho:60,
          globo:{ lon:-38, lat:22 }, brillo:true, textos:{ vacio:o.vacio, pista:'Arrastra para girar' } });
      }
      var lista=gente.filter(function(p){ return p.fid&&puntos[p.fid]; }).map(function(p){ return pin(p, puntos[p.fid]); });
      mapa.poner(lista);
      var paises={}; lista.forEach(function(x){ paises[x.pais]=1; }); var np=Object.keys(paises).length, sin=gente.length-lista.length;
      if(n) n.textContent=!gente.length ? '' : lista.length+(lista.length===1?' en el globo':' en el globo')+' · '+np+(np===1?' país':' países')
        +(sin>0&&o.sinCiudad ? ' · '+sin+' sin ciudad todavía' : '');
      // 16-nov · con el globo, las caras se ocultan: si ya ha fichado alguien sin ciudad, el globo no puede decir «Esperando al primero…»
      var vac=caja.querySelector('.gpmm-vacio'); if(vac) vac.textContent=gente.length ? gente.length+' a bordo · falta'+(gente.length===1?' su ciudad':'n sus ciudades') : o.vacio;
    };
    if(MAPA_PRUEBA) vivos().forEach(function(p, i){ var c=CIUDADES_PRUEBA[i%CIUDADES_PRUEBA.length]; if(p.fid) puntos[p.fid]={ la:c[0], lo:c[1], p:c[2], c:c[3] }; });
    else quita=M.mapaEscuchar(st.per, function(P){ puntos=P||{}; pintar(); }, function(){ /* sin permiso o sin red: se queda lo que había */ });
    pintar();
    return {
      gente: function(g){ gente=(g||[]).slice(); pintar(); },
      fin: function(){ vivo=false; if(quita) try{ quita(); }catch(e){} if(mapa&&mapa.destruir) try{ mapa.destruir(); }catch(e){} }
    };
  }
  /** La llamada de prueba (`&mapa=prueba`, solo en el grupo demo): llegan los reclutas del tablero, uno a uno, sin servidor. */
  function llamadaDePrueba(el, mando, caja){
    var g=globoDeLaLlamada(el, { vacio:'Esperando al primero…', sinCiudad:true }); if(!g){ mando.innerHTML='<p class="sub">Sin globo en este navegador.</p>'; return null; }
    var todos=vivos().filter(function(p){ return p.fid; }), k=0, tot=Math.max(1, todos.length);
    mando.innerHTML='<div class="ll-viva"><div class="ll-aro"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="ll-aro-p" cx="60" cy="60" r="50"/><circle class="ll-aro-f" cx="60" cy="60" r="50"/></svg>'
      +'<div class="ll-aro-c"><b id="ses-ll-n">0</b><span>de <i id="ses-ll-de">'+tot+'</i></span></div></div><span class="ll-punto"></span> <span id="ses-ll-pal">a bordo</span>'
      +'<span class="ll-cuenta">prueba: nadie ficha de verdad</span></div>';
    var paso=function(){
      if(k>=todos.length) return;
      k++; g.gente(todos.slice(0,k));
      var c=el.querySelector('#ses-ll-n'); if(c) c.textContent=k;
      var aro=el.querySelector('.ll-aro-f'); if(aro) aro.style.strokeDasharray=(2*Math.PI*50*Math.min(1,k/tot)).toFixed(1)+' 400';
      var ll=el.querySelector('.ll-aro'); if(ll) ll.classList.toggle('llena', k>=tot);
    };
    var iv=setTimeout(function t(){ paso(); if(k<todos.length) iv=setTimeout(t, 1400); }, 1800);
    return function(){ clearTimeout(iv); g.fin(); };
  }
  /** Los de tu escuadrón (o, si no hay escuadrones, todo el grupo); nunca menos de los que ya han fichado. */
  function totalLlamada(fichados){
    var V=vivos(), mios=V.filter(function(p){ return st.miNombre && p.profe===st.miNombre; }).length;
    return Math.max(mios||V.length, fichados||0);
  }
  function montarLlamada(el){
    var M=window.SG&&window.SG.MOTOR, mando=el.querySelector('#ses-ll'), caja=el.querySelector('#ses-ll-gente');
    if(MAPA_PRUEBA && !st.alumno && st.per===(window.SG_PER_DEMO||'demo-stargate')) return llamadaDePrueba(el, mando, caja);
    if(st.alumno) return llamadaAlumno(M, mando);
    if(!M||!M.llamadaAbierta||!st.per){
      mando.innerHTML='<p class="sub">Ábrela desde tu Genially o desde tu Nave.</p>';
      // 11-nov · la ventana de la presentación arranca de cero y el motor (Firebase) puede llegar después de pintar la diapositiva:
      // sin esto se quedaba sin la llamada y sin el globo hasta cambiar de diapositiva. Cuando llega, se monta otra vez.
      if(!M&&st.per){ var sigue=true, otra=null, alMotor=function(){ if(sigue&&el.isConnected) otra=montarLlamada(el); };
        document.addEventListener('sg:motor', alMotor, {once:true});
        return function(){ sigue=false; document.removeEventListener('sg:motor', alMotor); if(otra) try{ otra(); }catch(e){} }; }
      return null;
    }
    var reloj=null, vivo=true, vistos={};
    var globo=globoDeLaLlamada(el, { vacio:'Esperando al primero…', sinCiudad:true });
    var cerrada=function(){
      // 16-nov · en la ventana que se comparte (presentar=1) no se toca nada: sin minutos ni botón, solo lo que ve la clase
      if(PRES){ mando.innerHTML=''; caja.innerHTML=''; if(globo) globo.gente([]); return; }
      var min=MINUTOS[1];
      mando.innerHTML='<div class="ll-minutos">'+MINUTOS.map(function(m){ return '<button type="button" class="ll-m'+(m===min?' on':'')+'" data-min="'+m+'">'+m+' min</button>'; }).join('')+'</div>'
        // 2-dic · el regalo, una cápsula al azar por defecto (SG.regaloLlamada, stargate.js)
        +'<div id="ses-ll-sobre">'+(window.SG&&SG.regaloLlamada?SG.regaloLlamada.html('ses-ll'):'')+'</div>'
        +'<button type="button" class="btn primary grande" id="ses-ll-tocar"><img class=ico src=assets/img/iconos/p/clase.png alt> Tocar llamada a filas</button><p class="ses-err" id="ses-ll-err"></p>';
      Array.prototype.forEach.call(mando.querySelectorAll('.ll-m'),function(b){ b.onclick=function(){
        min=Number(b.getAttribute('data-min')); Array.prototype.forEach.call(mando.querySelectorAll('.ll-m'),function(x){ x.classList.toggle('on', x===b); }); }; });
      mando.querySelector('#ses-ll-tocar').onclick=function(e){
        var b=e.currentTarget; b.disabled=true; b.textContent='Tocando…';
        M.abrirLlamada(st.per, min, { regalo: window.SG&&SG.regaloLlamada ? SG.regaloLlamada.leer(mando) : 'capsula' })
          .then(function(r){ if(vivo) abierta({ id:r.id, hasta:r.hasta }); })
          .catch(function(err){ b.disabled=false; b.innerHTML='<img class=ico src=assets/img/iconos/p/clase.png alt> Tocar llamada a filas'; mando.querySelector('#ses-ll-err').textContent=String(err&&err.message||err); });
      };
    };
    var pintaGente=function(id){
      M.fichajesDe(id).then(function(f){
        if(!vivo) return;
        // 5-oct · el fichaje de un fantasma (alguien del equipo docente jugando como recluta) no se proyecta ni se cuenta;
        // y sin quitarlo aquí, no estar en `reclutas` haría pedir el tablero otra vez a cada vuelta
        var fant={}; ((st.d&&st.d.fantasmas)||[]).forEach(function(p){ if(p.fid) fant[p.fid]=1; });
        f=f.filter(function(x){ return !fant[x.studentProfileId]; });
        var porFicha={}; vivos().forEach(function(p){ if(p.fid) porFicha[p.fid]=p; });
        // quien no está en la lista se ha alistado después de abrir la sesión: se pide otra vez
        if(f.some(function(x){ return !porFicha[x.studentProfileId]; }))
          refrescarTablero().then(function(ok){ if(ok&&vivo) pintaGente(id); });
        var gente=f.map(function(x){ return porFicha[x.studentProfileId] || { fid:x.studentProfileId, alias:'Recluta', avatar:null, xp:0 }; });
        if(globo) globo.gente(gente);
        var cuantos=el.querySelector('#ses-ll-n'), tot=totalLlamada(f.length);
        if(cuantos && Number(cuantos.getAttribute('data-ahora')||0)!==f.length) contar(cuantos, f.length);
        var de=el.querySelector('#ses-ll-de'); if(de) de.textContent=tot;
        var aro=el.querySelector('.ll-aro-f'); if(aro) aro.style.strokeDasharray=(2*Math.PI*50*Math.min(1,f.length/(tot||1))).toFixed(1)+' 400';
        var ll=el.querySelector('.ll-aro'); if(ll) ll.classList.toggle('llena', !!tot && f.length>=tot);
        var pal=el.querySelector('#ses-ll-pal'); if(pal) pal.textContent=tot&&f.length>=tot?'¡todos a bordo!':'a bordo';
        caja.innerHTML=gente.length ? '<div class="ses-caras ll">'+gente.map(function(p,i){
            var nuevo=!vistos[p.fid]; vistos[p.fid]=true;
            return '<figure class="'+(nuevo?'nuevo':'')+'" style="--i:0">'+cara(p)+'<figcaption>'+esc(p.alias)+'</figcaption></figure>'; }).join('')+'</div>'
          : '<p class="ll-esperando">Esperando al primero…</p>';
      }).catch(function(){});
    };
    var abierta=function(s){
      var hasta=s.hasta || (s.endTime && (s.endTime.toDate ? s.endTime.toDate().getTime() : new Date(s.endTime).getTime())) || Date.now();
      // 5-oct · el anillo: cuántos han fichado de los de tu escuadrón (se llena en directo)
      mando.innerHTML='<div class="ll-viva"><div class="ll-aro"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="ll-aro-p" cx="60" cy="60" r="50"/><circle class="ll-aro-f" cx="60" cy="60" r="50"/></svg>'
        +'<div class="ll-aro-c"><b id="ses-ll-n">0</b><span>de <i id="ses-ll-de">'+totalLlamada(0)+'</i></span></div></div>'
        +'<span class="ll-punto"></span> <span id="ses-ll-pal">a bordo</span>'
        +'<span class="ll-cuenta" id="ses-ll-cuenta"></span>'+(PRES?'':'<button type="button" class="btn small" id="ses-ll-cerrar">Cerrar la llamada</button>')+'</div>';
      if(!PRES) mando.querySelector('#ses-ll-cerrar').onclick=function(){ M.cerrarLlamada(s.id).then(function(){ if(reloj){ clearInterval(reloj); reloj=null; } caja.innerHTML=''; if(globo) globo.gente([]); cerrada(); }); };
      pintaGente(s.id);
      if(reloj) clearInterval(reloj);
      reloj=setInterval(function(){
        var seg=Math.round((hasta-Date.now())/1000), c=el.querySelector('#ses-ll-cuenta');
        if(seg<=0){ clearInterval(reloj); reloj=null; cerrada(); return; }
        if(c) c.textContent='quedan '+Math.floor(seg/60)+':'+(seg%60<10?'0':'')+(seg%60);
        if(seg%4===0) pintaGente(s.id);
      },1000);
    };
    /*
     * 🔴 16-nov · LA VENTANA QUE SE COMPARTE (Norberto: «en mi panel se ven los estudiantes, pero no en la pantalla para compartir»).
     * La presentación miraba UNA vez, al pintar la diapositiva, si había llamada abierta: la que se toca después desde el mando no
     * le llegaba nunca (se quedaba con «Esperando al primero…» y, encima, con los botones de tocarla). Ahora escucha en directo la
     * llamada de su Comandante (la misma cuenta que el mando) y solo la enseña: el anillo, la cuenta atrás, las caras y el globo.
     */
    if(PRES&&M.vigilarLlamada&&M.sesion){
      var actual=null, quita=null;
      mando.innerHTML='';
      Promise.resolve(M.sesion()).then(function(yo){
        if(!vivo) return;
        var uid=yo&&yo.uid;
        quita=M.vigilarLlamada(st.per, function(s){
          if(!vivo) return;
          if(s&&(!actual||actual.id!==s.id)){ actual=s; abierta(s); }
          else if(!s&&actual){ actual=null; if(reloj){ clearInterval(reloj); reloj=null; } cerrada(); }
        }, function(x){ return !!uid && x.teacherId===uid; });
      }).catch(function(){});
      return function(){ vivo=false; if(quita) try{ quita(); }catch(e){} if(reloj) clearInterval(reloj); if(globo) globo.fin(); };
    }
    // (15-sep · la SUYA: la de otro Comandante del grupo no se adopta, ni se cierra desde aquí)
    M.llamadaAbierta(st.per, 'mia').then(function(s){ if(!vivo) return; if(s) abierta(s); else cerrada(); }).catch(cerrada);
    return function(){ vivo=false; if(reloj) clearInterval(reloj); if(globo) globo.fin(); };
  }

  /**
   * ── 2b · EL MENSAJE DE LA SEMANA, COMO LA APERTURA DE UNA SAGA. Norberto, con la sesión ya dentro de su
   * Genially: «falta añadir justo antes del vídeo el mensaje del foro… con música épica detrás y un
   * efecto rollo Star Wars, como las intros de las pelis». Es el mismo mensaje que el docente copia
   * para el foro (la tira de arriba), sin enlaces —en una proyección no se pulsan— ni la marca del
   * grupo. La música es la épica de la miniserie de STARGATE (nuestra), 80 s: suena al llegar y se
   * apaga sola al pasar de diapositiva. Con «menos movimiento» en el sistema, el texto sale quieto.
   */
  /**
   * 🔴 20-sep (tarde) · UN DATO, UN SITIO. Esto era una copia de `SG.foroParrafos` con dos arreglos propios (fuera
   * los enlaces, fuera el «(Clase 10)»), así que cualquier cambio en la forma del mensaje había que hacerlo dos
   * veces. Ahora se usa la de la casa, que además devuelve el comunicado EN BLOQUES: lo que pasa, las órdenes de
   * la semana y la firma. `proyectar` es lo que antes hacía esta copia.
   */
  function foroBloques(t){
    return (window.SG && SG.foroParrafos) ? SG.foroParrafos(t, { proyectar: 1 }) : [];
  }
  /**
   * 18-sep · Norberto: «¿es posible poner automáticamente el nombre del Comandante en vez de "— Capitán"?».
   * Lo mismo que ya hace la Nave (`recluta.js → msgHtml`): si su nombre ya empieza por «Comandante», no se repite.
   */
  function conComandante(txt){ return window.SG.firmaComandante(txt, elComandante()); }
  function diaForo(s){
    // 24-sep · al pie, «A bordo esta semana» (bienvenidas y Contramaestres), solo en la sesión de la semana en curso
    var abordo=Number(s.sem)===Number(st.semHoy)&&window.SG.foroAbordo?window.SG.foroAbordo((st.d||{}).reclutas, elComandante()):'';
    var ps=foroBloques(conComandante(window.SG.foroConAbordo(s.foro, abordo))); if(!ps.length) return null;
    var pl=Number(s.tema_n)?planeta(s.tema_n):null, titulo=(pl?pl[1]:s.tema)||'';   // (24-sep · planeta(0) daba Fôrge en la semana 15)
    /**
     * 17-sep · Norberto: «el mensaje de bienvenida no me convence: no tiene efecto Star Wars 3D. Usa el logo de STARGATE en
     * vez de simular Star Wars». Ahora es la TRANSMISIÓN de la semana: el portal, el logo que se enciende en el centro y
     * sube, y el mensaje en un panel que se lee sin perseguirlo.
     */
    return {k:'foro', rot:'El mensaje', html:
      '<div class="dia foro-crawl fc-v2"><div class="fc-fondo" aria-hidden="true"></div><canvas class="fc-cielo" aria-hidden="true"></canvas>'
      +'<div class="fc-logo" aria-hidden="true"><span class="fc-marca">◈ STARGATE</span><span class="fc-lema">La Bitácora Estelar · Semana '+s.sem+'</span></div>'
      +'<div class="fc-marco"><div class="fc-texto">'
      +(titulo?'<h2 class="fc-tit">'+esc(titulo)+'</h2>':'')
      +ps.filter(function(b){ return b.t!=='firma'; }).map(function(b){
        if(b.t==='h') return '<h3 class="fc-h">'+esc(b.x)+'</h3>';
        if(b.t==='ul') return '<ul class="fc-ordenes">'+b.items.map(function(i){ return '<li>'+esc(i)+'</li>'; }).join('')+'</ul>';
        return '<p>'+esc(b.x)+'</p>'; }).join('')
      /**
       * 🔴 20-sep · LA FIRMA DEL COMANDANTE, EN GRANDE. Norberto: «añade el mensaje del comandante de esa semana de
       * forma muy visual, con avatar de docente, sello, etc.». El avatar lo pone `montarForo` cuando quien proyecta es
       * el docente (es SU ficha); el sello es el emblema de su escuadrón, que sí viaja en el tablero.
       */
      +'</div></div>'
      +firmaForo()
      +'<button type="button" class="fc-son" title="La música">Música: sí</button></div>', montar: montarForo};
  }
  /**
   * Quién firma la transmisión. 🔴 23-sep · con el rótulo común (SG.rotulo): su comandante recortado a la izquierda, su
   * título y su escuadrón debajo, y el emblema UNA vez (antes salía dos: de avatar y de sello). El retrato sale del grupo
   * (`avatares[nombre]`), así lo ve también el recluta que sigue la sesión; si aún no está ahí y proyecta el propio
   * docente, `montarForo` lo pide a su ficha.
   */
  function firmaForo(){
    var quien=elComandante(), escs=(st.d&&st.d.escuadrones)||[];
    var mio=escs.filter(function(e){ return e.comandante===quien; })[0]||null;
    if(!quien) return '';
    return window.SG.rotulo({ nombre:quien, avatar:window.SG.claveComandante(st.d, quien), escuadron:(mio&&mio.nombre)||'',
      emblema:(mio&&mio.emblema)||'', grupo:st.nombre||'', clase:'grande', cita:((st.d&&st.d.citas)||{})[quien]||'' });
  }
  /**
   * 🔴 23-sep · EL RETRATO DEL COMANDANTE, AL VUELO. Sale del grupo (`avatares[nombre]`), que es lo que ve también el
   * recluta que sigue la sesión. Si el grupo aún no lo tiene y proyecta el propio docente, se lee su ficha (solo él
   * puede), se cambia en el rótulo y en la tarjeta de «Quiénes somos», y se deja guardado en el grupo para su alumnado.
   * Antes, sin esto y sin comandante elegido, el rótulo enseñaba al Capitán: el personaje, no el docente.
   */
  function retratoAlVuelo(el){
    var imgs=el.querySelectorAll('.rotulo .rt-av, [data-retrato], [data-pose]'), quien=elComandante();
    if(!imgs.length||!quien) return;
    var poner=function(k){
      Array.prototype.forEach.call(imgs, function(i){
        var pose=i.getAttribute('data-pose'), u=pose?window.SG.comandanteCuerpo(k, pose):window.SG.avatarComandante(k);
        if(pose) i.setAttribute('data-hd', window.SG.comandanteHd(k));
        if(i.getAttribute('src')!==u) i.src=u; }); };
    // las diapositivas se pintan todas al empezar: si otra ya lo trajo, esta se pone al día al montarse
    var ya=window.SG.claveComandante(st.d, quien); if(ya){ poner(ya); return; }
    if(st.alumno||!(window.SG&&SG.MOTOR&&SG.MOTOR.miFichaDocente)) return;
    SG.MOTOR.miFichaDocente().then(function(f){
      if(!f||!f.avatar) return;
      poner(f.avatar);
      if(st.d){ st.d.avatares=Object.assign({}, st.d.avatares||{}); st.d.avatares[quien]=f.avatar; }
      if(SG.MOTOR.avatarEnGrupo&&st.per) SG.MOTOR.avatarEnGrupo(st.per, quien, f.avatar).catch(function(){});
    }).catch(function(){});
  }
  function cielo(cv){
    if(!cv||!cv.getContext) return;
    var r=cv.getBoundingClientRect(), dpr=Math.min(2, window.devicePixelRatio||1), c=cv.getContext('2d');
    cv.width=Math.max(1,Math.round(r.width*dpr)); cv.height=Math.max(1,Math.round(r.height*dpr)); if(!c) return;
    for(var i=0, n=Math.round(r.width*r.height/2400); i<n; i++){
      c.fillStyle='rgba(255,255,255,'+(Math.random()*.75+.2).toFixed(2)+')';
      c.beginPath(); c.arc(Math.random()*cv.width, Math.random()*cv.height, (Math.random()<.07?1.7:.85)*dpr, 0, 6.2832); c.fill();
    }
  }
  var MUSICA='assets/audio/crawl_epica.mp3';
  function montarForo(el){
    var dia=el.querySelector('.foro-crawl'); if(!dia) return null;
    var timers=[], audio=null, btn=dia.querySelector('.fc-son'), vivo=true;
    var quieto=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
    retratoAlVuelo(dia);
    var medir=function(){ cielo(dia.querySelector('.fc-cielo')); };
    medir(); window.addEventListener('resize', medir);
    var volumen=function(hasta, ms, fin){
      if(!audio) return; var desde=audio.volume, t0=Date.now();
      var iv=setInterval(function(){ var k=Math.min(1,(Date.now()-t0)/ms);
        try{ audio.volume=Math.max(0,Math.min(1,desde+(hasta-desde)*k)); }catch(e){}
        if(k>=1){ clearInterval(iv); if(fin) fin(); } }, 50);
    };
    var sonar=function(){
      if(!vivo||audio) return;
      audio=new Audio(MUSICA+(window.SG_IMGV||'')); audio.volume=0;
      var pr=audio.play();
      if(pr&&pr.then) pr.then(function(){ volumen(.85, 1200); btn.textContent='Música: sí'; })
        .catch(function(){ audio=null; btn.textContent='Poner la música'; btn.classList.add('pide'); });
      else volumen(.85, 1200);
    };
    btn.onclick=function(ev){
      ev.stopPropagation();
      if(!audio){ btn.classList.remove('pide'); return sonar(); }
      audio.muted=!audio.muted; btn.textContent=audio.muted?'Música: no':'Música: sí';
    };
    if(quieto){ dia.classList.add('quieto'); sonar(); }
    else {
      timers.push(setTimeout(function(){ dia.classList.add('f1'); sonar(); }, 60));   // el portal y el logo que se enciende, con la música
      timers.push(setTimeout(function(){ dia.classList.add('f2'); }, 3600));          // el logo sube a su sitio
      timers.push(setTimeout(function(){ dia.classList.add('f3'); }, 4500));          // y aparece el mensaje
    }
    return function(){
      vivo=false; timers.forEach(clearTimeout); window.removeEventListener('resize', medir);
      if(audio){ var a=audio; volumen(0, 700, function(){ try{ a.pause(); }catch(e){} }); }
    };
  }

  // ── 4 · las misiones de la semana pasada, y quién las ha superado
  function diaAnteriores(s){
    var lista=semanas(), prev=null;
    for(var k=s.sem-1;k>=1;k--){ var w=lista[k-1]; if(w&&(w.lanza||[]).length){ prev=w; break; } }
    var gente=miGente(); if(!prev||!gente.length) return null;
    var filas=prev.lanza.map(function(txt){
      var id=idDeReto(txt); return { txt:txt, id:id, ins:insigniaDe(id),
        hechos:gente.filter(function(p){ return (p.hechos||[]).indexOf(id)>=0; }) }; }).filter(function(f){ return f.id; });
    if(!filas.length || !filas.some(function(f){ return f.hechos.length; })) return null;
    /**
     * 2-oct · «¿OS ACORDÁIS?» La apertura no tiene otra diapositiva de repaso, y esta ya trae lo de la semana anterior:
     * las misiones llegan empañadas y la clase intenta recordarlas antes de verlas (práctica de recuperación). Se
     * descubren pulsando, con → o con R; y entonces, quién las ha superado.
     */
    return {k:'anteriores', rot:'Misiones de la semana '+prev.sem, frag:1, html:
      '<div class="dia anteriores"><div class="kicker"><img class=ico src=assets/img/iconos/p/llave.png alt> Las misiones de la semana '+prev.sem+'</div><h2>¿Quién las ha superado?</h2>'
      +empanadoRev('<div class="ant-lista">'+filas.map(function(f,i){
        return '<div class="ant-f" style="--i:'+i+'">'
          +(f.ins?'<img class="ant-ins" src="assets/img/insignias/'+esc(f.ins)+'.webp" alt="">':'<span class="ant-ins vacia"><img class=ico src=assets/img/iconos/p/llave.png alt></span>')
          +'<div class="ant-txt"><div class="ant-cab"><span class="ant-et">'+etiquetaReto(f.txt)+'</span><b>«'+esc(tituloReto(f.txt))+'»</b>'
          +botonReto(f.id)+'<span class="ant-n"><b>'+f.hechos.length+'</b> de '+gente.length+'</span></div>'
          +(f.hechos.length?caras(f.hechos, 12, null, function(p){ return ' data-ficha="'+esc(p.fid||p.ficha||'')+'" data-reto="'+esc(f.id)+'"'; })
                          :'<p class="sub">¿Quién será el primero?</p>')+'</div></div>';
      }).join('')+'</div>', '¿Os acordáis de '+(filas.length===1?'la misión':'las misiones')+' de la semana '+prev.sem+'?')+'</div>', montar: montarEvidencias};
  }
  /**
   * 15-sep · SUS ENTREGAS, A UN CLIC. Norberto: «en los estudiantes que han completado los retos
   * anteriores, si han añadido un enlace, coloca un icono debajo de su avatar que apunte al enlace.
   * Así podemos ver uno en directo». Los enlaces viven en `mission_deliveries` y el docente del grupo
   * los puede leer (es la misma consulta que «Mi gente»): una lectura por grupo, guardada mientras dure
   * la sesión. Solo enlaces web de verdad, y en otra pestaña.
   */
  var EVIDS=null;
  function enlaceDe(u){
    u=String(u||'').trim(); if(!u) return '';
    if(!/^https?:\/\//i.test(u)) u='https://'+u;
    return /^https?:\/\/[\w-]+(\.[\w-]+)+(\/\S*)?$/i.test(u)?u:'';
  }
  function montarEvidencias(el){
    var vivo=true, M=window.SG&&window.SG.MOTOR, per=st.per;
    /**
     * 🔴 17-sep · Y SU REFLEXIÓN, A UN CLIC. Norberto: «cuando una tarea tiene reflexión en vez de enlace, si hago clic,
     * ¿puedo leer la reflexión? Debería». Los retos que se responden en el propio reto (A1, L2, L3, L6…) no tienen
     * enlace: debajo de la cara, «✍️ Leer», que la abre en grande para leerla en clase.
     */
    var pinta=function(mapa){
      if(!vivo) return;
      var rfs=(REFLEX&&REFLEX.per===per)?REFLEX.lista:[];
      Array.prototype.forEach.call(el.querySelectorAll('figure[data-ficha][data-reto]'),function(fg){
        var fid=fg.getAttribute('data-ficha'), reto=fg.getAttribute('data-reto'), caja=fg.querySelector('.ev-vers');
        var hueco=function(){ if(!caja){ fg.insertAdjacentHTML('beforeend','<span class="ev-vers"></span>'); caja=fg.querySelector('.ev-vers'); } return caja; };
        if(mapa&&!fg.querySelector('a.ev-ver')){
          var us=String(((mapa||{})[fid]||{})[reto]||'').trim().split(/\s+/).map(enlaceDe).filter(Boolean);
          if(us.length) hueco().insertAdjacentHTML('afterbegin', us.map(function(u,k){
            return '<a class="ev-ver" href="'+esc(u)+'" target="_blank" rel="noopener noreferrer" title="Ver lo que entregó"><img class=ico src=assets/img/iconos/p/enlace.png alt> '+(k?'Ver 2':'Ver')+'</a>'; }).join(''));
        }
        if(!fg.querySelector('.ev-leer')){
          var rf=rfs.filter(function(x){ return x.fichaId===fid && x.reto===reto; })[0];
          if(rf) hueco().insertAdjacentHTML('beforeend','<button type="button" class="ev-ver ev-leer" data-leer="'+esc(rf.id)+'" title="Leer su reflexión"><img class=ico src=assets/img/iconos/p/editar.png alt> Leer</button>');
        }
      });
    };
    if(REFLEX&&REFLEX.per===per) pinta(null);
    else precargarReflexiones().then(function(){ pinta(EVIDS&&EVIDS.per===per?EVIDS.mapa:null); });
    if(EVIDS&&EVIDS.per===per){ pinta(EVIDS.mapa); return function(){ vivo=false; }; }
    if(!M||!M.getDocs||!per) return null;
    M.getDocs(M.query(M.collection(M.db,'mission_deliveries'), M.where('projectId','==',per))).then(function(r){
      var mapa={};
      r.docs.forEach(function(d){ var x=d.data(), k=x.stargateReto||String(x.missionId||'').split('__').pop();
        if(x.studentProfileId&&x.enlace) (mapa[x.studentProfileId]=mapa[x.studentProfileId]||{})[k]=x.enlace; });
      EVIDS={per:per, mapa:mapa}; pinta(mapa);
    }).catch(function(){});
    return function(){ vivo=false; };
  }

  /**
   * 15-sep (noche) · «LO QUE DIJISTEIS». Norberto: «más adelante, dos semanas después, en la presentación de clase
   * podrían aparecer las respuestas, priorizando siempre las del escuadrón del profesor activo y si no, las del resto
   * de escuadrones». Los retos que se responden en el propio reto (SG_REFLEXION) y que se lanzaron hace DOS semanas: una
   * diapositiva por reto con hasta cuatro respuestas, primero las de la gente de quien da la clase. «Ocultar» quita una
   * (se recuerda en este navegador) y sale otra. Se leen al arrancar (una consulta por grupo), así la diapositiva sale
   * o no sale desde el principio; el orden cambia cada día, pero no al pasar de diapositiva.
   */
  var REFLEX=null;
  function precargarReflexiones(){
    var M=window.SG&&window.SG.MOTOR, per=st.per;
    if(!M||!M.reflexionesDe||!per) return Promise.resolve();
    return M.reflexionesDe(per).then(function(l){ REFLEX={per:per, lista:l||[]}; }, function(){ REFLEX={per:per, lista:[]}; });
  }
  /**
   * 16-sep · LAS VOTACIONES DEL AULA, para proyectarlas. La abierta se enseña para que voten desde su Nave ahí mismo
   * (sin resultados: verlos antes de tiempo arrastra el voto), y la que se resuelve esta semana, con su ganadora.
   */
  var VOTOS=null;
  function precargarVotaciones(){
    var M=window.SG&&window.SG.MOTOR, per=st.per;
    if(!M||!M.votaciones||!per) return Promise.resolve();
    return M.votaciones(per).then(function(l){ VOTOS={per:per, lista:l||[]}; }, function(){ VOTOS={per:per, lista:[]}; });
  }
  function votosDeOpcion(v,o){
    var pag=Number(v.costPerVote||0)?Math.round(Number(o.totalCoinsInvested||0)/Number(v.costPerVote)):0;
    return Number(o.totalFreeVotes||0)+pag;
  }
  function diaVotacion(s){
    if(!VOTOS||VOTOS.per!==st.per||!VOTOS.lista.length) return null;
    var mias=VOTOS.lista.filter(function(v){ return !v.eligibleFactionId || !st.miNombre || nombreDeFaccion(v.eligibleFactionId)===st.miNombre; });
    /**
     * 🔴 16-sep · CADA VOTACIÓN, EN SU SEMANA. Revisando la sesión semana a semana, una votación ya resuelta salía en
     * TODAS las semanas siguientes («Habéis decidido»… en la 12, de algo que se decidió en la 5), y una abierta hoy
     * salía también al proyectar semanas pasadas. Ahora: la abierta, desde la semana en que se publicó hasta la que se
     * resuelve; la resuelta, solo en la semana en que se resuelve. Sin semanas apuntadas (una vieja), la de esta semana.
     */
    var sem=Number(s.sem), orden=function(a,b){ return Number(b.cerrada||b.creado||0)-Number(a.cerrada||a.creado||0); };
    var semResuelve=function(v){ return Number(v.stargateResuelve)||(Number(v.stargateSemana)?Number(v.stargateSemana)+1:0); };
    var abierta=mias.filter(function(v){
      if(!v.isActive) return false;
      var desde=Number(v.stargateSemana)||0, hasta=semResuelve(v)||99;
      return desde||semResuelve(v) ? (sem>=desde && sem<=hasta) : sem===Number(st.semHoy);
    }).sort(orden)[0]||null;
    var resuelta=mias.filter(function(v){
      if(v.isActive) return false;
      var r=semResuelve(v);
      return r ? r===sem : (sem===Number(st.semHoy) && Date.now()-Number(v.cerrada||0) < 8*864e5);
    }).sort(orden)[0]||null;
    if(!abierta&&!resuelta) return null;
    var pintaResuelta=function(v){
      var total=(v.options||[]).reduce(function(n,o){ return n+votosDeOpcion(v,o); },0);
      var ord=(v.options||[]).slice().sort(function(a,b){ return votosDeOpcion(v,b)-votosDeOpcion(v,a); });
      return '<div class="vt-res"><h3>'+esc(v.title)+'</h3><ol class="vt-lista">'+ord.map(function(o,i){
        var n=votosDeOpcion(v,o), pct=total?Math.round(n*100/total):0;
        return '<li style="--i:'+i+'"'+(i===0?' class="gana"':'')+'><span class="vt-t">'+(i===0?'<img class=ico src=assets/img/iconos/p/rankings.png alt> ':'')+esc(o.title)+'</span>'
          +'<span class="vt-b"><i style="width:'+pct+'%"></i></span><span class="vt-n">'+n+'</span></li>'; }).join('')
        +'</ol><p class="ses-sub">'+total+(total===1?' voto':' votos')+' de la tripulación</p></div>';
    };
    return {k:'votacion', rot:'La votación', html:
      '<div class="dia votacion"><div class="kicker"><img class=ico src=assets/img/iconos/p/voto.png alt> La voz de la tripulación</div>'
      +(resuelta?'<h2>Habéis decidido</h2>'+pintaResuelta(resuelta)
                :'<h2>'+esc(abierta.title)+'</h2>')
      +(abierta?'<div class="vt-abierta"><div class="eyebrow amber">'+(resuelta?'Y ahora, la siguiente':'Votad desde vuestra Nave')+'</div>'
         +(resuelta?'<h3>'+esc(abierta.title)+'</h3>':'')
         +(st.alumno
            ? '<div class="vt-ops vt-ops-al">'+(abierta.options||[]).map(function(o){ return '<button type="button" class="btn" data-ses-voto="'+esc(o.id)+'" data-ses-vev="'+esc(abierta.id)+'">'+esc(o.title)+'</button>'; }).join('')+'</div><p class="ses-err" id="ses-voto-msg"></p>'
            : '<ul class="vt-ops">'+(abierta.options||[]).map(function(o){ return '<li>'+esc(o.title)+'</li>'; }).join('')+'</ul>')
         +'<p class="ses-sub">Entrad en vuestra Nave y votad: se resuelve'+(abierta.stargateResuelve?' en la semana '+abierta.stargateResuelve:' la semana que viene')
         +(Number(abierta.costPerVote||0)?'. Y quien lo tenga claro puede comprar un voto extra por '+abierta.costPerVote+' ◈':'')+'.</p></div>':'')
      +'</div>'};
  }
  document.addEventListener('click', function(ev){
    var b=ev.target&&ev.target.closest&&ev.target.closest('[data-ses-voto]'); if(!b||!st.alumno) return;
    var M=window.SG&&window.SG.MOTOR, msg=document.getElementById('ses-voto-msg'); if(!M||!M.votar) return;
    Array.prototype.forEach.call(document.querySelectorAll('[data-ses-voto]'), function(x){ x.disabled=true; });
    M.votar(st.per, b.getAttribute('data-ses-vev'), b.getAttribute('data-ses-voto'), 'free').then(function(){
      b.classList.add('primary'); if(msg) msg.textContent='Voto contado. Gracias.';
      if(SEG.voto && SEG.voto.id===b.getAttribute('data-ses-vev')){ SEG.yaVote=true; setTimeout(pintarSeguir, 900); }
    }, function(e){
      Array.prototype.forEach.call(document.querySelectorAll('[data-ses-voto]'), function(x){ x.disabled=false; });
      var m=String((e&&e.message)||e);
      if(msg) msg.textContent=/NO_FREE_VOTES_LEFT/.test(m)?'Ya has votado.':/FACTION_NOT_ELIGIBLE/.test(m)?'Esta votación es de otro escuadrón.':'No se ha podido votar: '+m;
    });
  });
  function nombreDeFaccion(id){
    var e=(((st.d||{}).escuadrones)||[]).filter(function(x){ return x.id===id; })[0];
    return e?String(e.comandante||''):'';
  }
  function ocultasRF(){ try{ return JSON.parse(localStorage.getItem('sgRefOcultas_'+st.per)||'{}')||{}; }catch(e){ return {}; } }
  function hashRF(t){ var h=0; t=String(t||''); for(var i=0;i<t.length;i++){ h=(h*31+t.charCodeAt(i))|0; } return h; }
  function diasReflexion(s){
    var RF=window.SG_REFLEXION||{};
    if(!REFLEX||REFLEX.per!==st.per||!REFLEX.lista.length) return [];
    var w=semanas()[s.sem-3];   // la semana de hace dos (la lista empieza en la 1)
    if(!w||!(w.lanza||[]).length) return [];
    var ocultas=ocultasRF(), dia=new Date().toISOString().slice(0,10), mios={};
    miGente().forEach(function(p){ mios[p.fid||p.ficha||'']=true; });
    var orden=function(a){ return a.slice().sort(function(x,y){ return hashRF(x.id+dia)-hashRF(y.id+dia); }); };
    return w.lanza.map(function(txt){ return {txt:txt, id:idDeReto(txt)}; }).filter(function(r){ return r.id&&RF[r.id]; }).map(function(r){
      var todas=REFLEX.lista.filter(function(x){ return x.reto===r.id && !ocultas[x.id] && quienEs(x.fichaId); });
      if(!todas.length) return null;
      var elegidas=orden(todas.filter(function(x){ return mios[x.fichaId]; })).concat(orden(todas.filter(function(x){ return !mios[x.fichaId]; }))).slice(0,4);
      return {k:'reflexion', rot:'Lo que dijisteis', html:
        '<div class="dia reflex"><div class="kicker"><img class=ico src=assets/img/iconos/p/mensaje.png alt> Lo que dijisteis · '+etiquetaReto(r.txt)+' «'+esc(tituloReto(r.txt))+'»</div>'
        +'<h2>'+esc(RF[r.id].titulo||'Lo que dijisteis')+' '+botonReto(r.id)+'</h2>'
        +'<div class="rfx-lista n'+elegidas.length+'">'+elegidas.map(function(x,i){
          var p=quienEs(x.fichaId), t=String(x.texto||''), corto=t.length>380?t.slice(0,370).replace(/\s+\S*$/,'')+'…':t;
          var u=enlaceDe(String(x.enlace||'').split(/\s+/)[0]);
          return '<figure class="rfx" style="--i:'+i+'">'
            +'<button type="button" class="rfx-ocultar" data-rfocultar="'+esc(x.id)+'" title="No enseñar esta respuesta">Ocultar</button>'
            +'<div class="rfx-quien">'+cara(p)+'<b>'+esc(p.alias)+'</b></div>'
            +'<blockquote>'+esc(corto)+'</blockquote>'
            // 6-oct · tarjetas iguales (norma de diseño de GamificaPro): el texto, recortado; «Leer más…» abre su reflexión entera
            +'<div class="rfx-pie">'+(t.length>220?'<button type="button" class="ev-ver ev-leer" data-leer="'+esc(x.id)+'">Leer más…</button>':'')
            +(u?'<a class="ev-ver" href="'+esc(u)+'" target="_blank" rel="noopener noreferrer"><img class=ico src=assets/img/iconos/p/enlace.png alt> Ver lo que hizo</a>':'')+'</div>'
            +'</figure>'; }).join('')+'</div>'
        +(todas.length>elegidas.length?'<p class="sub rfx-mas">y '+(todas.length-elegidas.length)+' más en la Nave, en el propio reto</p>':'')
        +'</div>'};
    }).filter(Boolean);
  }
  root.addEventListener('click',function(e){
    var b=e.target&&e.target.closest&&e.target.closest('[data-rfocultar]'); if(!b) return;
    e.stopPropagation();
    var o=ocultasRF(); o[b.getAttribute('data-rfocultar')]=1;
    try{ localStorage.setItem('sgRefOcultas_'+st.per, JSON.stringify(o)); }catch(x){}
    pintar();
  });

  /** 17-sep · la reflexión de alguien, en grande (desde «✍️ Leer» debajo de su cara). Se cierra como su ficha. */
  function abrirReflexion(rf){
    var mazo=root.querySelector('#mazo'); if(!mazo||!rf) return;
    cerrarFicha();
    var RF=window.SG_REFLEXION||{}, d=RF[rf.reto]||{}, p=quienEs(rf.fichaId)||{};
    var cat=(RET[st.tipo==='PUA'?'PUA':'REGULAR']||RET.REGULAR||[]), r=cat.filter(function(x){ return x[0]===rf.reto; })[0];
    var av={src:''}; try{ av=SG.avatarSrc(p.avatar,p.alias,p.xp,st.tipo)||av; }catch(e){}
    var u=enlaceDe(rf.enlace);
    mazo.insertAdjacentHTML('beforeend','<div class="ses-ficha" role="dialog" aria-label="La reflexión de '+esc(p.alias||'')+'"><div class="ses-ficha-fondo"></div>'
      +'<div class="fr-caja fr-reflexion"><button type="button" class="ses-ficha-x" aria-label="Cerrar">×</button>'
      +'<div class="fr-cab">'+(av.src?'<img class="fr-av" src="'+esc(av.src)+'" alt="">':'')
      +'<div><div class="eyebrow amber"><img class=ico src=assets/img/iconos/p/editar.png alt> '+(r?etiquetaReto(r[1])+' «'+esc(tituloReto(r[1]))+'»':esc(rf.reto))+'</div><h3>'+esc(p.alias||'Un recluta')+'</h3>'
      +(d.pide?'<p class="fr-pide">'+esc(d.pide)+'</p>':'')+'</div></div>'
      +'<p class="fr-rf">'+esc(rf.texto||'')+'</p>'
      +(u?'<p><a class="ev-ver" href="'+esc(u)+'" target="_blank" rel="noopener noreferrer"><img class=ico src=assets/img/iconos/p/enlace.png alt> Ver lo que entregó</a></p>':'')
      +'</div></div>');
    var o=mazo.querySelector('.ses-ficha');
    o.querySelector('.ses-ficha-fondo').onclick=cerrarFicha; o.querySelector('.ses-ficha-x').onclick=cerrarFicha;
  }
  /**
   * 🔴 29-nov · «VER EL RETO», EN TODAS PARTES. Norberto: «añade botón para poder ver el reto al que hace referencia, si no, voy
   * perdido (aplica a todo)». Donde una diapositiva nombra un reto («¿Quién las ha superado?», «Lo que dijisteis», «Manos a la
   * obra»), un botón abre su enunciado en grande: insignia, qué hay que hacer (SG_AYUDA_RETOS, lo mismo que ve el recluta en su
   * Nave), lo que da y su ejemplo. Se cierra como la ficha.
   */
  function botonReto(id, txt){ return id?'<button type="button" class="ver-reto" data-ver-reto="'+esc(id)+'"><img class=ico src=assets/img/iconos/p/diana.png alt> '+(txt||'Ver el reto')+'</button>':''; }
  function abrirReto(id){
    var mazo=root.querySelector('#mazo'); if(!mazo||!id) return;
    cerrarFicha();
    var cat=(RET[st.tipo==='PUA'?'PUA':'REGULAR']||RET.REGULAR||[]), r=cat.filter(function(x){ return x[0]===id; })[0]||(RET.REGULAR||[]).filter(function(x){ return x[0]===id; })[0];
    var txt=r?r[1]:id, ins=insigniaDe(id), b=ins?badge(ins):null, pide=AYU[id]||'', pr=premioDe(id), xp=Number(pr[1])||0;
    var ej=(window.SG_EJEMPLOS||{})[id];
    mazo.insertAdjacentHTML('beforeend','<div class="ses-ficha" role="dialog" aria-label="El reto '+esc(tituloReto(txt))+'"><div class="ses-ficha-fondo"></div>'
      +'<div class="fr-caja fr-reto"><button type="button" class="ses-ficha-x" aria-label="Cerrar">×</button>'
      +'<div class="fr-cab">'+(ins?'<img class="fr-av fr-ins-g" src="assets/img/insignias/'+esc(ins)+'.webp" alt="">':'')
      +'<div><div class="eyebrow amber"><img class=ico src=assets/img/iconos/p/diana.png alt> '+etiquetaReto(txt)+(xp?' · '+xp+' xp':'')+(b&&b.nombre?' · insignia «'+esc(b.nombre)+'»':'')+'</div>'
      +'<h3>«'+esc(tituloReto(txt))+'»</h3></div></div>'
      +(pide?'<div class="pide"><div class="et">Qué hay que hacer</div><p>'+esc(pide)+'</p></div>':'<p class="sub">El enunciado completo está en la Nave, en «Retos».</p>')
      +(ej?'<p class="reto-ej"><a class="btn min" href="ejemplo.html?reto='+esc(id)+'" target="_blank" rel="noopener">Ver un ejemplo · '+esc(ej.titulo||'')+' &#8599;</a></p>':'')
      +'</div></div>');
    var o=mazo.querySelector('.ses-ficha');
    o.querySelector('.ses-ficha-fondo').onclick=cerrarFicha; o.querySelector('.ses-ficha-x').onclick=cerrarFicha;
  }
  root.addEventListener('click',function(e){
    var b=e.target&&e.target.closest&&e.target.closest('[data-ver-reto]'); if(!b) return;
    e.stopPropagation(); e.preventDefault();
    abrirReto(b.getAttribute('data-ver-reto'));
  });
  root.addEventListener('click',function(e){
    var b=e.target&&e.target.closest&&e.target.closest('[data-leer]'); if(!b) return;
    e.stopPropagation();
    var rf=((REFLEX&&REFLEX.lista)||[]).filter(function(x){ return x.id===b.getAttribute('data-leer'); })[0];
    if(rf) abrirReflexion(rf);
  });

  // ── 5 · han movido ficha (con su cara)
  function diaMovido(){
    var r=miGente().filter(function(p){ return (p.xp7||0)>0; }).sort(function(a,b){ return (b.xp7||0)-(a.xp7||0); });
    if(!r.length) return null;
    return {k:'movido', rot:'Han movido ficha', html:
      '<div class="dia movido"><div class="kicker"><img class=ico src=assets/img/iconos/p/estrella.png alt> Esta semana</div><h2>Han movido ficha</h2>'
      +caras(r, 18, function(p){ return '<em>+'+(p.xp7||0)+' xp</em>'; })+'</div>'};
  }

  // ── 6 · el ranking semanal, de uno en uno: 3.º, 2.º… y el 1.º
  function diaSemanal(){
    var r=vivos().filter(function(p){ return (p.xp7||0)>0; }).sort(function(a,b){ return (b.xp7||0)-(a.xp7||0); }).slice(0,3);
    if(r.length<2) return null;
    var n=r.length, sitio=function(p,pos){
      var f=n-pos+1;   // se destapa primero el último del podio
      return '<div class="podio-p p'+pos+' fr" data-f="'+f+'">'+cara(p,'grande')
        +'<b class="podio-al">'+(pos===1?'<img class=ico src=assets/img/iconos/p/corona.png alt> ':'')+esc(p.alias)+'</b><span class="podio-xp">+'+(p.xp7||0)+' xp</span>'
        +'<div class="podio-escalon"><span>'+pos+'</span></div></div>';
    };
    var orden=n===3?[[r[1],2],[r[0],1],[r[2],3]]:[[r[1],2],[r[0],1]];
    return {k:'semanal', rot:'Ranking semanal', frag:n, html:
      '<div class="dia semanal"><div class="kicker"><img class=ico src=assets/img/iconos/p/medalla.png alt> El ranking de la semana</div><h2>Los que más han sumado</h2>'
      // 2-oct · y se pulsa: cada toque sube a uno (como →); la pista late hasta que sale el 1.º
      +'<div class="podio" data-revelable data-f="'+n+'" role="button" tabindex="0" aria-label="Descubrir el siguiente puesto">'+orden.map(function(x){ return sitio(x[0],x[1]); }).join('')+'</div>'
      +'<p class="rev-sola rev-antes" data-revelable data-f="'+n+'">'+pistaRev('Pulsa para ver quién sube', 'medalla')+'</p></div>'};
  }

  // ── 7 · el ranking total: los cinco de arriba
  function diaTop(){
    var r=vivos().slice().sort(function(a,b){ return (b.xp||0)-(a.xp||0); }).slice(0,5);
    if(r.length<3) return null;
    var max=r[0].xp||1;
    return {k:'top', rot:'Top 5', html:
      '<div class="dia top"><div class="kicker"><img class=ico src=assets/img/iconos/p/rankings.png alt> El ranking de la tripulación</div><h2>Los cinco de arriba</h2>'
      +'<ol class="top5">'+r.map(function(p,i){
        return '<li style="--i:'+i+'"><span class="top-pos">'+(i+1)+'</span>'+cara(p)
          +'<span class="top-al"><b>'+esc(p.alias)+'</b><em>'+esc(p.rango_nombre||('Nivel '+(p.nivel||1)))+'</em></span>'
          +'<span class="top-bar"><i style="width:'+Math.round((p.xp||0)*100/max)+'%"></i></span><span class="top-xp">'+(p.xp||0)+' xp</span></li>';
      }).join('')+'</ol></div>'};
  }

  // ── 7b · los coleccionistas: reconocer a los que van más avanzados con cromos, héroes e insignias
  // (Norberto: «es importante también dar reconocimiento a los que van más avanzados con los cromos,
  // avatares…»). Cada columna se calla si nadie tiene nada; y abajo, quien tiene algo LEGENDARIO.
  /** 15-sep (noche) · ¿se han presentado ya los logros de a bordo en la semana que se proyecta? (capítulo c9) */
  function logrosPresentados(sem){
    var t=st.tipo==='PUA'?'PUA':'REGULAR', ab=(st.d&&st.d.capitulosAbiertos)||{};
    var c=(window.SG_CAPITULOS||[]).filter(function(x){ return x.clave==='c9'; })[0]; if(!c) return false;
    var suya=(c.semanas||{})[t]||99, antes=ab.c9===true?1:Number(ab.c9)||0;
    return Number(sem)>=(antes&&antes<suya?antes:suya);
  }
  function diaColeccion(s){
    // 16-sep · en PUA, 12 logros en 4 cubiertas (no hay Zoco ni sorteo)
    var SP=window.SG_SIN_PUA||{hitos:[]}, T=window.SG_A_BORDO||{hitos:[]};
    var AB={hitos: st.tipo==='PUA' ? T.hitos.filter(function(x){ return (SP.hitos||[]).indexOf(x.clave)<0; }) : T.hitos};
    var conLogros=AB.hitos.length&&s&&logrosPresentados(s.sem);
    var nLog=function(p){ var h=p.hitos||{}; return AB.hitos.filter(function(x){ return h[x.clave]; }).length; };
    var R=vivos(), col=function(tit, ico, val, tot){
      var r=R.filter(function(p){ return val(p)>0; }).sort(function(a,b){ return val(b)-val(a); }).slice(0,3);
      if(!r.length) return '';
      return '<div class="col-c"><h3>'+ico+' '+tit+'</h3><ol>'+r.map(function(p,i){
        return '<li style="--i:'+i+'"><span class="col-pos">'+(i+1)+'</span>'+cara(p)+'<b>'+esc(p.alias)+'</b><span class="col-n">'+val(p)+(tot?'<em>/'+tot(p)+'</em>':'')+'</span></li>'; }).join('')+'</ol></div>';
    };
    var c=function(p,k){ return ((p.coleccion||{})[k]||{}); };
    var cols=[col('Álbum de cromos','<img class=ico src=assets/img/iconos/p/estrella.png alt>', function(p){ return c(p,'cromos').tengo||0; }, function(p){ return c(p,'cromos').total||26; }),
              col('Héroes','<img class=ico src=assets/img/iconos/p/escudo.png alt>', function(p){ return c(p,'heroes').tengo||0; }, function(p){ return c(p,'heroes').total||''; }),
              col('Insignias','<img class=ico src=assets/img/iconos/p/medalla.png alt>', function(p){ return p.n||0; }, function(){ return 24; }),
              // 15-sep (noche) · y los logros de a bordo, desde la semana en que NEBULA los presenta
              conLogros?col('Logros de a bordo','<img class=ico src=assets/img/iconos/p/medalla.png alt>', nLog, function(){ return AB.hitos.length; }):''].filter(Boolean);
    var ley=R.filter(function(p){ return (p.leyendas||[]).length; });
    var cm=conLogros?R.filter(function(p){ return (p.cubiertas||{}).todo; }):[];
    if(!cols.length) return null;
    return {k:'coleccion', rot:'Coleccionistas', html:
      '<div class="dia coleccion"><div class="kicker"><img class=ico src=assets/img/iconos/p/estrella.png alt> Los coleccionistas</div><h2>Los que más han reunido</h2>'
      +'<div class="col-grid">'+cols.join('')+'</div>'
      +(ley.length?'<div class="col-ley"><span class="col-ley-t"><img class=ico src=assets/img/iconos/p/corona.png alt> Tienen algo legendario</span>'+ley.slice(0,8).map(function(p){
          return '<span class="col-ley-u">'+cara(p)+'<b>'+esc(p.alias)+'</b><em>'+esc(p.leyendas[0])+(p.leyendas.length>1?' y '+(p.leyendas.length-1)+' más':'')+'</em></span>'; }).join('')+'</div>':'')
      +(cm.length?'<div class="col-ley"><span class="col-ley-t"><img class=ico src=assets/img/iconos/p/estrella.png alt> Contramaestres de la Nave</span>'+cm.slice(0,8).map(function(p){
          return '<span class="col-ley-u">'+cara(p)+'<b>'+esc(p.alias)+'</b><em>los 16 logros de a bordo</em></span>'; }).join('')+'</div>':'')
      +'</div>'};
  }

  /**
   * 16-sep · EL SIMULADOR DE JORAN, proyectado. Norberto: «la semana siguiente mostramos el emulador desbloqueado
   * (aunque algunos ya lo tendrán desbloqueado)». Se enseña desde la semana de su capítulo: quién le ha ganado ya, las
   * mejores marcas y los tres reconocimientos (el más rápido, el más certero y quien más sabe). Sale de lo que ya trae
   * el tablero: cero peticiones nuevas.
   */
  function capituloEn(clave, sem){
    var t=st.tipo==='PUA'?'PUA':'REGULAR', ab=(st.d&&st.d.capitulosAbiertos)||{};
    var c=(window.SG_CAPITULOS||[]).filter(function(x){ return x.clave===clave; })[0]; if(!c) return false;
    var suya=(c.semanas||{})[t]||99, antes=ab[clave]===true?1:Number(ab[clave])||0;
    return Number(sem)>=(antes&&antes<suya?antes:suya);
  }
  /**
   * 🔴 27-sep · LA SALA DE JORAN (sustituye a la batalla de preguntas). Los récords de la clase en cada máquina (las marcas
   * que guarda el servidor, stargateSala → ficha.stargateSala.marcas). Solo sale si alguien ha jugado.
   */
  function diaSimulador(s){
    var SJ=window.SG_SALA_JORAN, BT=window.SG_BATALLA||{};
    if(!SJ || !s || !juegosVisibles() || !capituloEn(BT.capitulo||'c11', s.sem)) return null;
    var R=vivos(), mar=function(p){ return ((p.stargateSala||{}).marcas)||{}; };
    var cols=(SJ.maquinas||[]).map(function(m){
      var top=R.map(function(p){ return {p:p, n:Number(mar(p)[m[0]])||0}; }).filter(function(x){ return x.n>0; }).sort(function(a,b){ return b.n-a.n; }).slice(0,3);
      return {m:m, top:top};
    }).filter(function(c){ return c.top.length; });
    if(!cols.length) return null;
    return {k:'simulador', rot:'La sala de Joran', html:
      '<div class="dia simulador"><div class="kicker"><img class=ico src=assets/img/iconos/p/diana.png alt> La sala de Joran</div><h2>Los récords de la clase</h2>'
      +'<p class="ses-sub">Cinco máquinas arcade y el Simulador de vuelo, en vuestra Nave. La plata de cada una enciende la siguiente.</p>'
      +'<div class="col-grid">'+cols.map(function(c){ return '<div class="col-c"><h3>'+esc(c.m[1])+'</h3><ol>'+c.top.map(function(x,i){
          return '<li style="--i:'+i+'"><span class="col-pos">'+(i+1)+'</span>'+cara(x.p)+'<b>'+esc(x.p.alias)+'</b><span class="col-n">'+x.n.toLocaleString('es-ES')+'</span></li>'; }).join('')+'</ol></div>'; }).join('')
      +'</div></div>'};
  }
  /**
   * 🔴 27-sep · EL ASEDIO (reto asíncrono entre escuadrones). Semana ASEDIO.semana: el lanzamiento; la siguiente, el podio
   * y el salón de héroes y heroínas. En PUA no hay (no queda semana libre). El reto: juegos/asedio/ (?vista=lanza|cierre).
   */
  function diaAsedio(s){
    var A=window.SG_ASEDIO; if(!A || !s || st.tipo==='PUA' || !juegosVisibles()) return null;
    var sem=Number(s.sem), vista=sem===A.semana?'lanza':sem===A.semana+1?'cierre':''; if(!vista) return null;
    var u=A.juego+'index.html?vista='+vista+'&embed=1'+(st.per?'&per='+encodeURIComponent(st.per):'')+(st.alumno?'':'&docente=1')+(lunesDe(A.semana+1)?'&cierra='+window.SGSEMANAS.iso(lunesDe(A.semana+1)):'')+'&v='+A.v;
    return {k:'asedio', sec:'asedio', rot:vista==='lanza'?'El Asedio':'El Asedio: el resultado', html:
      '<div class="dia ruta asedio"><iframe class="ru-juego" src="'+esc(u)+'" title="El Asedio" loading="lazy"></iframe></div>'};
  }
  /**
   * 🔴 27-sep · EN DIRECTO: el juego del final de la clase, DESPUÉS del ticket. El docente lo configura y lo lanza; cada
   * recluta entra en su sala de espera (con el ticket dentro, si esta clase lo tiene) y juega desde el móvil al marcar
   * «Ya he hecho mi ticket». La sala es la de la clase (grupo + semana): nadie escribe código.
   */
  function salaDirecto(s){
    var base=(st.per||'demo')+':'+(s&&s.sem||0), h=0, L='ABCDEFGHJKLMNPQRSTUVWXYZ', c='';
    for(var i=0;i<base.length;i++) h=(h*31+base.charCodeAt(i))>>>0;
    for(var k=0;k<4;k++){ c+=L[h%L.length]; h=Math.floor(h/L.length)+k*7; }
    return c;
  }
  function diaDirecto(s, tk){
    var D=window.SG_DIRECTO; if(!D || !s || !juegosVisibles()) return null;
    var q='?sesion=1&c='+salaDirecto(s)+'&tema='+encodeURIComponent(Math.max(1, temaDe(s)||1))+(st.per?'&per='+encodeURIComponent(st.per):'')
      +(tk?'&ticket='+encodeURIComponent(tk.u)+'&tk='+encodeURIComponent(tk.clave):'');
    return {k:'directo', sec:'directo', t:'ci', rot:'En directo', html:
      '<div class="dia ruta directo"><iframe class="ru-juego" src="'+esc(D.juego+(st.alumno?'alumno.html':'proyector.html')+q+'&v='+D.v)+'" title="En directo" loading="lazy" allow="autoplay; fullscreen; vibrate" allowfullscreen></iframe></div>'};
  }

  // ── 8 · escuadrones, por MEDIA (si fuera por suma ganaría siempre el más numeroso)
  function diaEscuadrones(){
    var por={}; vivos().forEach(function(p){ var e=p.profe||''; if(e) (por[e]=por[e]||[]).push(p.xp||0); });
    var ks=Object.keys(por); if(ks.length<2) return null;
    var E=(st.d&&st.d.escuadrones)||[];
    var filas=ks.map(function(k){ var v=por[k], e=E.filter(function(x){ return x.comandante===k; })[0]||{};
      return { cmd:k, nombre:e.nombre||k, emblema:e.emblema||'', total:v.reduce(function(a,b){return a+b;},0), media:Math.round(v.reduce(function(a,b){return a+b;},0)/v.length), n:v.length }; })
      .sort(function(a,b){ return b.media-a.media; });
    var max=filas[0].media||1, lider=filas[0].cmd;
    // 5-oct · la carrera: salen en orden alfabético y con la barra a cero; al acabar se reordenan (montarCarrera)
    filas=filas.slice().sort(function(a,b){ return String(a.nombre).localeCompare(String(b.nombre),'es'); });
    return {k:'escuadrones', rot:'Escuadrones', montar:montarCarrera, html:
      // 🔴 29-nov · Norberto: «debe ser proporcional al número de estudiantes… si no, es INJUSTO». Ya lo era (la media: la xp de todo
      // el escuadrón entre sus reclutas), pero no se decía: ahora el rótulo, cada fila y el pie lo cuentan.
      '<div class="dia escuadrones"><div class="kicker"><img class=ico src=assets/img/iconos/p/escudo.png alt> Entre escuadrones · xp por recluta</div><h2>¿Qué escuadrón va delante?</h2>'
      +'<div class="esc-lista carrera">'+filas.map(function(f,i){
        return '<div class="esc-f'+(f.cmd===st.miNombre?' mio':'')+'" style="--i:'+i+'" data-media="'+f.media+'"'+(f.cmd===lider?' data-lider':'')+'>'
          +(f.emblema?'<img class="esc-emb" src="'+esc(f.emblema)+'" alt="">':'<span class="esc-emb vacia"><img class=ico src=assets/img/iconos/p/escudo.png alt></span>')
          +'<span class="esc-nom"><b><img class="ico esc-corona" src=assets/img/iconos/p/corona.png alt> '+esc(f.nombre)+'</b><em>Comandante '+esc(String(f.cmd).replace(/^comandante\s+/i,''))+' · '+f.n+' reclutas</em></span>'
          +'<span class="esc-bar"><i style="--w:'+Math.round(f.media*100/max)+'%"></i></span><span class="esc-xp" title="'+f.total.toLocaleString('es-ES')+' xp entre '+f.n+' reclutas"><b data-cuenta="'+f.media+'">0</b> xp<em>por recluta</em></span></div>';
      }).join('')+'</div>'
      +'<p class="esc-pie">Cuenta la <b>media</b>: la xp de todo el escuadrón entre sus reclutas. Un escuadrón no gana por ser más grande, sino porque cada recluta suma.</p></div>'};
  }

  function montarCarrera(el){
    var L=el.querySelector('.esc-lista.carrera'); if(!L) return null;
    var fs=Array.prototype.slice.call(L.children), t1=0, t2=0;
    var ordena=function(){
      var antes=fs.map(function(x){ return x.getBoundingClientRect().top; });
      fs.slice().sort(function(a,b){ return Number(b.getAttribute('data-media'))-Number(a.getAttribute('data-media')); }).forEach(function(x){ L.appendChild(x); });
      if(!reduceMov()) fs.forEach(function(x,i){ var d=antes[i]-x.getBoundingClientRect().top; if(!d) return;
        x.style.transition='none'; x.style.transform='translateY('+d+'px)'; x.getBoundingClientRect(); x.style.transition='transform .8s cubic-bezier(.2,.8,.2,1)'; x.style.transform=''; });
      L.classList.add('acabada');
    };
    if(reduceMov()){ L.classList.add('corre'); contarTodo(L); ordena(); return null; }
    t1=setTimeout(function(){ L.classList.add('corre'); contarTodo(L); }, 350);
    t2=setTimeout(ordena, 2400);
    return function(){ clearTimeout(t1); clearTimeout(t2); };
  }

  /* ── 9 · EL TICKET DE SALIDA · se rellena AL ACABAR CADA TEMA, no cada semana ──────────────────
   *
   * 🔴 20-sep · Norberto: «se hace al acabar tema, no semana… por si no lo tenías claro». De ahí las tres
   * diapositivas y dónde va cada una:
   *   · la ÚLTIMA sesión de un tema termina con el TICKET EMBEBIDO, para rellenarlo ahí mismo, en clase;
   *   · la PRIMERA del tema siguiente empieza con el RESUMEN («cómo os fue», el reparto de cada nota) y,
   *     detrás, las DUDAS y comentarios que escribieron.
   * Todo de SU escuadrón (el campo «profesor o profesora» del formulario) y de SU tema: si no hay nada,
   * lo dice y anima a rellenarlo al acabar el próximo, en vez de dejar un hueco en blanco.
   */
  function temaDe(s){ return Number(s&&s.tema_n)||0; }
  function iDe(lista, s){ for(var k=0;k<lista.length;k++) if(lista[k]===s) return k; return (Number(s&&s.sem)||1)-1; }
  function ultimaDelTema(lista, i){ var sig=lista[i+1]; return !sig || temaDe(sig)!==temaDe(lista[i]); }
  function primeraDelTema(lista, i){ var ant=lista[i-1]; return !ant || temaDe(ant)!==temaDe(lista[i]); }
  /** El texto EXACTO de la opción del formulario para el tema de una semana (para dejarlo ya elegido). */
  // 23-sep · solo presentación, los 8 temas y el final (Norberto): la semana que lanza una actividad ya no la elige
  function opcionTema(s){
    var T=window.SG_TICKET_TEMAS||{}, n=temaDe(s);
    return T[String(n)] || '';
  }
  /** Con qué se queda el resumen: las opciones del formulario que son de ESE tema (el suyo y sus actividades). */
  function esDelTema(v, lista, i){
    var s=lista[i]; if(!s) return true;
    var n=temaDe(s), t=String(v||'').trim();
    if(!t) return false;
    if(n===0) return /^Repaso/i.test(t) || /^Presentaci/i.test(t);
    if(new RegExp('^Tema\\s*'+n+'\\b').test(t)) return true;
    // las actividades tienen su propia opción y viven dentro de un tema: «Actividad 1» es del tema 1
    var m=t.match(/^Actividad\s*(\d)/i); if(!m) return false;
    for(var k=0;k<lista.length;k++) if(temaDe(lista[k])===n && new RegExp('Actividad\\s*'+m[1]+'\\b','i').test(String(lista[k].sub||''))) return true;
    return false;
  }
  function urlTicket(opcion){
    return String(window.SG_TICKET_URL).split('{GRUPO}').join(encodeURIComponent(st.per||''))
            .split('{COMANDANTE}').join(encodeURIComponent(elComandante()))
            .split('{TEMA}').join(encodeURIComponent(opcion))
            // 23-oct · en diferido y sin cuenta (el enlace para quien no juega), el ticket sin cuenta: elige Comandante y planeta, sin premio
            +(sinCuentaEnDiferido()?'&invitado=1':'');
  }
  function sinCuentaEnDiferido(){ return DIFERIDO && !st.yo && !st.alumno; }
  /** 27-sep · el ticket de esta clase, si lo tiene: {u: dirección, clave: la marca de «enviado» en este navegador} */
  function ticketDe(s){
    if(!window.SG_TICKET_URL||!st.per) return null;
    var opcion=opcionTema(s); return {u:urlTicket(opcion), clave:'sgTicket:'+(st.per||'')+':'+opcion};
  }
  /** La última diapositiva de la última sesión del tema: el formulario, para rellenarlo en clase. */
  // 23-sep · `clave`: la opción del formulario, si no es la del tema de la semana («p» = la presentación de la asignatura,
  // que se rellena en la semana 1 al acabar el embarque)
  function diaTicketForm(s, clave){
    if(!window.SG_TICKET_URL||!st.per) return null;
    var opcion=clave ? ((window.SG_TICKET_TEMAS||{})[clave]||'') : opcionTema(s), esPres=clave==='p', tkPres=(window.SG_TICKET_TEMAS||{}).p||'';
    // 🔴 20-sep · el hueco «Grupo» lleva el ID del grupo, no su nombre: es por lo que pregunta el lector de la
    // hoja (`motor/tablero.js` lo rellena igual). Con el nombre, las respuestas no aparecían en ningún sitio.
    // Y el Comandante, el de quien da la clase o el del recluta que la sigue: antes se quedaba vacío al seguirla.
    var u=urlTicket(opcion);
    // 26-sep · enviado aquí, la Nave de ese navegador ya lo da por hecho (sgTicket:<grupo>:<tema>, ver ticketDelTema en recluta.js)
    return {k:'ticket_form', sec:'ticket', t:'ci', rot:'Ticket de salida', montar:function(el){
        var f=el.querySelector('iframe[data-tk]'), cargas=0; if(!f) return null;
        // 28-sep · el ticket tiene varias páginas (grupo y tema → preguntas del tema → [la clase en directo] → envío): la 2.ª carga
        // es solo «Siguiente». Con >2 se marca al enviar (diferido) o al llegar a la página del directo (lo menos malo).
        f.addEventListener('load',function(){ if(++cargas>2) try{ localStorage.setItem(f.getAttribute('data-tk'),'1'); }catch(e){} });
        return null; }, html:
      '<div class="dia ticket ticket-form"><div class="tk-cuerpo"><div class="kicker"><img class=ico src=assets/img/iconos/p/ticket.png alt> '+(esPres?'Antes de ir a Fôrge':'Cerramos el tema')+'</div>'
      +'<h2>'+(esPres?'¿Qué os ha parecido el embarque?':'El ticket de salida')+'</h2><p class="sub">Anónimo y rápido'+(esPres?'. Lo que digáis, lo proyectamos la próxima semana.':': se rellena al acabar cada tema. En la próxima clase proyectaremos lo que digáis.')+(sinCuentaEnDiferido()?' Sin cuenta: eliges a tu Comandante y va sin premio (la cápsula es de quien juega desde su Nave).':' Y quien lo envía abre una cápsula de suministros.')+'</p>'
      // (`embedded=true` es como Google sirve sus formularios dentro de otra página: sin su cabecera ni su pie)
      +'<iframe class="tk-form" src="'+esc(u+'&embedded=true')+'" title="Ticket de salida" loading="lazy" data-tk="'+esc('sgTicket:'+(st.per||'')+':'+opcion)+'"></iframe>'
      +'<p class="small muted tk-otro">¿No te cabe en la pantalla? <a href="'+esc(u)+'" target="_blank" rel="noopener">Ábrelo en otra pestaña</a>.</p>'
      // 10-oct · Norberto: «anima a rellenar ese ticket de salida e invita a completar el de la primera sesión sobre la
      // presentación». El del embarque sigue abierto (en STARGATE el ticket no tiene ventana): se recuerda al cerrar cada tema.
      +(!esPres&&tkPres&&!sinCuentaEnDiferido()?'<p class="tk-pres">¿No rellenaste el del <b>embarque</b>, el de la primera clase? Sigue abierto: <a href="'+esc(urlTicket(tkPres))+'" target="_blank" rel="noopener">rellénalo también</a>. Cuenta para la raya de tu escuadrón.</p>':'')
      +'</div></div>'};
  }
  /**
   * 🔴 27-sep · LA RUTA DE LA ESTÁTICA (borrador). Norberto: «al terminar cada tema los estudiantes juegan en directo o diferido
   * para llegar al otro planeta… mete el simulador al final de las sesiones en directo y diferido (docente y alumno): la
   * primera después de la presentación, después de cada tema y al final de la última sesión». La misión va embebida (se juega
   * aquí mismo; proyectada, sirve para enseñarla) y el ticket, si la clase cierra tema, sigue siendo lo último.
   * Lo que se cuenta de cada misión: _site_data.py → RUTA (SG_RUTA). El juego: juegos/ruta/.
   */
  // 🔴 27-sep · el interruptor: hasta desplegar sus funciones, los juegos solo salen en los grupos de prueba (y sin grupo)
  function juegosVisibles(){ var J=window.SG_JUEGOS||{}; return !!J.listos || !st.per || (J.prueba||[]).indexOf(st.per)>=0; }
  function diaRuta(id){
    var R=window.SG_RUTA; if(!R || !juegosVisibles()) return null;
    var m=(R.misiones||[]).filter(function(x){ return x.id===id; })[0]; if(!m) return null;
    var u=R.juego+'?mision='+encodeURIComponent(id)+'&embed=1'+(st.per?'&per='+encodeURIComponent(st.per):'')+'&v='+R.v;
    return {k:'ruta', sec:'ruta', t:'ci', rot:m.final?'Vaeon':'La Ruta', html:
      '<div class="dia ruta"><div class="ru-cab"><div class="kicker"><img class=ico src=assets/img/iconos/p/rayo.png alt> La Ruta de la Estática · misión '+m.n+' · '+esc(m.cuando)+'</div>'
      +'<h2>'+(m.final?'Vaeon · la batalla final':esc(m.de)+' → '+esc(m.a)+' · '+esc(m.titulo))+'</h2>'
      +'<p class="sub">'+(st.alumno?'Juégala aquí o desde tu Nave: son 3 minutos.':'Cada recluta la juega en su Nave (o aquí, en diferido); proyectada, sirve para enseñarla.')
      +' <b>Bronce</b> por llegar; <b>plata</b> y <b>oro</b>, por saber y por pilotar.</p></div>'
      +'<iframe class="ru-juego" src="'+esc(u)+'" title="La Ruta de la Estática" loading="lazy" allow="autoplay; fullscreen" allowfullscreen></iframe></div>'};
  }
  function elComandante(){ var m=mazoDocente(); if(m&&m.quien) return String(m.quien).trim(); return String((!st.alumno&&st.miNombre)||st.profeMio||'').trim(); }
  /** Las dos de abrir tema: cómo fue el anterior y qué preguntasteis. */
  function diasTicket(lista, i){
    if(!window.SG_TICKETS_API||!st.per||i<=0) return [];
    var ant=i-1;    // la última semana del tema anterior
    // 🔴 29-nov · Norberto: «estoy en la presentación del tema 5, hace referencia (o debería) al del tema 4». Lo era, pero
    // no lo decía: el rótulo nombra el tema (número y nombre), no «el tema anterior».
    var sa=lista[ant]||{}, na=Number(sa.tema_n)||0, nom=String(sa.tema||'').replace(/\s*\(cont\.\)/,'').replace(/^Tema\s*\d+\s*[·:.-]?\s*/i,'');
    var rotT=na?'El ticket del tema '+na+(nom?' · '+esc(nom):''):'El ticket del tema anterior';
    return [
      {k:'ticket', sec:'ticket', rot:'Cómo os fue', html:
        '<div class="dia ticket"><img class="tk-neb" src="assets/img/personajes/nebula.png" alt="">'
        +'<div class="tk-cuerpo"><div class="kicker"><img class=ico src=assets/img/iconos/p/notas.png alt> '+rotT+'</div><h2>Cómo os fue</h2>'
        +'<div id="ses-tk"><p class="sub">Leyendo vuestras respuestas…</p></div></div></div>',
       montar: function(el){ return montarTicket(el, lista, ant, 'notas'); }},
      diaTicketEscuadron(function(v){ return esDelTema(v, lista, ant); }, String(Number(lista[ant]&&lista[ant].tema_n)||0),
        'el ticket de '+String((lista[ant]&&lista[ant].tema)||'el tema anterior').replace(/\s*\(cont\.\)/,'')),
      // 10-oct · con las preguntas nuevas («Algo positivo» y «Algo a mejorar») ya no son solo dudas: «Lo que escribisteis»
      {k:'ticket_dudas', sec:'ticket', rot:'Lo que escribisteis', html:
        '<div class="dia ticket"><img class="tk-neb" src="assets/img/personajes/nebula.png" alt="">'
        +'<div class="tk-cuerpo"><div class="kicker"><img class=ico src=assets/img/iconos/p/mensaje.png alt> '+rotT+'</div><h2>Lo que escribisteis</h2>'
        +'<div id="ses-tk"><p class="sub">Leyendo vuestras respuestas…</p></div></div></div>',
       montar: function(el){ return montarTicket(el, lista, ant, 'textos'); }}
    ];
  }
  /**
   * 20-sep · El ticket lo leen la sesión Y la Nave del Comandante (para repasarlo y decidir qué se proyecta), así que
   * pedirlo y entenderlo vive en un solo sitio: `assets/js/tkcomun.js` (`SG.TK`). Aquí solo se pinta.
   */
  function precargarTickets(){ return (window.SG && SG.TK) ? SG.TK.pedir(st.per) : null; }
  var MARCAS=null, MARCAS_P=null;
  function marcasDelGrupo(){
    if(MARCAS) return Promise.resolve(MARCAS);
    var M=window.SG&&window.SG.MOTOR;
    if(!MARCAS_P) MARCAS_P=(M&&M.marcasTicket&&st.per&&!st.alumno ? M.marcasTicket(st.per) : Promise.resolve(null))
      .then(function(x){ return x||{fijadas:[],ocultas:[]}; }, function(){ return {fijadas:[],ocultas:[]}; });
    return MARCAS_P;
  }
  function corto(c){ return (window.SG && SG.TK) ? SG.TK.corto(c) : String(c||''); }
  function esDelTema(v, lista, i){ return (window.SG && SG.TK) ? SG.TK.esDelTema(v, lista, i) : true; }
  /** Una nota: su nombre corto, el reparto del 1 al 5 en una barra y la media. */
  function filaNota(x){
    return '<div class="tk-nota"><span class="tk-n-t">'+esc(x.corto)+'</span>'
      +'<span class="tk-n-b">'+x.pct.map(function(p,i){
          return p?'<i class="v'+(i+1)+'" style="width:'+p+'%" title="'+(i+1)+' de 5 · '+p+'%">'+(p>=12?'<em>'+p+'%</em>':'')+'</i>':''; }).join('')+'</span>'
      +'<b class="tk-n-m" data-cuenta="'+x.media.toFixed(1)+'" data-dec="1">'+x.media.toFixed(1).replace('.',',')+'</b></div>';
  }
  /**
   * 🔴 23-sep · LA SEMANA 2 ABRE CON LO QUE DIJERON DEL EMBARQUE. El ticket de la presentación se rellena en la semana 1
   * (al acabar el acto 1): su resumen y sus dudas salen al empezar la siguiente, como los de cualquier tema.
   */
  function diasTicketPresentacion(){
    if(!window.SG_TICKETS_API||!st.per) return [];
    var op={ filtro:function(v){ return /^Presentaci/i.test(String(v||'').trim()); }, tema:'la presentación de la asignatura' };
    return diasTicket([{sem:0}], 1).map(function(x){
      if(x.k==='ticket_escuadron') return diaTicketEscuadron(op.filtro, 'p', 'el ticket del embarque');
      var q=x.k==='ticket'?'notas':'textos';
      x.html=x.html.replace('El ticket del tema anterior','El ticket del embarque').replace('Cómo os fue','Cómo os fue el embarque');
      x.montar=function(el){ return montarTicket(el, [], 0, q, op); };
      return x;
    });
  }
  /**
   * 🔴 10-oct · EL ESCUADRÓN DEL TICKET. Norberto, del ticket del embarque del PER 16450 (Faro Umbral, de L. Carlota, el 39 %;
   * los demás, del 20 % para abajo): «una diapositiva felicitando al escuadrón de Carlota por ser el que mayor porcentaje de
   * tickets de salida ha rellenado; como consecuencia reciben una recompensa aleatoria cada uno… que salga Carlota como
   * comandante». Desde el 10-oct el parte de la tripulación se cuenta POR ESCUADRÓN (GamificaPro, `BONUS` de
   * functions/mods/stargate.js): el escuadrón que llega a su meta cobra una tirada de la rueda por cabeza.
   * Aquí se cuenta con las filas del ticket (su Comandante) y las fichas vivas (`profe`): solo recuentos, nada de lo que se
   * contestó. Sale el escuadrón con más porcentaje que llegó a su meta, su Comandante de cuerpo entero, y la carrera de todos
   * con su raya. `metas` (por Comandante, 0-1) llega del servidor cuando lo hay; si no, la de partida.
   *
   * 🔴 10-oct (tarde) · CON LO QUE DICE EL SERVIDOR. Primero se pregunta el parte del tema (`modTicket` parte, SG.TK.parte en
   * tkcomun.js): las fichas que cuentan, las respuestas de cada escuadrón, su meta, su umbral y si llega. Es lo que se cobró, y
   * la raya es la de cada escuadrón (la que ya subió quien cobró antes). Como la diapositiva se proyecta DESPUÉS de cobrar el
   * tema, la raya que se pinta es la que había que pasar: el servidor da, de un tema ya cobrado, la meta con que se juzgó; y el
   * sitio de la raya es su umbral sobre sus fichas (SG.TK.rayaDe). Si no contesta, la cuenta de antes con la meta de partida.
   * `clave`: el ticket («p», «1»…). Y al pie (Norberto, «cuando empiece la semana del tema dos, se puede recordar hacer el del
   * tema 1»): «¿Os falta el ticket de <ese tema>? Sigue abierto en vuestra Nave» (en el del embarque, «el del embarque»).
   */
  var PARTE={ fraccion:0.15, minimo:3 };   // la meta de partida del `BONUS` del servidor: si cambia allí, aquí
  function diaTicketEscuadron(filtro, clave, tema){
    return {k:'ticket_escuadron', sec:'ticket', rot:'El escuadrón del ticket', html:
      '<div class="dia tk-esc"><div class="tke-caja"><p class="sub">Contando los tickets de cada escuadrón…</p></div></div>',
      montar: function(el){ return montarTicketEscuadron(el, filtro, tema, clave); }};
  }
  /** El parte del servidor, con la forma de `cuentaTicketEscuadrones` (solo los escuadrones con Comandante y fichas). */
  function escuadronesDelParte(Es){
    var E=(st.d&&st.d.escuadrones)||[], TK=window.SG.TK;
    return (Es||[]).filter(function(x){ return String(x.firma||'').trim() && Number(x.fichas)>0; }).map(function(x){
      var c=TK.cifrasDe(x), cmd=String(x.firma).trim(), e=E.filter(function(y){ return y.comandante===cmd; })[0]||{};
      return { cmd:cmd, nombre:e.nombre||cmd, emblema:e.emblema||'', n:c.n, total:c.total, pct:c.pct, meta:c.meta, raya:c.raya, llega:c.llega };
    }).sort(function(a,b){ return b.pct-a.pct || b.n-a.n; });
  }
  function cuentaTicketEscuadrones(lista, filtro, metas){
    var campo=function(r,frag){ for(var k in r) if(k.indexOf(frag)>=0) return r[k]; return ''; };
    var fichas={}, resp={}, E=(st.d&&st.d.escuadrones)||[];
    vivos().forEach(function(p){ var c=String(p.profe||'').trim(); if(c) fichas[c]=(fichas[c]||0)+1; });
    (lista||[]).forEach(function(x){ if(filtro && !filtro(campo(x.r,'Selecciona el tema'))) return;
      var c=String(campo(x.r,'profesor o profesora')).trim(); if(c) resp[c]=(resp[c]||0)+1; });
    return Object.keys(fichas).map(function(c){
      var e=E.filter(function(x){ return x.comandante===c; })[0]||{}, n=Math.min(resp[c]||0, fichas[c]);
      var meta=(metas&&metas[c])||PARTE.fraccion, umbral=Math.max(PARTE.minimo, Math.ceil(meta*fichas[c]));
      return { cmd:c, nombre:e.nombre||c, emblema:e.emblema||'', n:n, total:fichas[c], pct:Math.round(n*100/fichas[c]),
        meta:Math.round(meta*100), raya:Math.min(100, umbral*100/fichas[c]), llega:n>=umbral };
    }).sort(function(a,b){ return b.pct-a.pct || b.n-a.n; });
  }
  function montarTicketEscuadron(el, filtro, tema, clave){
    var caja=el.querySelector('.tke-caja'), vivo=true, parar=null;
    var sinCmd=function(c){ return String(c).replace(/^comandante\s+/i,''); };
    var pinta=function(lista, delServidor){
      if(!vivo) return;
      var F=delServidor||cuentaTicketEscuadrones(lista, filtro, null);
      if(F.length<2){ caja.innerHTML='<p class="sub">Esta diapositiva compara escuadrones, y este grupo tiene uno.</p>'; return; }
      var gana=F.filter(function(f){ return f.llega; })[0]||null;
      var cara=gana
        ? (function(){ var k=window.SG.claveComandante(st.d, gana.cmd);
            return '<img class="cmd-cuerpo tke-cmd" src="'+esc(window.SG.comandanteCuerpo(k,'saludo'))+'" data-hd="'+esc(window.SG.comandanteHd(k))+'" alt="" onerror="if(this.dataset.hd&&this.src.indexOf(this.dataset.hd)<0){this.src=this.dataset.hd}">'; })()
        : '<img class="tk-neb tke-cmd" src="assets/img/personajes/nebula.png" alt="">';
      var cab=gana
        ? '<div class="kicker"><img class=ico src=assets/img/iconos/p/corona.png alt> Parte de la tripulación · '+esc(tema)+'</div>'
          +'<h2>¡Enhorabuena, '+esc(gana.nombre)+'!</h2>'
          +'<p class="tke-sub">Con su Comandante, <b>'+esc(sinCmd(gana.cmd))+'</b>, es el escuadrón que más tickets ha rellenado: <b>'+gana.n+' de '+gana.total+'</b> reclutas, el <b class="tke-pct" data-cuenta="'+gana.pct+'">0</b>&nbsp;%.</p>'
          +'<p class="tke-premio"><img class=ico src=assets/img/iconos/p/sobre.png alt><span>Cada recluta de <b>'+esc(gana.nombre)+'</b> recibe una <b>recompensa al azar</b>: créditos o un sobre de cromos. Miradlo en vuestra Nave.</span></p>'
        : '<div class="kicker"><img class=ico src=assets/img/iconos/p/escudo.png alt> Parte de la tripulación · '+esc(tema)+'</div>'
          +'<h2>¿Qué escuadrón rellena más tickets?</h2>'
          +'<p class="tke-sub">El escuadrón que llega a su raya se lleva una <b>recompensa al azar para cada recluta</b>. Esta vez no llegó ninguno.</p>';
      var max=Math.max(F[0].pct, 50);
      var filas=F.slice().sort(function(a,b){ return String(a.nombre).localeCompare(String(b.nombre),'es'); });
      caja.innerHTML='<div class="tke-heroe">'+cara+'<div class="tke-txt">'+cab+'</div></div>'
        +'<div class="esc-lista carrera tke-lista">'+filas.map(function(f,i){
          return '<div class="esc-f'+(f.cmd===st.miNombre?' mio':'')+'" style="--i:'+i+'" data-media="'+f.pct+'"'+(gana&&f.cmd===gana.cmd?' data-lider':'')+'>'
            +(f.emblema?'<img class="esc-emb" src="'+esc(f.emblema)+'" alt="">':'<span class="esc-emb vacia"><img class=ico src=assets/img/iconos/p/escudo.png alt></span>')
            +'<span class="esc-nom"><b><img class="ico esc-corona" src=assets/img/iconos/p/corona.png alt> '+esc(f.nombre)+'</b><em>Comandante '+esc(sinCmd(f.cmd))+' · '+f.n+' de '+f.total+'</em></span>'
            +'<span class="esc-bar tke-bar" title="La raya: '+f.meta+' %"><i style="--w:'+Math.round(f.pct*100/max)+'%"></i><s style="left:'+Math.min(100, Math.round(f.raya*100/max))+'%"></s></span>'
            +'<span class="esc-xp"><b data-cuenta="'+f.pct+'">0</b> %</span></div>';
        }).join('')+'</div>'
        +'<p class="tke-pie">La raya es la meta de cada escuadrón: quien la pasa, cobra, y su raya sube para el siguiente tema. El ticket son dos minutos y no lleva vuestro nombre. '
        +'¿Os falta '+(clave==='p'?'el del embarque':'el ticket de '+esc(window.SG.TK.nombreTicket(clave)))+'? Sigue abierto en vuestra Nave: cuenta para la raya de vuestro escuadrón.</p>';
      contarTodo(caja.querySelector('.tke-heroe'));
      parar=montarCarrera(caja);
      if(gana) sonar('nivel', reduceMov()?0:2500);
    };
    var sinLeer=function(){ if(vivo) caja.innerHTML='<p class="sub">No he podido leer los tickets ahora mismo. Pasa a la siguiente.</p>'; };
    var aMano=function(){   // (sin el parte del servidor: la cuenta de antes, con la meta de partida)
      var pr=precargarTickets(); if(!pr) return sinLeer();
      pr.then(function(r){ if(r.error) sinLeer(); else pinta(r.lista); }, sinLeer);
    };
    var TK=window.SG&&window.SG.TK;
    if(TK&&TK.parte&&clave&&st.per) TK.parte(st.per, clave).then(function(E){ var F=E&&escuadronesDelParte(E); if(F&&F.length) pinta(null, F); else aMano(); }, aMano);
    else aMano();
    return function(){ vivo=false; if(parar) parar(); };
  }
  /** 5-oct · el medidor del 1 al 5: la media de todas las preguntas, en un arco que se llena. */
  function medidorTicket(N){
    var m=N.reduce(function(a,x){ return a+x.media; },0)/N.length, L=Math.PI*50, l=Math.max(0,Math.min(1,(m-1)/4))*L;
    var col=m>=4?'#3ed6c8':m>=3?'#8fe0a8':m>=2.5?'#ffd76b':'#ff7d7d';
    return '<div class="tk-c tk-med"><svg viewBox="0 0 120 68" aria-hidden="true"><path class="tk-med-p" d="M10 60 A50 50 0 0 1 110 60"/>'
      +'<path class="tk-med-f" d="M10 60 A50 50 0 0 1 110 60" style="--l:'+l.toFixed(1)+';stroke:'+col+'"/></svg>'
      +'<b data-cuenta="'+m.toFixed(1)+'" data-dec="1">'+m.toFixed(1).replace('.',',')+'</b><span>de media, del 1 al 5</span></div>';
  }
  function montarTicket(el, semLista, iTema, que, op){
    op=op||{};
    var caja=el.querySelector('#ses-tk'), vivo=true;
    // 🔴 30-sep · quien sigue la clase desde su móvil no ve los comentarios: su Comandante oculta los que no deben
    // proyectarse, y esas marcas solo las lee el equipo docente. Los ve en la pantalla de clase, como todos.
    if(st.alumno && que==='textos' && caja){ caja.innerHTML='<p class="sub">Tu Comandante las está leyendo en la pantalla de clase.</p>'; return null; }
    // (26-sep · el título, según la diapositiva: en «Cómo os fue» no faltan comentarios, faltan valoraciones)
    var nada=function(txt){ caja.innerHTML='<div class="tk-nada"><b>'+(que==='notas'?'Todavía no hay valoraciones':'¡No hay comentarios!')+'</b><p class="sub">'+txt+'</p></div>'; };
    var pinta=function(lista){
      if(!vivo) return;
      var campo=function(r,frag){ for(var k in r) if(k.indexOf(frag)>=0) return r[k]; return ''; };
      // 🔴 de MI escuadrón: el del docente que da la clase o, si la sigue un recluta, el de su Comandante
      var yo=elComandante();
      var mias=yo?lista.filter(function(x){ return String(campo(x.r,'profesor o profesora')).trim()===yo; }):lista;
      var deSuTema=function(L){ return L.filter(function(x){ var v=campo(x.r,'Selecciona el tema'); return op.filtro ? op.filtro(v) : esDelTema(v, semLista, iTema); }); };
      // 🔴 5-oct · ANÓNIMO DE VERDAD: un escuadrón con menos de 3 respuestas de este tema no se enseña por separado (con 1 o 2,
      // y sabiendo quién cobró la cápsula, se adivinaría quién dijo qué): entonces se ve lo de todo el grupo.
      if(deSuTema(mias).length>=3) lista=mias;
      // y de SU tema, el que se acaba de cerrar
      var suyas=deSuTema(lista);
      if(suyas.length) lista=suyas;
      else if(lista.length){   // nadie marcó el tema (el formulario puede cambiar): lo último que llegó
        var t=function(x){ return new Date(x.fecha).getTime()||0; }, ult=Math.max.apply(null, lista.map(t));
        lista=lista.filter(function(x){ return t(x) > ult-14*864e5; });
      }
      // el nombre del tema, sin el «(cont.)» de la semana: el ticket es del TEMA, no de una semana suelta
      var tema=op.tema||String((semLista[iTema]&&semLista[iTema].tema)||'el tema anterior').replace(/\s*\(cont\.\)/,'');
      if(!lista.length) return nada('Nadie de tu escuadrón rellenó el ticket de <b>'+esc(tema)+'</b>. Recuérdaselo al acabar este: son dos minutos y no lleva su nombre.');
      var A=SG.TK.analizar(lista);
      if(que==='textos'){
        /**
         * 🔴 20-sep · LO QUE SE PROYECTA LO ELIGE EL DOCENTE. Norberto: «un botón de ocultar (no saldrá en la sesión en
         * vivo) o fijar (saldrá seguro). Los no marcados saldrán los que quepan en la diapositiva». Las marcas se ponen
         * en la caja de «Tickets de salida» de su Nave y se guardan en el grupo (`MOTOR.marcasTicket`).
         */
        var m=MARCAS||{fijadas:[],ocultas:[]};
        var visibles=A.textos.filter(function(x){ return m.ocultas.indexOf(x.id)<0; });
        // 17-oct · lo que no aporta («No.», «Ninguna», menos de 3 palabras) no se proyecta ni cuenta en «Y N más»; lo que el docente fijó, sí
        var RU=window.GP&&GP.respuestasUtiles;
        if(RU) visibles=RU.filtrar(visibles,{texto:function(x){return x.v;}, salvar:function(x){return m.fijadas.indexOf(x.id)>=0;}});
        var fijas=visibles.filter(function(x){ return m.fijadas.indexOf(x.id)>=0; });
        var resto=visibles.filter(function(x){ return m.fijadas.indexOf(x.id)<0; });
        var CABEN=6, salen=fijas.concat(resto).slice(0, Math.max(CABEN, fijas.length));
        if(!salen.length) return nada(A.textos.length
          ? 'Lo que escribieron sobre <b>'+esc(tema)+'</b> no se proyecta: lo has ocultado o no aportaba (menos de 3 palabras, «No», «Ninguna»…).'
          : 'Nadie escribió nada sobre <b>'+esc(tema)+'</b>. Animadles a hacerlo en el ticket del tema que empieza hoy: lo que preguntéis ahí se responde en clase.');
        // 🔴 29-nov · ENTEROS, SIEMPRE. Norberto: «parece que el mensaje se corta… pon siempre los mensajes enteros». Se cortaba a 240
        // letras (y la lupa ampliaba el texto ya cortado). Ahora va entero; si son largos, la letra baja un punto (.largos).
        var largos=salen.some(function(x){ return String(x.v||'').length>240; });
        caja.innerHTML='<div class="tk-ecos'+(largos?' largos':'')+'">'+salen.map(function(x,i){
            return '<blockquote style="--i:'+i+'"'+(m.fijadas.indexOf(x.id)>=0?' class="fijada"':'')+'><span class="tk-de">'+esc(corto(x.c))+'</span>'+esc(x.v)+'</blockquote>'; }).join('')+'</div>'
          +(visibles.length>salen.length?'<p class="small muted">Y '+(visibles.length-salen.length)+' más.</p>':'');
        return;
      }
      var seg=A.seguido, sig=seg.directo+seg.diferido;
      caja.innerHTML='<div class="tk-cifras"><div class="tk-c"><b>'+lista.length+'</b><span>'+(lista.length===1?'respuesta':'respuestas')+'</span></div>'
        +'<div class="tk-c ancha"><b>'+esc(tema)+'</b><span>el tema que cerrasteis</span></div>'
        +(sig?'<div class="tk-c"><b>'+Math.round(seg.directo*100/sig)+'%</b><span>en directo · el '+Math.round(seg.diferido*100/sig)+'%, en diferido</span></div>':'')
        +(A.notas.length?medidorTicket(A.notas.slice(0,6)):'')+'</div>'
        +(A.notas.length?'<div class="tk-notas">'+A.notas.slice(0,6).map(filaNota).join('')
            +'<p class="tk-leyenda"><i class="v1"></i>1 <i class="v2"></i>2 <i class="v3"></i>3 <i class="v4"></i>4 <i class="v5"></i>5 · el número de la derecha es la media</p></div>'
          :'<p class="sub">Contestaron, pero sin puntuar nada.</p>');
      Array.prototype.forEach.call(caja.querySelectorAll('.tk-nota'),function(x,i){ x.style.setProperty('--i', i); });
      contarTodo(caja);
      var ag=caja.querySelector('.tk-med-f'); if(ag) requestAnimationFrame(function(){ requestAnimationFrame(function(){ ag.classList.add('on'); }); });
    };
    var fallo=function(){ if(vivo) caja.innerHTML='<p class="sub">No he podido leer las respuestas del ticket ahora mismo. Pasa a la siguiente: no hace falta esperar.</p>'; };
    var pr=precargarTickets(); if(!pr) return fallo();
    // las marcas (qué se fija y qué se oculta) van con las respuestas: se piden a la vez
    Promise.all([pr, marcasDelGrupo()]).then(function(r){
      MARCAS=r[1]; if(r[0].error) fallo(); else pinta(r[0].lista);
    }, fallo);
    return function(){ vivo=false; };
  }

  // ── 9b · la oferta de la semana, la misma que hay en su Nave: se habla de ella en clase
  function diaOferta(){
    var t=Date.now(), R=(st.d&&st.d.recompensas)||[];
    var x=R.filter(function(r){ var o=r.oferta; return r.tipo==='oferta'&&o&&!o.cancelada&&t>=(o.desde||0)&&t<(o.fin||0)&&(o.quedan==null||o.quedan>0); })[0];
    if(!x) return null;
    var o=x.oferta, q=o.que||{}, img;
    if(q.tipo==='heroe') img='assets/img/heroes/'+q.clave+'.jpg';
    else if(q.tipo==='carta') img='assets/img/tarjetas/'+q.clave+'_carta.png';
    else { var tienda=R.filter(function(r){ return r.tipo===q.cual; })[0]; img='assets/img/canje/'+(((window.SG_IMG_RECOMPENSA||{})[(tienda||{}).nombre])||'sobre.jpg'); }
    var fin=new Date(o.fin-60000), dia=['domingo','lunes','martes','miércoles','jueves','viernes','sábado'][fin.getDay()];
    return {k:'oferta', rot:'La oferta', html:
      '<div class="dia oferta-dia'+(q.tipo==='carta'?' es-carta':'')+'"><div class="of-dia-img"><img src="'+esc(img)+'" alt=""><span class="of-pct">−'+o.pct+' %</span></div>'
      +'<div class="of-dia-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/rayo.png alt> La oferta de la semana</div><h2>'+esc(o.nombre)+'</h2>'
      +'<p class="odia-precio"><s>'+o.base+' ◈</s> <b>'+o.precio+' ◈</b></p>'
      +'<p class="odia-meta">'+(o.quedan==null?'Sin límite de unidades':'Solo quedan <b>'+o.quedan+'</b>')+' · una por persona · hasta el '+dia+'</p>'
      +'<p class="sub">En el Mercado de vuestra Nave. Cuando se acaban, se acaban.</p></div></div>'};
  }

  // ── 11 · las misiones de hoy, cada una con su insignia (el plan y el hito, dentro)
  /**
   * 🔴 16-sep · EL RELÁMPAGO, CON SU RELOJ. Norberto: «me gusta mucho que los relámpago se animen a hacer en clase: así
   * los que vienen se lo llevan hecho; hagamos hincapié en esto». En la diapositiva de la misión, si es un relámpago,
   * va un cronómetro grande con sus minutos (los del calendario: «— en clase, 15 min») para lanzarlo ahí mismo.
   */
  function cronoRelampago(min){
    return '<div class="rel-crono" data-min="'+min+'"><div class="rc-eyebrow"><img class=ico src=assets/img/iconos/p/rayo.png alt> Se hace ahora, en clase · y si lo ves en diferido, cuando quieras</div>'
      +'<div class="rc-reloj" aria-live="polite">'+(min<10?'0':'')+min+':00</div>'
      +'<div class="rc-botones"><button type="button" class="btn primary" data-rc="go">▶ Empezar</button>'
      +'<button type="button" class="btn" data-rc="pausa"><img class=ico src=assets/img/iconos/p/pausa.png alt> Pausa</button><button type="button" class="btn" data-rc="reset">↺</button></div></div>';
  }
  function montarCrono(el){
    var c=el.querySelector('.rel-crono'); if(!c) return null;
    var total=Number(c.getAttribute('data-min')||10)*60, queda=total, tic=null, reloj=c.querySelector('.rc-reloj');
    var pinta=function(){ var m=Math.floor(queda/60), s=queda%60; reloj.textContent=(m<10?'0':'')+m+':'+(s<10?'0':'')+s;
      c.classList.toggle('fin', queda<=0); c.classList.toggle('ultimo', queda>0&&queda<=60); };
    var para=function(){ if(tic){ clearInterval(tic); tic=null; } c.classList.remove('corre'); };
    c.addEventListener('click', function(e){
      var b=e.target.closest&&e.target.closest('[data-rc]'); if(!b) return;
      e.stopPropagation();
      var a=b.getAttribute('data-rc');
      if(a==='go'&&!tic&&queda>0){ var slC=st.slides[st.i]; if(slC&&slC.frag&&st.f<slC.frag) fijarF(slC.frag);   // 2-oct · abre el sello
        c.classList.add('corre'); sonar('reloj'); tic=setInterval(function(){ queda--; pinta(); if(queda>0&&queda<=5) sonar('reloj'); if(queda<=0){ para(); sonar('sello'); } }, 1000); }
      else if(a==='pausa') para();
      else if(a==='reset'){ para(); queda=total; pinta(); }
    });
    pinta();
    return para;
  }
  /**
   * ════════ 🔴 21-sep · LA MISIÓN MAYOR: LA ACTIVIDAD QUE SÍ PUNTÚA ════════
   *
   * Norberto: «en las sesiones en vivo de los temas 1 y 3 debes añadir un par de diapositivas explicando la actividad
   * que toca. Es importante que aparezcan los retos relacionados para que vean que los retos forman parte del
   * proceso. Las actividades sí cuentan para su nota final, los retos no».
   *
   * Dos diapositivas, y en este orden: **qué pide** la actividad (el enunciado oficial, paso a paso) y **qué retos le
   * han hecho ya un trozo**. La segunda es la que importa: el alumnado vive los retos como un juego aparte, y aquí se
   * ve que el relámpago de la semana pasada ES la tabla técnica que hay que entregar.
   *
   * Todo sale del dato (`SG_ACTIVIDADES`, el mismo que pinta «Actividades y evaluación»); la semana de cada reto, del
   * calendario. Si un reto se mueve de semana o cambia de nombre, esto lo dice bien sin que nadie se acuerde.
   */
  function fuerte(t){ return esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>'); }
  /** La semana que lanza una actividad lo dice en su subtítulo — la misma regla que usa el ticket de salida. */
  function actividadDe(s){
    var m=String((s&&s.sub)||'').match(/Actividad\s+(\d)/i); if(!m) return null;
    return ACTS.filter(function(a){ return String(a.n)===m[1]; })[0]||null;
  }
  /**
   * 🔴 22-dic · LOS RETOS DE SU TIPO DE GRUPO. En un PUA la clase decía los nombres del REGULAR (B5 «Tu centro de recursos», cuando
   * su reto es «Mide con método») y enseñaba retos que ese grupo no tiene. `filaReto` da la fila del tipo; con `suyo`, solo si lo tiene.
   */
  function catReto(){ return RET[st.tipo==='PUA'?'PUA':'REGULAR']||RET.REGULAR||[]; }
  function filaReto(id, suyo){
    var es=function(r){ return r[0]===id; };
    return catReto().filter(es)[0]||(suyo?null:(RET.REGULAR||[]).filter(es)[0])||null;
  }
  function nombreReto(id){ var f=filaReto(id); return f?f[1]:id; }
  /** En qué semana se lanza un reto, según el calendario de la vista (REGULAR o PUA). 0 = no lo lanza nadie. */
  function semanaDeReto(id){
    var L=semanas();
    for(var i=0;i<L.length;i++){
      var l=L[i].lanza||[];
      for(var j=0;j<l.length;j++) if(idDeReto(l[j])===id) return Number(L[i].sem)||0;
    }
    return 0;
  }
  function diasActividad(s){
    var a=actividadDe(s); if(!a) return [];
    var sem=Number(s.sem)||0;
    var pasos=(a.pasos||[]).map(function(p,i){
      return '<li style="--i:'+i+'"><b>'+esc(p[0])+'</b>'+(p[1]?' <span class="act-tag">'+esc(p[1])+'</span>':'')
        +'<em>'+fuerte(p[2])+'</em></li>'; }).join('');
    var retos=(a.retos||[]).map(function(r,i){
      var w=semanaDeReto(r[0]);
      var cuando=!w?'':(w<sem?'Semana '+w+' · ya lo tienes':w===sem?'Se lanza hoy':'Semana '+w);
      return '<li style="--i:'+i+'"><div class="ar-t"><b>'+esc(nombreReto(r[0]))+'</b>'
        +(cuando?'<span class="ar-w">'+esc(cuando)+'</span>':'')+'</div><p>'+fuerte(r[1])+'</p></li>'; }).join('');
    return [
      {k:'act', rot:'La actividad', montar:function(el){ var b=el.querySelector('[data-ir-act]'); if(b) b.onclick=function(){ irASesion('a'+b.getAttribute('data-ir-act'), 0); }; return null; }, html:
        '<div class="dia act-mayor"><div class="kicker"><img class=ico src=assets/img/iconos/p/notas.png alt> '
        +'Misión mayor '+esc(a.orden)+' · Planeta '+esc(a.planeta)+' · se lanza hoy</div>'
        +'<h2>Actividad '+esc(String(a.n))+' — '+esc(a.titulo)+'</h2>'
        +'<p class="sub"><i>«'+esc(a.lema)+'.»</i> '+esc(a.resumen)+'</p>'
        +'<p class="act-nota"><b>'+esc(a.puntos)+' de los 10 puntos</b> de la evaluación continua. '
        +'Se entrega en la plataforma de UNIR '+(function(){ var e=null; try{ e=window.SG.entregaDe&&st.inicio?window.SG.entregaDe(a, st.inicio, st.pausas):null; }catch(x){}   // (sin grupo o fuera del navegador: la semana)
            return e?'hasta el <b>'+esc(e.texto)+'</b> (23:59, último día de la semana '+a.entrega+')':'hasta el <b>último día de la semana '+a.entrega+'</b>'; })()
        +' y se resuelve en la <b>semana '+esc(String(a.resuelve))+'</b>.</p>'
        +'<ol class="act-pasos">'+pasos+'</ol>'
        // 26-sep · y su sesión completa, un clic (también la tiene el alumnado en su Nave)
        +(typeof window!=='undefined'&&window.SG_SES_ACT?'<p class="act-pl"><button type="button" class="btn primary" data-ir-act="'+a.n+'">La sesión completa de la Actividad '+a.n+' →</button></p>':'')
        // 25-sep · «añade un enlace "Plantilla Portfolio" en las actividades que lo mencionen directamente»
        +(typeof window!=='undefined'&&window.SG_PLANTILLA_EP&&(a.pasos||[]).some(function(p){ return /portfolio/i.test(p.join(' ')); })
          ?'<p class="act-pl"><a class="btn min" href="'+esc(window.SG_PLANTILLA_EP)+'" target="_blank" rel="noopener">Plantilla Portfolio ↗</a></p>':'')
        +'</div>'},
      {k:'actretos', rot:'Ya la tienes empezada', html:
        '<div class="dia act-retos-dia"><div class="kicker"><img class=ico src=assets/img/iconos/p/diana.png alt> '
        +'Lo que ya llevas hecho</div>'
        +'<h2>Los retos que construyen la Actividad '+esc(String(a.n))+'</h2>'
        +'<p class="sub">Los retos <b>no puntúan</b>; la actividad, <b>sí</b> — '+esc(a.puntos)+' puntos. Pero cada uno '
        +'de estos retos deja hecho un trozo de la entrega: quien los hace <b>no empieza de cero</b>.</p>'
        +'<ul class="act-retos">'+retos+'</ul></div>'}
    ];
  }

  /**
   * 🔴 25-sep · LA ENTREGA, EN CLASE. Norberto: «la actividad 1 se entrega siempre el último día de la semana 5 y la 2 el
   * último día de la semana 9… Añade en la semana 4 y 5 recordatorio de cuándo se entrega la act1, y la 7 y 8 de la act2.
   * Incluye alguna imagen visual, la insignia que se gana». En las semanas `recuerda` de cada actividad: la fecha de ESTE
   * grupo en grande (SG.entregaDe; sin grupo, «el último día de la semana N»), lo que vale y lo que se lleva al registrarla.
   */
  function diaEntrega(s){
    var sem=Number(s.sem)||0;   // 21-dic · también en PUA (ACTS ya trae sus semanas: SG.actividadDe)
    var a=ACTS.filter(function(x){ return (x.recuerda||[]).indexOf(sem)>=0; })[0]; if(!a) return null;
    var S=window.SGSEMANAS, hoy=null;
    if(sem!==st.semHoy && S && st.inicio) hoy=S.fecha(S.inicioDeSemana(st.inicio, sem, st.pausas||[]));   // (otra semana: desde su lunes)
    var e=window.SG&&window.SG.entregaDe&&st.inicio?window.SG.entregaDe(a, st.inicio, st.pausas, hoy):null;
    var ins=((window.SG_RETO_PREMIO||{})[a.reto]||[[],0])[0], xp=Number(((window.SG_RETO_PREMIO||{})[a.reto]||[[],0])[1])||0;   // (26-sep · del catálogo)
    var pl=PLAN.filter(function(p){ return p[1]===a.planeta; })[0];
    var cuenta=!e||e.faltan<0?'':e.faltan===0?'Es hoy':e.faltan===1?'Es mañana':'Quedan '+e.faltan+' días';
    /**
     * 🔴 26-sep · MÁS VISUAL. Norberto: «la diapositiva de la entrega, hazla más visual: usa alguna imagen de NEBULA, la
     * insignia principal grande y las insignias relacionadas que aparezcan también». NEBULA de pie a la izquierda, con lo
     * que dice; la insignia de la actividad en grande (la segunda, si la hay, a su lado y más pequeña); la cuenta atrás en
     * vivo (SG.relojHtml, la misma de la Nave); y abajo los retos relacionados con sus insignias (los de SG_ACTIVIDADES).
     */
    var fin=e&&e.faltan>=0?(hoy?Date.now()+(e.fecha.getTime()-hoy.getTime()):e.fecha.getTime()):0;
    var nom=function(id){ var r=filaReto(id)||[], m=String(r[1]||'').match(/«([^»]+)»/); return {n:m?m[1]:String(r[1]||id), ins:(((window.SG_RETO_PREMIO||{})[id]||[[]])[0]||[])[0]||''}; };
    // (aquí SG_ACTIVIDADES viene entera: lo que aporta cada reto es el primer trozo en negrita, como en la Nave)
    var corto=function(t){ var m=String(t||'').match(/\*\*(.+?)\*\*/); return (m?m[1]:String(t||'')).replace(/\.$/,''); };
    var R=(a.retos||[]).map(function(x){ var d=nom(x[0]); return {id:x[0], nombre:d.n, ins:d.ins, aporta:corto(x[1])}; });
    var cifra={2:'dos',3:'tres',4:'cuatro'}[R.length]||String(R.length);
    var grande=ins[0], otras=ins.slice(1), bg=grande?badge(grande):null;
    return {k:'entrega', rot:'La entrega', html:
      '<div class="dia entrega en-v2 con-fondo">'+(pl?'<div class="dia-fondo" style="background-image:url(\'assets/img/planetas/'+esc(pl[0])+'.png\')" aria-hidden="true"></div>':'')
      +'<div class="en-neb"><img src="assets/img/personajes/nebula.png" alt="">'
      +(R.length?'<p class="en-neb-dice"><b>NEBULA:</b> estos '+cifra+' retos ya os dejan <b>media entrega hecha</b>. Quien los tiene, llega con ventaja.</p>':'')+'</div>'
      +'<div class="en-main">'
      +(grande?'<div class="en-ins"><figure class="en-grande"><span class="en-halo" aria-hidden="true"></span><img src="assets/img/insignias/'+esc(grande)+'.webp" alt=""><figcaption>'+esc(bg?bg.nombre:'')+'</figcaption></figure>'
        +otras.map(function(i){ var b=badge(i); return '<figure class="en-otra"><img src="assets/img/insignias/'+esc(i)+'.webp" alt=""><figcaption>'+esc(b?b.nombre:'')+'</figcaption></figure>'; }).join('')+'</div>':'')
      +'<div class="en-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/calendario.png alt> Misión mayor '+esc(a.orden)+' · Actividad '+a.n+'</div>'
      +'<h2>Se entrega el <b>'+(e?esc(e.texto):'último día de la semana '+a.entrega)+'</b></h2>'
      +(fin?'<div class="re-reloj en-reloj" data-fin="'+fin+'" role="timer" aria-label="'+esc(cuenta)+'"><span class="rr-cs" aria-hidden="true">'+window.SG.relojHtml(fin)+'</span></div>':'')
      +'<p class="sub">«'+esc(a.titulo)+'». Hasta las 23:59, en la plataforma de UNIR: <b>'+esc(a.puntos)+' de los 10 puntos</b>.</p>'
      +'<p class="en-premio">Al registrarla en vuestra Nave: <b>+'+xp+' xp</b>.</p></div></div>'
      +(R.length?'<div class="en-rel"><p class="en-rel-t">Retos relacionados</p><div class="en-rel-g">'+R.map(function(r){
          return '<div class="en-r">'+(r.ins?'<img src="assets/img/insignias/'+esc(r.ins)+'.webp" alt="">':'<img class="en-r-ico" src="assets/img/iconos/p/retos.png" alt="">')
            +'<span><b>'+esc(r.nombre)+'</b><small>'+esc(r.aporta)+'</small></span></div>'; }).join('')+'</div></div>':'')
      +'</div>',
      montar:function(el){
        var r=el.querySelector('.en-reloj .rr-cs'); if(!r) return null;
        var f=Number(el.querySelector('.en-reloj').getAttribute('data-fin'));
        var tt=setInterval(function(){ r.innerHTML=window.SG.relojHtml(f); el.querySelector('.en-reloj').classList.toggle('ultimo', f-Date.now()<86400e3); }, 1000);
        return function(){ clearInterval(tt); };
      }};
  }


  /**
   * 🔴 25-sep · LA PLANTILLA DE LA BITÁCORA, EMBEBIDA. Norberto: «si puedes embébelo en una diapositiva en la semana 1, justo
   * después de la Bitácora (así puede usarla y pegar su enlace al alistarse). Recuérdalo en la semana 2 (plantilla
   * Bitácora)». El enlace de siempre (SG_PLANTILLA_EP = PLANTILLA_EPORTFOLIO, _site_data.py): un dato, un sitio.
   */
  function diaPlantilla(cuando){
    var pl=window.SG_PLANTILLA_EP||''; if(!pl) return null;
    var w1=cuando==='embarque';
    return {k:'plantilla', sec:w1?'embarque':'misiones', rot:'La plantilla', html:
      '<div class="dia plantilla"><div class="pl-cab"><div class="kicker"><img class=ico src=assets/img/iconos/p/libro.png alt> '+(w1?'Tu Bitácora, en cinco minutos':'La Bitácora en marcha')+'</div>'
      +'<h2>La plantilla de la Bitácora</h2>'
      +'<p class="sub">'+(w1?'Duplícala, hazla tuya y <b>pega su enlace al alistarte</b>.':'Tu ePortfolio ya montado: duplícalo y lleva ahí la experiencia de esta semana.')
      +' <a class="pl-abrir" href="'+esc(pl)+'" target="_blank" rel="noopener">Abrirla ↗</a> <a class="pl-abrir" href="bitacora.html#ejemplo" target="_blank" rel="noopener">Ver una terminada ↗</a></p></div>'
      +'<div class="pl-marco"><iframe src="'+esc(pl)+'" title="La plantilla de la Bitácora" loading="lazy" allowfullscreen allow="fullscreen"></iframe></div></div>'};
  }
  function diasMisiones(s){
    var out=[], ls=s.lanza||[];
    ls.forEach(function(txt,i){
      var id=idDeReto(txt), pide=id?AYU[id]:'', ins=insigniaDe(id), b=ins?badge(ins):null;
      var rel=/^L\d$/.test(id), mins=rel?Number((String(txt).match(/(\d+)\s*min/)||[])[1]||10):0;
      // 2-oct · en el relámpago, lo que hay que hacer llega SELLADO: no se cuenta el tiempo de algo que no se ve. Se abre
      // pulsando el sello, con → o con R… o al darle a «Empezar» en el cronómetro
      var sella=rel&&!!pide, pideH=pide?'<div class="pide"><div class="et">Qué hay que hacer</div><p>'+esc(pide)+'</p></div>':'';
      out.push({k:'reto', rot:rel?'Relámpago':'Misión '+(i+1), frag:sella?1:0, montar:rel?montarCrono:null, html:
        // (clase «mision», no «reto»: `.reto` es el botón de reto de otra página y la dejaba apagada)
        '<div class="dia mision'+(ins?' con-ins':'')+'">'
        +(ins?'<figure class="reto-ins"><img src="assets/img/insignias/'+esc(ins)+'.webp" alt=""><figcaption>'+esc(b?b.nombre:'')+'</figcaption></figure>':'')
        +'<div class="reto-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/diana.png alt> Misión '+(i+1)+' de '+ls.length+' · '+etiquetaReto(txt)+'</div>'
        +'<h2>«'+esc(tituloReto(txt))+'»</h2>'
        +(sella?selladoRev(pideH, 'El reto, sellado'):pide?pideH
              :'<p class="sub">El enunciado completo está en tu Nave, en «Retos».</p>')
        +(i===ls.length-1&&s.hito?'<p class="reto-hito"><img class=ico src=assets/img/iconos/p/diana.png alt> <b>Esta semana se entrega:</b> '+esc(s.hito)+'</p>':'')
        +(rel?cronoRelampago(mins):'')
        // 18-sep · Norberto: «añade enlace a los ejemplos de los retos en la presentación en vivo; si puede ser, que
        // se abra una ventana». Es la misma página del ejemplo que ve el alumnado en su Nave.
        +(id&&(window.SG_EJEMPLOS||{})[id]
          ? '<p class="reto-ej"><a class="btn min" href="ejemplo.html?reto='+esc(id)+'" target="_blank" rel="noopener">Ver un ejemplo · '+esc(((window.SG_EJEMPLOS||{})[id]||{}).titulo||'')+' &#8599;</a></p>'
          : '')
        +'</div></div>'});
      // 25-sep · tras «La Bitácora en marcha» (B1), la plantilla otra vez (Norberto: «recuérdalo en la semana 2»)
      if(id==='B1'){ var dp=diaPlantilla('recuerda'); if(dp) out.push(dp); }
    });
    if(!ls.length&&s.hito) out.push({k:'hito', rot:'Entrega', html:
      '<div class="dia hito"><div class="kicker"><img class=ico src=assets/img/iconos/p/diana.png alt> Esta semana</div><h2>Lo que se entrega</h2><p class="grande">'+esc(s.hito)+'</p></div>'});
    // las insignias de la semana que no van con ninguna misión (las de capítulo e historia), juntas
    var suyas=ls.map(function(t){ return insigniaDe(idDeReto(t)); });
    var otras=(s.insignias||[]).filter(function(k){ return suyas.indexOf(k)<0; });
    // 2-oct · boca abajo: se voltean todas a la vez (una sola pulsación, una detrás de otra), y entonces su nombre y cómo se gana
    if(otras.length) out.push({k:'insignias', rot:'Insignias', frag:1, html:
      '<div class="dia insignias'+(otras.length===1?' una':'')+'"><div class="kicker">También se entrega esta semana</div>'
      +'<h2>'+(otras.length===1?'La insignia en juego':'Las insignias en juego')+'</h2>'
      +'<div class="rev-zona" data-revelable data-f="1" role="button" tabindex="0" aria-label="Voltear las insignias"><div class="ins-grid"'+insRejilla(otras.length)+'>'+otras.map(function(k,i){ var b=badge(k);
        return '<figure style="--i:'+i+'">'+cartaRev(dorsoRev('', false), '<img src="assets/img/insignias/'+esc(k)+'.webp" alt="">', 'ins-carta', false)
          +'<figcaption class="rev-despues" data-f="1"><b>'+esc(b?b.nombre:k)+'</b>'
          +(b&&b.como?'<em>'+esc(b.como)+'</em>':'')+(b&&b.cita?'<q>'+esc(b.cita)+'</q>':'')+'</figcaption></figure>'; }).join('')+'</div>'
      +'<p class="rev-sola rev-antes" data-f="1">'+pistaRev(otras.length===1?'Pulsa para voltearla':'Pulsa para voltearlas', 'medalla')+'</p></div></div>'});
    return out;
  }

  /**
   * 🔴 13-sep · LO QUE SE ABRE ESTA SEMANA EN LA NAVE. Norberto: «ver en qué semana se les desbloquea
   * algo y añadir una diapositiva o dos: "esta semana en STARGATE ya puedes…"; y en la siguiente,
   * embeber la demo del estudiante con lo desbloqueado para que el docente pueda interactuar». El
   * calendario es el mismo que usa la Nave (SG_CAPITULOS): si una semana no abre nada, no sale nada.
   */
  function capitulosDe(sem){
    var t=st.tipo==='PUA'?'PUA':'REGULAR', ab=(st.d&&st.d.capitulosAbiertos)||{};
    return (window.SG_CAPITULOS||[]).filter(function(c){
      if(c.listo===false) return false;
      // (los grupos que lo abrieron antes del 14-sep guardaron `true`, sin semana: se presenta en la suya)
      var suya=(c.semanas||{})[t], antes=ab[c.clave]===true?0:Number(ab[c.clave])||0;
      // 14-sep · abierto antes de tiempo por el referente: se presenta la semana en que lo abrió
      if(antes && antes<suya) return antes===sem;
      return suya===sem;
    });
  }
  /**
   * 14-sep · EL SIMULADOR, CON SU ONBOARDING. Norberto: «un estudiante de prueba que está en la
   * misma semana que los estudiantes, aparece el onboarding y el docente lo sigue en directo… que
   * quede grabado en la clase y sepan cómo hacer las cosas. Muchos docentes no tendrán ni idea, así
   * que les sirve a ellos también». Es la Nave del Comandante (nada se guarda) con `&nebula=1`:
   * NEBULA arranca sola con el MISMO capítulo que verá el alumnado.
   */
  function diapositivasNuevas(s){
    // 9-dic · LA MISIÓN DE UNA NOVEDAD (NOVEDADES_SESION → `mision`). Norberto: «añade la misión en la propia diapositiva de
    // recordatorio y la recompensa». La recompensa con su imagen, el QR para el móvil (estático: se proyecta) y el botón al
    // premio por enlace (huevo.html), que cobra el servidor una vez por persona y cierra solo. Sin `mision`, nada.
    function misionNovedad(m){
      if(!m||!m.url) return '';
      return '<div class="nn-mision">'
        +(m.imagen?'<img class="nm-premio" src="'+esc(m.imagen)+'" alt="">':'')
        +'<div class="nm-txt"><div class="nm-etq"><img class=ico src=assets/img/iconos/p/premios.png alt> Recompensa</div>'
        +'<b class="nm-nombre">'+esc(m.premio||'')+'</b>'+(m.detalle?'<span class="nm-det">'+esc(m.detalle)+'</span>':'')
        +(m.como?'<p class="nm-como">'+esc(m.como)+'</p>':'')
        +'<a class="btn epico nm-btn" href="'+esc(m.url)+'" target="_blank" rel="noopener"><span class="ep-luz"></span><span class="ep-txt">'+esc(m.boton||'Reclamar')+'</span></a></div>'
        +(m.qr?'<img class="nm-qr" src="'+esc(m.qr)+'" alt="Código QR de la recompensa" width="160" height="160">':'')
        +'</div>';
    }
    var out=[], caps=capitulosDe(s.sem);
    caps.forEach(function(c){
      out.push({k:'nuevo', rot:'Novedades', html:   // (26-sep · «Tu Nave, más grande» no se entendía: es lo que se abre esa semana)
        '<div class="dia nuevo-nave"><div class="nn-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/abierto.png alt> Se abre esta semana en STARGATE</div>'
        +'<h2>'+c.icono+' '+esc(c.titulo)+'</h2><p class="sub">'+esc(c.cabecera||'')+'</p>'
        // 17-nov · «Cambiar 3 cartas repetidas…»: con el número del grupo (SG.conRepes, stargate.js; con 3, lo de siempre)
        +'<ul class="nn-lista">'+(c.puedes||[]).map(function(x,i){ return '<li style="--i:'+i+'">'+esc(window.SG&&SG.conRepes?SG.conRepes(x):x)+'</li>'; }).join('')+'</ul></div>'
        +(c.imagen?'<img class="nn-img" src="'+esc(c.imagen)+'" alt="">':'')+'</div>'});
    });
    // 2-dic · LAS NOVEDADES DE LA SESIÓN (NOVEDADES_SESION, _site_data.py): lo que cambia a mitad de curso, con fecha de caducidad
    var hoy=new Date(), dd=function(n){ return (n<10?'0':'')+n; };
    hoy=hoy.getFullYear()+'-'+dd(hoy.getMonth()+1)+'-'+dd(hoy.getDate());
    (window.SG_NOVEDADES_SESION||[]).filter(function(n){ return n.desde<=hoy && hoy<=n.hasta; }).forEach(function(n){
      // 🔴 11-dic · con `mision`, su propia sección («Misión especial», modo "siempre"): ni la sección ni el ojo la apagan. La Encuesta
      // Bitácora iba en «Novedades» y en el aula de Norberto esa sección estaba apagada: en su clase no salió.
      out.push({k:n.mision?'misionespecial':'nuevo', rot:n.rot||'Novedades', html:
        '<div class="dia nuevo-nave"><div class="nn-txt"><div class="kicker"><img class=ico src=assets/img/iconos/p/abierto.png alt> '+esc(n.kicker||'Novedad en STARGATE')+'</div>'
        +'<h2>'+n.icono+' '+esc(n.titulo)+'</h2><p class="sub">'+esc(n.cabecera||'')+'</p>'
        +'<ul class="nn-lista">'+(n.puedes||[]).map(function(x,i){ return '<li style="--i:'+i+'">'+esc(x)+'</li>'; }).join('')+'</ul>'
        +misionNovedad(n.mision)+'</div>'
        +(n.imagen?'<img class="nn-img" src="'+esc(n.imagen)+'" alt="">':'')+'</div>'});
    });
    out.push(diaSimulacro(s, caps));
    return out;
  }
  /**
   * 15-sep · EL SIMULACRO, CADA SEMANA Y EN LA SEMANA QUE QUIERAS. Norberto: «lo que se desbloquea esa
   * semana (mercado, zoco…) y justo después el simulacro, donde el docente escoge la semana y puede navegar
   * por una Nave de recluta simulada». Uno solo (antes, uno por capítulo), detrás de «Lo nuevo» si esa
   * semana abre algo; y con el selector de semana arriba. NEBULA arranca sola si la semana elegida abre un
   * capítulo (enseña ese); si no, la Nave sale tal cual. Nada de lo que se toque ahí se guarda.
   */
  function diaSimulacro(s, caps){
    var n=semanas().length, url=function(sem){
      return 'recluta.html?simulacro=1&embed=1'+(capitulosDe(Number(sem)).length?'&nebula=1':'')+'&per='+encodeURIComponent(st.per||window.SG_PER_DEMO||'demo-stargate')+'&semana='+sem; };
    var opciones=''; for(var k=1;k<=n;k++) opciones+='<option value="'+k+'"'+(k===s.sem?' selected':'')+'>'+k+(k===s.sem?' · esta':'')+'</option>';
    return {k:'simulacro', rot:caps.length?'Enséñalo':'La Nave', html:
      '<div class="dia simulacro"><div class="sim-barra"><span class="sim-t"><img class=ico src=assets/img/iconos/p/envivo.png alt> '+(caps.length?'Enséñalo: ':'')+'la Nave de un recluta, en simulacro</span>'
      +'<label class="sim-sel">Semana <select class="sim-sem" aria-label="Semana de la Nave simulada">'+opciones+'</select></label>'
      +'<span class="sim-nota">Nada de lo que toques aquí cuenta</span></div>'
      +'<iframe src="'+esc(url(s.sem))+'" title="La Nave de tu Comandante, en simulacro" loading="lazy"></iframe></div>',
      montar: function(el){
        var sel=el.querySelector('.sim-sem'), fr=el.querySelector('.dia.simulacro iframe');
        if(sel&&fr) sel.onchange=function(){ fr.src=url(sel.value); };
        return null;
      }};
  }

  var SEC_DE_K={portada:'portada', llamada:'llamada', foro:'mensaje', anteriores:'repaso', reflexion:'repaso',
    movido:'clasificacion', semanal:'clasificacion', top:'clasificacion', escuadrones:'clasificacion', coleccion:'coleccion',
    simulador:'simulador', votacion:'votacion', ticket:'ticket', oferta:'oferta', nuevo:'novedades', misionespecial:'misionespecial', simulacro:'naveejemplo',
    genially:'despegue', puente:'despegue', act:'actividad', actretos:'actividad', entrega:'actividad',
    reto:'misiones', hito:'misiones', insignias:'recompensa', ruta:'ruta', directo:'directo', asedio:'asedio'};
  function secDe(x){ return x.sec || SEC_DE_K[x.k] || 'misiones'; }
  /**
   * 🔴 16-oct · EN DIRECTO, EL MAZO ES EL DE QUIEN EMITE. María Sierra (84 reclutas): «en directo no ven la misma diapositiva».
   * El recluta montaba su mazo con lo que su Comandante tenía guardado AL CARGAR la página (las secciones apagadas, el orden, el
   * panel) y sin las diapositivas «solo del docente» («Únete» en las semanas 1 y 2, «¡Alistaos!», la Nave de ejemplo). Si el docente
   * cambiaba algo a mitad de clase, si presentaba otra persona del equipo o si estaba en una de esas, el recluta no tenía adónde ir y
   * se quedaba quieto sin decir nada. Ahora el docente manda con cada diapositiva su mazo (`sesion.mazo`: quién, qué apaga, en qué
   * orden, su panel y la lista de diapositivas) y quien le sigue en directo se monta exactamente ese. En diferido, como siempre.
   */
  function mazoDocente(){
    var s=SEG.d&&SEG.d.sesion;
    return (enDirecto() && s && s.mazo && typeof s.mazo==='object') ? s.mazo : null;
  }
  /** ¿Se monta el mazo como lo ve el docente? (el docente, y el recluta que le sigue en directo) */
  function comoDocente(){ return !st.alumno || !!mazoDocente(); }
  function panelPropio(){
    var P=(st.d&&st.d.paneles)||{};
    return (st.miNombre&&P[st.miNombre])||(st.alumno&&st.profeMio&&P[st.profeMio])||(st.d&&st.d.panel)||window.SG_PANEL_MAESTRO||'';
  }
  /** El panel del despegue: el que proyecta el docente si se le sigue en directo ('' = él no lo lleva); si no, el de siempre. */
  function panelDelMazo(hayHueco){
    var m=mazoDocente();
    if(m && typeof m.panel==='string') return m.panel;
    return hayHueco ? panelPropio() : '';
  }
  function apagadas(){
    var m=mazoDocente(); if(m&&Array.isArray(m.off)) return m.off.map(String);
    var S=st.sesionesDelGrupo||(st.d&&st.d.sesiones)||{}, quien=String((!st.alumno&&st.miNombre)||st.profeMio||'').trim();
    return (quien&&Array.isArray(S[quien]))?S[quien]:[];
  }
  // 5-oct · lo que de verdad no sale esa clase: lo que quitó el docente y lo que va apagado de serie (la Nave de ejemplo) o solo
  // en la primera clase de cada tema (el ranking, el repaso…), salvo que lo haya encendido (SG.seccionesApagadas, en stargate.js)
  function empiezaTema(s){
    if(!s||!Number(s.tema_n)) return false;
    var prev=SEM.filter(function(x){ return Number(x.sem)===Number(s.sem)-1; })[0];
    return !prev || Number(prev.tema_n)!==Number(s.tema_n);
  }
  function apagadasEn(s){ if(OJO.todasSecc) return []; return window.SG&&SG.seccionesApagadas ? SG.seccionesApagadas(apagadas(), empiezaTema(s)) : apagadas(); }
  /**
   * 🔴 10-oct · Y EN SU ORDEN. Cada docente reordena las secciones arrastrando en la rueda (GamificaPro sdk/ordena.js; se guarda en
   * `stargate.modOrdenSesion`, por nombre, y su alumnado lo recibe por el tablero). Sin orden guardado, la clase sale EXACTAMENTE
   * como siempre. Con él, las diapositivas de cada sección van juntas en ese orden; la portada, al principio, y el ticket de salida,
   * «En directo» y «Hasta pronto», al final. Dentro del Genially en dos tramos (?tramo=), cada tramo ordena lo suyo.
   */
  function ordenGuardado(){
    var m=mazoDocente(); if(m&&Array.isArray(m.orden)) return m.orden.map(String);
    var S=st.ordenDelGrupo||(st.d&&st.d.modOrdenSesion)||{}, quien=String((!st.alumno&&st.miNombre)||st.profeMio||'').trim();
    return (quien&&Array.isArray(S[quien]))?S[quien]:[];
  }
  /**
   * 🔴 29-nov · EL OJO DE CADA DIAPOSITIVA Y LA VISTA PREVIA DE VERDAD (Norberto, preparando el tema 5: «las miniaturas son del tema 6…
   * Fíjate en DPG… cada diapo tiene un botón para ver u ocultar la diapo. Solo afecta a cada docente»). Las piezas son del motor
   * (GamificaPro sdk/mazo.js → GP.mazo.vistaPrevia, claves, ojo; sdk/notas.js → guardarOcultas: la misma ficha que DPG,
   * `mod_profes/stargate__<uid>.mazos.<sesión>.ocultas`, que las reglas ya dejan). Cada diapositiva de la clase lleva su clave única
   * (`oj`: «video», «video~2»…). Las que el docente oculta en «Configurar diapositivas» no salen en SU clase: ni al proyectar, ni en la
   * presentación de dos pantallas (van en su estado), ni a su alumnado que le sigue en directo (van en el mazo, `ojo`). El grupo y los
   * demás docentes, igual. En diferido (el recluta a su aire), todas. La portada no se oculta nunca.
   */
  var OJO={sigue:null, todasSecc:false, secc:null};
  var OJO_FIJAS={portada:'La portada va siempre', misionespecial:'La misión especial va siempre, mientras dure', embarque_portada:'La portada va siempre', semanas:'El índice va siempre'};
  function ojoOn(){ return !!(window.GP&&window.GP.mazo&&window.GP.mazo.claves); }
  function ocultasOjo(){
    if(!ojoOn()) return [];
    if(PRES) return Array.isArray(PZ.ojo)?PZ.ojo:[];
    if(st.alumno){ var m=mazoDocente(); return m&&Array.isArray(m.ojo)?m.ojo.map(String):[]; }
    var p=NOTAS.perfil, e=p&&p.mazos&&p.mazos[claveSes()];
    return window.GP.mazo.ocultas(e);
  }
  /** La clase con la clave de cada diapositiva; st.todas, entera (la rueda); y lo que se proyecta, sin las ocultas. */
  function conOjo(L){
    if(!ojoOn()) return L;
    var K=window.GP.mazo.claves(L); L.forEach(function(x,i){ x.oj=K[i]; });
    st.todas=L;
    var oc=ocultasOjo(); if(!oc.length) return L;
    var quedan=L.filter(function(x){ return OJO_FIJAS[x.k] || oc.indexOf(x.oj)<0; });
    return quedan.length?quedan:L.slice(0,1);
  }
  /** El ojo cambió (en la rueda, o el perfil desde otra pestaña): la misma diapositiva, si sigue. */
  function repintarOjo(){
    if(st.alumno||!st.slides.length) return;
    var sl=st.slides[st.i]; OJO.sigue=sl&&sl.oj||null; pintar();
  }
  var MINI_W=1200;
  /** La diapositiva de verdad, en pequeño (16:9): su HTML, sin vídeos incrustados ni ids, a escala y sin que se pueda tocar. */
  function miniaturaDe(sl, caja){
    if(!sl) return;
    var h=String(sl.html||'').replace(/<iframe\b[\s\S]*?<\/iframe>/gi,'<span class="sgm-hueco">▶</span>').replace(/<(video|audio)\b[\s\S]*?<\/\1>/gi,'')
      .replace(/\sid="[^"]*"/g,'').replace(/\sautofocus\b/g,'');
    caja.innerHTML='<div class="sgm-escala" inert aria-hidden="true"><div class="mazo sgm-mazo"><div class="lienzo">'+h+'</div></div></div>';
    var e=caja.firstChild, ajusta=function(){ var w=caja.clientWidth||caja.getBoundingClientRect().width; if(w) e.style.transform='scale('+(w/MINI_W)+')'; };
    ajusta(); if(window.ResizeObserver) new ResizeObserver(ajusta).observe(caja); else setTimeout(ajusta, 60);
  }
  function seccionTitulo(x){ var k=secDe(x), S=(window.SG_SECCIONES_SESION||[]).filter(function(y){ return y[0]===k; })[0]; return S?S[1]:''; }
  /** La clase entera, también con las secciones que ha quitado (para la miniatura de cada sección en la rueda). */
  function todasLasSecciones(){
    var clave=claveSes(); if(OJO.secc&&OJO.secc.clave===clave) return OJO.secc.L;
    var lista=semanas(), s=lista[st.sem-1]||lista[0], L=[];
    OJO.todasSecc=true;
    try{ L=st.act?construirActividad(st.act):st.pres&&hayPresentacion()?construirEmbarque(lista[0]||s,lista.length):construir(s,lista.length); }catch(e){ L=st.todas||[]; }
    finally{ OJO.todasSecc=false; }
    OJO.secc={clave:clave, L:L}; return L;
  }
  function opcionesSesion(){
    var o=[], hoy=Number(st.semHoy)||0;
    if(hayPresentacion()) o.push({v:'0', t:'La presentación de la asignatura'});
    semanas().forEach(function(x){
      var pl=Number(x.tema_n)?planeta(x.tema_n):null;
      o.push({v:String(x.sem), t:'Semana '+x.sem+(Number(x.tema_n)?' · Tema '+x.tema_n:'')+(pl?' · '+pl[1]:'')+(Number(x.sem)===hoy?' (esta semana)':'')});
      if(window.SG_SES_ACT) ACTS.forEach(function(a){ if(Number(a.sem)===Number(x.sem)) o.push({v:'a'+a.n, t:'La sesión de la Actividad '+a.n}); });
    });
    return o;
  }
  /** Lo que la rueda «Configurar diapositivas» necesita para enseñar ESTA clase de verdad (SG.CFGSESION, opción `diapos`). */
  function vistaRueda(){
    var M=window.GP&&window.GP.mazo, N=window.GP&&window.GP.notas;
    if(!M||!M.vistaPrevia||!ojoOn()||st.alumno||!st.todas||!st.todas.length) return null;
    if(N) oirPerfil();
    OJO.secc=null;   // (las miniaturas de las secciones, con lo último que haya llegado del grupo)
    var V={
      items:function(){ return (st.todas||[]).map(function(sl){ return { k:sl.oj||sl.k, titulo:sl.rot||sl.k, eti:seccionTitulo(sl), sl:sl }; }); },
      titulo:function(){ var o=opcionesSesion().filter(function(x){ return x.v===valorSesion(); })[0]; return o?o.t:''; },
      semanas:opcionesSesion(), valor:valorSesion,
      cambiar:function(v){ var mA=/^a\d$/.test(v); irASesion(mA?v:Number(v), 0); },
      miniatura:function(it, caja){ miniaturaDe(it.sl, caja); },
      miniSeccion:function(k, caja){ var sl=todasLasSecciones().filter(function(x){ return secDe(x)===k; })[0]; if(!sl) return false; miniaturaDe(sl, caja); return true; },
      ojo:{ ocultas:ocultasOjo, fijo:function(it){ return OJO_FIJAS[it.sl&&it.sl.k]||''; },
        alternar:function(it, oculta){
          if(!N||!N.guardarOcultas) return Promise.reject(new Error('esta página no puede guardarlo: recárgala'));
          if(!NOTAS.perfil) return Promise.reject(new Error('entra con tu cuenta de docente'));
          var ses=claveSes(), antes=(NOTAS.perfil.mazos||{})[ses], lista=M.ocultas(M.ocultar(antes, it.k, oculta));
          return N.guardarOcultas(ses, lista).then(function(l){
            // (la escucha del perfil suele llegar antes; si no, se pone aquí)
            if(JSON.stringify(ocultasOjo())!==JSON.stringify(l)){ var mz=Object.assign({}, NOTAS.perfil.mazos||{}); mz[ses]=Object.assign({}, antes||{}, {ocultas:l});
              NOTAS.perfil=Object.assign({}, NOTAS.perfil, {mazos:mz}); repintarOjo(); }
          });
        } },
      notas:N?{ ver:function(it){ var e=guionDe(it.sl); return { lineas:e.guion||[], propias:!!e.propio }; },
        guardar:function(it, lin){ return N.guardarMia(claveSes(), it.sl.k, lin, guionPorDefecto(it.sl)); },
        original:function(it){ return N.guardarMia(claveSes(), it.sl.k, [], guionPorDefecto(it.sl)); },
        puede:function(){ return !!NOTAS.perfil; }, html:function(lin){ return N.html(lin); } }:null,
      rejilla:null
    };
    OJO.vista=V; NOTAS.rueda=V;   // (el perfil cambia → V.rejilla.alDia(): el ojo y las notas, al día)
    return V;
  }
  function valorSesion(){ return st.act?'a'+st.act:st.pres?'0':String(st.sem); }
  /** 7-dic · el interruptor «Genially / Lecciones STARGATE» de la rueda (SG.CFGSESION, opción `presentacion`): solo quien puede elegir */
  function presentacionCfg(){
    var N=window.GP&&window.GP.notas; if(!puedeElegirLeccion()||!N||!N.guardarAjuste) return null;
    return { valor:function(){ return quiereLeccion()?'leccion':'genially'; },
      cambiar:function(v){
        if(!NOTAS.perfil) return Promise.reject(new Error('entra con tu cuenta de docente'));
        return N.guardarAjuste('presentacion', v==='leccion'?'leccion':null).then(function(){
          var mz=Object.assign({}, NOTAS.perfil.mazos||{}), t=Object.assign({}, mz._todas||{});
          if(v==='leccion') t.presentacion='leccion'; else delete t.presentacion;
          mz._todas=t; NOTAS.perfil=Object.assign({}, NOTAS.perfil, {mazos:mz}); OJO.secc=null; repintarOjo();
        });
      } };
  }
  var FIJAS_SESION=['portada','embarque_portada','ticket_form','directo','hasta'];
  function enSuOrden(todo){
    var O=window.GP&&window.GP.ordena, o=ordenGuardado();
    if(!O||!o.length) return todo;
    return O.aplicar(todo, secDe, o, { base:(window.SG_SECCIONES_SESION||[]).map(function(x){ return x[0]; }),
      fijo:function(x){ return FIJAS_SESION.indexOf(x.k)>=0; } });
  }
  /**
   * ════════ 🔴 23-sep · LA SEMANA 1: EL EMBARQUE ════════
   *
   * Norberto: «esa primera semana es la presentación de la asignatura junto con la primera parte del tema 1… Debes
   * empezar desde cero, explicando STARGATE, metiendo al estudiante en la narrativa… Enseñamos la nave, dejamos tiempo
   * para que se alisten… Para acabar esta parte proyectamos dentro de la presentación el ticket de salida… Después vamos a
   * Fôrge. Replantea cómo lo harías para tener ese efecto WOW». El guion es el del borrador que aprobó, y vive en
   * `_site_data.py` (SESION_EMBARQUE): aquí solo se monta cada pieza en su sitio y en su tiempo de la clase.
   */
  /** 24-sep · cada pieza del embarque, en una sala de la nave (assets/img/pres), muy apagada: el alumnado «embarca» de verdad. */
  function capaEscena(img){ return '<div class="dia-fondo" style="background-image:url(\'assets/img/pres/'+img+'.webp\')" aria-hidden="true"></div>'; }
  // 26-sep · la presentación de la asignatura es una sesión aparte (st.pres, ?pres=1); la semana 1 es una semana más
  function hayPresentacion(){ return (window.SG_EMBARQUE||[]).length>0; }
  function diaEmbarque(s){
    return {k:'embarque_portada', sec:'portada', rot:'Portada', html:
      '<div class="dia portada emb-portada"><div class="emb-fondo" aria-hidden="true"></div>'+cmdCuerpo('saludo', 'pt-cmd')
      +'<div class="txt"><div class="kicker">STARGATE · El embarque'+(st.nombre?' · '+esc(st.nombre):'')+'</div>'
      +'<h1>Bienvenidos a bordo de <span class="emb-nave">La Constancia</span></h1>'
      +'<p class="sub">La nave de STARGATE. Hoy embarcamos; la primera parada, <b>Fôrge</b>.</p>'
      +(!st.alumno&&st.per&&st.yo?'<p class="pt-chat"><button type="button" class="btn min" id="ses-chat">Copiar el enlace para el chat</button> <span class="small" id="ses-chat-m">Entran con su cuenta, fichan solos y ven esta presentación.</span></p>':'')
      +'</div></div>', montar: conRetrato(montarPortada)};
  }
  /**
   * 🔴 23-sep · CUATRO NOMBRES. Norberto: «Capitán de la Nave (es nuestro personaje), Comandante STARGATE (el docente de
   * cada grupo)… una cuarta ficha donde sí salga el avatar del docente con su nombre». El Capitán es el de los vídeos;
   * el Comandante es quien está en la sala, con el comandante que eligió y su nombre (el retrato, al vuelo si hace falta).
   */
  function diaNombres(){
    var cap=elComandante();
    var tarjeta=function(img, cls, nom, txt, extra){ return '<figure class="emb-c'+(cls?' '+cls:'')+'"><img src="'+img+'" alt="" loading="lazy"'+(extra||'')+'>'
      +'<figcaption><b>'+nom+'</b><span>'+txt+'</span></figcaption></figure>'; };
    return {k:'embarque_nombres', sec:'embarque', rot:'Quiénes somos', html:
      '<div class="dia emb con-fondo">'+capaEscena('puente')+'<div class="kicker">La tripulación de La Constancia</div><h2>Cuatro nombres, y ya está</h2>'
      +'<div class="emb-tres emb-cuatro">'
      +tarjeta('assets/img/personajes/nebula.png','', 'NEBULA', 'La inteligencia de la nave. Os guía y os presenta cada cosa nueva en vuestra Nave.')
      +tarjeta('assets/img/personajes/vaeon.png','', 'La Estática · Vaeon', 'La amenaza: donde entra, nadie crea ni comparte. No se le gana disparando: se le gana <b>dejando constancia</b>.')
      +tarjeta('assets/img/capitan/saluda.png','', 'Capitán de la Nave', 'El veterano al mando de La Constancia. Os da las órdenes de cada misión en los vídeos.')
      +tarjeta(window.SG.avatarComandante(window.SG.claveComandante(st.d, cap)),'cmd', 'Comandante STARGATE',
        (cap?'<b>'+esc(cap.replace(/^comandante\s+/i,''))+'</b>, vuestro docente. ':'Vuestro docente. ')+'Firma la orden de cada semana, valida vuestros retos y os ve en directo.', ' data-retrato')
      +'</div></div>', montar: function(el){ retratoAlVuelo(el); return null; }};
  }
  function diaViaje(){
    var P=window.SG_PLANETAS||[];
    return {k:'embarque_viaje', sec:'embarque', rot:'El viaje', html:
      '<div class="dia emb con-fondo">'+capaEscena('perfil_en_vuelo')+'<div class="kicker">El viaje</div><h2>Ocho planetas, ocho temas</h2>'
      +'<p class="sub">Cada planeta <b>es</b> un tema del curso. En cada uno se quedó alguien de la Tripulación Cero: recuperarlo es vuestra misión.</p>'
      +'<div class="emb-planetas">'+P.map(function(p,i){
          return '<div class="emb-pl" style="--i:'+i+'"><img src="assets/img/planetas/'+esc(p[0])+'.png'+(window.SG_IMGV||'')+'" alt="" loading="lazy">'
            +'<b>'+esc(p[1])+'</b><span>'+esc(p[2])+'</span></div>'; }).join('')+'</div></div>'};
  }
  function diaSemanaTipo(){
    var paso=function(n, t, x){ return '<li style="--i:'+n+'"><b>'+t+'</b><span>'+x+'</span></li>'; };
    return {k:'embarque_semana', sec:'embarque', rot:'Cada semana', html:
      '<div class="dia emb con-fondo">'+capaEscena('pasillo')+'<div class="kicker">Cómo funciona</div><h2>Así es una semana a bordo</h2>'
      +'<ol class="emb-pasos">'
      +paso(0,'La sesión en directo','Esta: la historia, el tema y las misiones de la semana.')
      +paso(1,'Los retos','Dos por tema, los dos prácticos. El <b>relámpago</b> se hace aquí, en clase, en quince minutos (o después, cuando tú quieras), y recupera a un tripulante; el <b>reto principal</b>, en casa, deja una pieza en tu Bitácora.')
      +paso(2,'Tu Nave','Los registras tú, con el enlace de lo que has hecho. Sin tope: cada cual a su ritmo, pensado para quien trabaja.')
      +paso(3,'El ticket de salida','Al acabar cada tema, dos minutos y sin tu nombre. Lo que digáis sale en la clase siguiente.')
      +'</ol></div>'};
  }
  function diaNota(){
    // 🔴 28-sep · en PUA no hay examen (Norberto): la evaluación continua es el 100 % y no sale la barra del examen
    var pua=st.tipo==='PUA', E=window.SG_EVALUACION||[], NF=(pua?window.SG_NOTA_FINAL_PUA:window.SG_NOTA_FINAL)||null,
        EX=pua?window.SG_EVALUACION_EXAMEN_PUA:window.SG_EVALUACION_EXAMEN;
    // 26-sep · con las fechas de ESTE grupo (Norberto: «a mano… la información de puntuaciones y fechas»)
    var fechaDe=function(nombre){ var m=String(nombre).match(/^Actividad\s*(\d)/); if(!m) return ''; var a=ACTS.filter(function(x){ return String(x.n)===m[1]; })[0];
      return a?fechaEntrega(a):''; };
    return {k:'embarque_nota', sec:'embarque', rot:'Lo que puntúa', html:
      '<div class="dia emb con-fondo">'+capaEscena('hangar')+'<div class="kicker"><img class=ico src=assets/img/iconos/p/notas.png alt> La nota</div><h2>Lo que cuenta para tu nota</h2>'
      // 28-sep · el reparto de la nota final (Norberto): 40 % la evaluación continua (esto, sobre 10) y 60 % el examen
      +(NF?'<div class="emb-reparto"><div class="emb-rp cont" style="flex:'+NF.continua+'"><b>'+NF.continua+' %</b><span>Evaluación continua<small>actividades, tests de tema y asistencia (sobre 10, abajo)'+(NF.examen?'':' · sin examen final')+'</small></span></div>'
        +(NF.examen?'<div class="emb-rp exa" style="flex:'+NF.examen+'"><b>'+NF.examen+' %</b><span>Examen final<small>en la semana de exámenes</small></span></div>':'')+'</div>':'')
      +'<div class="emb-nota">'+E.map(function(x,i){ var f=fechaDe(x[0]);
          return '<div class="emb-n'+(/^Actividad/.test(x[0])?' act':'')+'" style="--i:'+i+'"><b>'+esc(x[1])+'</b><span><em>'+esc(x[0])+'</em>'+esc(x[2])
            +(f?'<i class="emb-fecha">Entrega: '+esc(f)+', 23:59</i>':'')+'</span></div>'; }).join('')+'</div>'
      +'<p class="emb-ojo">Los <b>retos no puntúan</b>: son el camino. Muchos dejan hecho un trozo de una actividad, y quien los hace llega a la entrega con la mitad resuelta.</p>'
      +(EX?'<p class="sub">'+esc(EX)+'</p>':'')
      +'</div>'};
  }
  /**
   * 🔴 5-oct · LA NOTA, CON UN EJEMPLO, EN UNA RUEDA. Norberto: «una gráfica circular que se llene con cada nota hasta llegar
   * al 100 %… con un ejemplo real: si sacas un 4 en esta actividad, un 3 en esta, haces x tests y en el examen un 9, tu nota
   * sería…». La rueda es la nota final sobre 10 y cada parte ocupa lo que pesa; con cada → se llena una (las cifras, del
   * build: SG_NOTA_EJEMPLO, de ACTIVIDADES, EVALUACION y NOTA_FINAL). El último →: «¿y sin portfolio?».
   */
  var NX_COL={act:'#f5b043', act2:'#ffd98a', test:'#37e0ec', asis:'#b49bff', exa:'#6ee7a0'};
  function nxN(x){ return String(Math.round(x*100)/100).replace('.',','); }
  /** 5-oct · los números que se proyectan suben solos hasta su valor (dec: decimales; sin «menos movimiento»). */
  function reduceMov(){ return !!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function contar(el, meta, dec){
    if(!el) return; dec=dec||0; var f=function(v){ return (dec?v.toFixed(dec):String(Math.round(v))).replace('.',','); };
    var de=Number(el.getAttribute('data-ahora'))||0, t0=performance.now(); el.setAttribute('data-ahora', meta); cancelAnimationFrame(el._raf||0);
    if(reduceMov()){ el.textContent=f(meta); return; }
    (function paso(t){ var k=Math.min(1,(t-t0)/900); el.textContent=f(de+(meta-de)*(1-Math.pow(1-k,3))); if(k<1) el._raf=requestAnimationFrame(paso); })(t0);
  }
  function contarTodo(root){ Array.prototype.forEach.call(root.querySelectorAll('[data-cuenta]'),function(x){ contar(x, Number(x.getAttribute('data-cuenta'))||0, Number(x.getAttribute('data-dec'))||0); }); }
  function diaNotaEjemplo(){
    var D=(window.SG_NOTA_EJEMPLO||{})[st.tipo==='PUA'?'PUA':'REGULAR']; if(!D||!D.filas||!D.filas.length) return null;
    var R=80, C=2*Math.PI*R, G=1.6, cum=0, arcos='', filas='', nA=0, N=D.filas.length;
    D.filas.forEach(function(f,i){
      var col=f.c==='act'?(nA++?NX_COL.act2:NX_COL.act):NX_COL[f.c], ini=cum/10*C, len=f.max/10*C, ll=Math.max(0, f.val/10*C-G);
      var circ=function(cl, extra){ return '<circle class="'+cl+'" cx="100" cy="100" r="'+R+'"'+extra+'/>'; };
      arcos+=circ('nx-pista', ' stroke="'+col+'" stroke-dasharray="'+Math.max(0,len-G).toFixed(2)+' 600" stroke-dashoffset="'+(-ini).toFixed(2)+'"')
        +circ('nx-f', ' data-f="'+(i+1)+'" stroke="'+col+'" style="--l:'+ll.toFixed(2)+'" stroke-dashoffset="'+(-ini).toFixed(2)+'"');
      if(f.ep) arcos+=circ('nx-ep', ' data-f="'+(N+1)+'" stroke-dasharray="'+Math.max(0,f.ep/10*C-G).toFixed(2)+' 600" stroke-dashoffset="'+(-(ini+(f.val-f.ep)/10*C)).toFixed(2)+'"');
      filas+='<li class="nx-fila" data-f="'+(i+1)+'" data-v="'+f.val+'" style="--c:'+col+'"><i></i><div><b>'+esc(f.t)+'</b><span>'+esc(f.d)+'</span></div><em>'+esc(f.vt)+'</em></li>';
      cum+=f.max;
    });
    filas+='<li class="nx-fila nx-sinep" data-f="'+(N+1)+'" data-v="'+(-D.perdidoEP)+'" style="--c:#ff5d6c"><i></i><div><b>¿Y sin portfolio?</b><span>Es el '+D.pesoEP
      +' % de cada actividad: aunque no es obligatorio, sin él se pierde esto</span></div><em>−'+nxN(D.perdidoEP)+'</em></li>';
    var exa=D.filas.filter(function(f){ return f.c==='exa'; })[0]||{val:0};
    var cuenta=D.we?'Evaluación continua: <b>'+nxN(D.continua)+'</b> sobre 10 × '+D.wc+' % = <b>'+nxN(D.continua*D.wc/100)+'</b> · Examen: <b>'+nxN(exa.val*100/D.we)+'</b> × '+D.we+' % = <b>'+nxN(exa.val)+'</b> → <b>'+nxN(D.total)+'</b>'
      :'Sin examen final: la evaluación continua es <b>toda la nota</b> ('+nxN(D.continua)+' sobre 10)';
    return {k:'embarque_nota_ej', sec:'embarque', rot:'Tu nota, un ejemplo', frag:N+1, montar:montarNotaEjemplo, html:
      '<div class="dia emb con-fondo">'+capaEscena('hangar')+'<div class="kicker"><img class=ico src=assets/img/iconos/p/notas.png alt> La nota, con un ejemplo</div>'
      +'<h2>¿Qué nota sacarías?</h2>'
      +'<div class="nx"><div class="nx-rueda"><svg viewBox="0 0 200 200" role="img" aria-label="La nota final sobre 10, llenándose parte a parte">'+arcos+'</svg>'
      +'<div class="nx-centro" aria-live="polite"><b class="nx-tot">0</b><span>de 10</span><small class="nx-lbl">tu nota final</small></div></div>'
      +'<div><ol class="nx-filas">'+filas+'</ol><p class="nx-cuenta" data-f="'+N+'">'+cuenta+'</p></div></div></div>'};
  }
  function montarNotaEjemplo(el){
    var tot=el.querySelector('.nx-tot'), lbl=el.querySelector('.nx-lbl'); if(!tot) return null;
    var ahora=0, raf=0, reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
    function calc(){
      var meta=0, sin=false;
      Array.prototype.forEach.call(el.querySelectorAll('.nx-fila.on'),function(x){ meta+=Number(x.getAttribute('data-v'))||0; if(x.classList.contains('nx-sinep')) sin=true; });
      lbl.textContent=sin?'sin portfolio':'tu nota final'; lbl.classList.toggle('sin', sin);
      cancelAnimationFrame(raf); var de=ahora, t0=performance.now();
      if(reduce){ ahora=meta; tot.textContent=nxN(meta); return; }
      (function paso(t){ var k=Math.min(1,(t-t0)/900), e=1-Math.pow(1-k,3); ahora=de+(meta-de)*e; tot.textContent=nxN(ahora); if(k<1) raf=requestAnimationFrame(paso); })(t0);
    }
    var ob=new MutationObserver(calc); ob.observe(el,{subtree:true, attributes:true, attributeFilter:['class']});
    calc();
    return function(){ ob.disconnect(); cancelAnimationFrame(raf); };
  }
  /**
   * 🔴 26-sep · LA PRESENTACIÓN DE LA ASIGNATURA: LO OFICIAL, ANTES QUE EL JUEGO. Norberto: «aislar la sesión 1
   * (presentación)… con la información de puntuaciones y fechas… STARGATE es totalmente voluntario… la asistencia (la que
   * cuenta para nota) y las actividades 1 y 2 se entregan por la plataforma UNIR… las dudas, en el foro de UNIR… los
   * planetas, qué se trabaja en cada uno, en 3 bloques». Todas las fechas salen del calendario de ESTE grupo.
   */
  var MESES_L=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  var DIAS_L=['domingo','lunes','martes','miércoles','jueves','viernes','sábado'];
  function lunesDe(sem){ var S=window.SGSEMANAS; if(!S||!st.inicio) return null; try{ return S.fecha(S.inicioDeSemana(st.inicio, sem, st.pausas||[])); }catch(e){ return null; } }
  function fechaEntrega(a){
    if(!(window.SG&&window.SG.entregaDe)||!st.inicio) return '';
    var e=window.SG.entregaDe(a, st.inicio, st.pausas, lunesDe(1)); return e?e.texto:'';
  }
  function semanasEnLetra(){
    var n=Number((window.SG_SEMANAS_PER||{})[st.tipo==='PUA'?'PUA':'REGULAR'])||0;
    var L={6:'Seis',7:'Siete',8:'Ocho',9:'Nueve',10:'Diez',11:'Once',12:'Doce',13:'Trece',14:'Catorce',15:'Quince',16:'Dieciséis'};
    return n?(L[n]||String(n))+' semanas':'Unas semanas';
  }
  function diaAsignatura(){
    return {k:'asig_portada', sec:'embarque', rot:'La asignatura', montar:conRetrato(montarPortada), html:
      '<div class="dia portada asig-portada con-fondo">'+capaEscena('ocho_mundos')+cmdCuerpo('saludo', 'pt-cmd')
      +'<div class="txt"><div class="kicker">Sesión 1 · Presentación de la asignatura'+(st.nombre?' · '+esc(st.nombre):'')+'</div>'
      +'<h1>'+esc(window.SG_ASIGNATURA||'La asignatura')+'</h1>'
      // 28-sep · las semanas, del tipo de grupo (SEMANAS_PER): un PUA no dura quince
      +'<p class="sub">'+semanasEnLetra()+', <b>ocho temas</b> en tres bloques y <b>dos actividades</b>. Hoy, cómo funciona todo; en la sesión 2 empezamos.</p>'
      +(!st.alumno&&st.per&&st.yo?'<p class="pt-chat"><button type="button" class="btn min" id="ses-chat">Copiar el enlace para el chat</button> <span class="small" id="ses-chat-m">Entran con su cuenta, fichan solos y ven esta presentación.</span></p>':'')
      +'</div></div>'};
  }
  function diaBloque(n){
    var B=(window.SG_BLOQUES||[])[Number(n)-1]; if(!B) return null;
    var T=window.SG_TEMARIO||{}, L=semanas();
    var tarjetas=B[1].map(function(t){
      var pl=planeta(t)||[], tm=T[String(t)]||['',''], ss=L.filter(function(x){ return Number(x.tema_n)===t; }), f=ss.length?lunesDe(ss[0].sem):null;
      var cuando=!ss.length?'':(ss.length>1?'Semanas '+ss[0].sem+' y '+ss[ss.length-1].sem:'Semana '+ss[0].sem)+(f?' · desde el '+f.getDate()+' de '+MESES_L[f.getMonth()]:'');
      return '<article class="asig-t">'+(pl[0]?'<img src="assets/img/planetas/'+esc(pl[0])+'.png'+(window.SG_IMGV||'')+'" alt="">':'')
        +'<div><p class="asig-t-k">Tema '+t+(pl[1]?' · '+esc(pl[1]):'')+'</p><h3>'+esc(tm[0])+'</h3><p>'+esc(tm[1])+'</p>'
        +(cuando?'<p class="asig-t-c">'+esc(cuando)+'</p>':'')+'</div></article>';
    }).join('');
    return {k:'asig_bloque', sec:'embarque', rot:'Bloque '+n, html:
      '<div class="dia emb asig-bloque con-fondo">'+capaEscena('ocho_mundos')+'<div class="kicker">La asignatura · bloque '+n+' de '+(window.SG_BLOQUES||[]).length+'</div>'
      +'<h2>'+esc(B[0])+'</h2><p class="sub">'+esc(B[2])+'</p><div class="asig-ts n'+B[1].length+'">'+tarjetas+'</div></div>'};
  }
  function diaUnir(){
    var fx=lunesDe(16); if(fx) fx.setDate(fx.getDate()+6);   // los tests: hasta el domingo de la semana de exámenes
    var fila=function(v, tit, txt, act){ return '<div class="emb-n'+(act?' act':'')+'"><b>'+v+'</b><span><em>'+tit+'</em>'+txt+'</span></div>'; };
    var acts=ACTS.map(function(a){ var f=fechaEntrega(a);
      return fila(esc(a.puntos), 'Actividad '+a.n, 'Se entrega en la <b>plataforma de UNIR</b>'+(f?': <b>'+esc(f)+'</b>, hasta las 23:59':'')+'.', true); }).join('');
    return {k:'asig_unir', sec:'embarque', rot:'En UNIR', html:
      '<div class="dia emb con-fondo">'+capaEscena('hangar')+'<div class="kicker"><img class=ico src=assets/img/iconos/p/notas.png alt> Lo que se evalúa</div>'
      +'<h2>Todo lo evaluable, por la plataforma de UNIR</h2>'
      +'<div class="emb-nota asig-unir">'
      +fila('0,6', 'La asistencia que cuenta para nota', 'Tres clases en directo, <b>0,2 cada una</b>. La registra la <b>plataforma de UNIR</b> al conectarte a la clase: la llamada a filas de STARGATE es del juego, da xp y no nota.')
      +acts
      +fila('0,8', 'Los tests de tema', 'Uno por tema, 0,1 cada uno, en la <b>plataforma de UNIR</b>'+(fx&&st.tipo!=='PUA'?', hasta el <b>'+DIAS_L[fx.getDay()]+' '+fx.getDate()+' de '+MESES_L[fx.getMonth()]+'</b>':'')+'.')
      +'</div><p class="emb-ojo">En STARGATE solo registráis vuestros retos. <b>La nota la pone UNIR</b>, con lo que entregáis allí.</p></div>'};
  }
  function diaDudas(){
    return {k:'asig_dudas', sec:'embarque', rot:'Las dudas', html:
      '<div class="dia emb con-fondo">'+capaEscena('puente')+'<div class="kicker"><img class=ico src=assets/img/iconos/p/mensaje.png alt> Las dudas</div>'
      +'<h2>¿Dudas? Al foro de la asignatura</h2>'
      +'<p class="sub">En la <b>plataforma de UNIR</b>: lo que preguntas ayuda a toda la clase, y la respuesta se queda para quien venga detrás.</p>'
      +'<ol class="emb-pasos asig-dudas">'
      +'<li><b>De la asignatura</b><span>Los temas, las actividades, las fechas, las notas: <b>el foro de UNIR</b>.</span></li>'
      +'<li><b>De STARGATE</b><span>Tu Nave, un reto que no se registra, algo que no funciona: el botón <b>«Pregunta a NEBULA»</b> de tu Nave, abajo a la derecha. Contesta al momento y, si no lo sabe, se lo pasa al Mando.</span></li>'
      +'</ol></div>'};
  }
  function diaVoluntario(){
    return {k:'asig_voluntario', sec:'embarque', rot:'Voluntario', html:
      '<div class="dia emb asig-vol con-fondo">'+capaEscena('puente')+'<img class="asig-vol-neb" src="assets/img/personajes/nebula.png" alt="">'
      +'<div class="asig-vol-t"><div class="kicker">Y ahora, el juego</div><h2>STARGATE es voluntario</h2>'
      +'<p class="sub">Es una forma de vivir <b>en primera persona</b> lo que es una gamificación: la misma que después podréis diseñar para vuestras aulas.</p>'
      +'<ol class="emb-pasos">'
      +'<li><b>Sin penalización</b><span>Seguirla o no, no resta nada. La nota es la de UNIR.</span></li>'
      +'<li><b>A vuestro ritmo</b><span>Entráis cuando queráis y hacéis lo que os sirva.</span></li>'
      +'<li><b>Con ventaja</b><span>Los retos os dejan hecha media actividad.</span></li>'
      +'</ol></div></div>'};
  }

  function diaBitacora(){
    var pl=window.SG_PLANTILLA_EP||'', A=window.SG_ACTIVIDADES||[];
    return {k:'embarque_bitacora', sec:'embarque', rot:'La Bitácora', html:
      '<div class="dia emb con-fondo">'+capaEscena('sala_bitacora')+'<div class="kicker"><img class=ico src=assets/img/iconos/p/libro.png alt> El arma de esta guerra</div>'
      +'<h2>La Bitácora Estelar <u>es</u> vuestro ePortfolio</h2>'
      +'<p class="sub">No es un adorno: <b>es lo que se evalúa</b>. Se abre la semana que viene, con el primer reto principal («La Bitácora en marcha»), y se publica al final del viaje.</p>'
      +'<div class="emb-bit"><div><b>Cada página, igual</b><ol><li>La <b>evidencia</b>: lo que has creado</li><li>El <b>contexto</b>: para quién y para qué</li>'
      +'<li>La <b>reflexión</b>: qué aprendiste</li><li>La <b>autoevaluación</b>: qué mejorarías</li></ol></div>'
      +'<div><b>Qué acaba dentro</b><ul>'+A.map(function(a){ return '<li><b>Actividad '+esc(String(a.n))+'</b>: su página vale el 20 % de su nota</li>'; }).join('')
      +'<li><b>Tres hazañas</b> de tus retos: el videotutorial, la microgamificación y una a tu elección</li></ul></div></div>'
      +(pl?'<p class="emb-cta"><a class="btn primary" href="'+esc(pl)+'" target="_blank" rel="noopener"><img class=ico src=assets/img/iconos/p/varios.png alt> La plantilla de la Bitácora, en Genially ↗</a></p>':'')
      +'</div>'};
  }
  /**
   * ¡Alistaos!, en directo: el código grande y cuántos hay ya a bordo, con sus caras apareciendo. El grupo se pide otra
   * vez cada quince segundos (lo que deja el tablero público, que guarda su copia medio minuto).
   */
  function diaAlistaos(){
    var d=diaUnete();
    d.k='alistaos'; d.rot='¡Alistaos!';
    d.html=d.html.replace('<div class="kicker"><img class=ico src=assets/img/iconos/p/gente.png alt> Primeras semanas</div><h2>Únete a la tripulación</h2>',
      '<div class="kicker"><img class=ico src=assets/img/iconos/p/gente.png alt> Ahora mismo, en clase</div><h2>¡Alistaos!</h2>')
      .replace('</div></div>', '<div class="emb-abordo" id="ses-abordo" aria-live="polite"></div></div></div>');
    var montarU=d.montar;
    d.montar=function(el){
      var parar=montarU(el), vivo=true, caja=el.querySelector('#ses-abordo');
      var pinta=function(){ if(!vivo||!caja) return; var V=vivos();
        caja.innerHTML='<b>'+V.length+'</b> '+(V.length===1?'recluta a bordo':'reclutas a bordo')
          +'<div class="ses-caras mini">'+V.slice(-24).map(function(p){ return '<figure>'+cara(p)+'</figure>'; }).join('')+'</div>'; };
      pinta();
      var t=setInterval(function(){ refrescarTablero().then(function(ok){ if(ok) pinta(); }); }, 15000);
      return function(){ vivo=false; clearInterval(t); if(typeof parar==='function') parar(); };
    };
    return d;
  }
  function construirEmbarque(s, n){
    var VI=window.SG_VIDEOS||{}, out=[], hay=function(x){ return x; };
    (window.SG_EMBARQUE||[]).forEach(function(pz){
      var pieza=pz[0], arg=pz[1], t=pz[2]||'ap', add=function(x){ if(x){ (Array.isArray(x)?x:[x]).forEach(function(y){ if(y){ y.t=t; out.push(y); } }); } };
      if(pieza==='portada_asig') add(diaAsignatura());
      else if(pieza==='bloque') add(diaBloque(arg));
      else if(pieza==='unir') add(diaUnir());
      else if(pieza==='dudas') add(diaDudas());
      else if(pieza==='voluntario') add(diaVoluntario());
      else if(pieza==='video'){ var v=VI[arg]; if(v) add(Object.assign(diaVideo([v,''], 0, arg==='trailer'?'Luces fuera':arg==='t1i'?'Rumbo al planeta':'Para empezar', arg==='trailer'?'El tráiler':arg==='t1i'?'Rumbo al planeta':''), {sec:'videos'})); }
      else if(pieza==='portada') add(diaEmbarque(s));
      else if(pieza==='mensaje') add(diaForo(s));
      else if(pieza==='nombres') add(diaNombres());
      else if(pieza==='viaje') add(diaViaje());
      else if(pieza==='semana') add(diaSemanaTipo());
      else if(pieza==='nota') add(diaNota());
      else if(pieza==='nota_ejemplo') add(diaNotaEjemplo());
      else if(pieza==='bitacora') add(diaBitacora());
      else if(pieza==='nave') add(diapositivasNuevas(s));
      else if(pieza==='plantilla') add(diaPlantilla('embarque'));
      else if(pieza==='alistaos'){ if(st.per && comoDocente()) add(diaAlistaos()); }
      else if(pieza==='llamada'){ if(st.per) add(diaLlamada()); }
      else if(pieza==='ticket') add(diaTicketForm(s, arg));
      else if(pieza==='forge') add(diaPortada(s, n));
      else if(pieza==='despegue'){
        {
          var panel=panelDelMazo(!EMBED || VENTANA || DIFERIDO);
          if(panel) add({k:'genially', rot:'El despegue', html:'<div class="dia genially"><iframe src="'+esc(panel)+'" title="Panel de control de la clase" loading="lazy" allowfullscreen allow="fullscreen"></iframe></div>'});
        }
      }
      else if(pieza==='pregunta') add(diasPregunta(s));
      else if(pieza==='retos') add(diaRetosSemana(s));
      else if(pieza==='hasta') add(diaHastaPronto(false, arg));
      else if(pieza==='ruta') add(diaRuta(arg));
      else if(pieza==='misiones') add(diasMisiones(s));
    });
    out=out.filter(hay);
    var todo = TRAMO==='ap' ? out.filter(function(x){ return x.t==='ap'; }) : TRAMO==='ci' ? out.filter(function(x){ return x.t==='ci'; }) : out;
    if(!comoDocente()) todo=todo.filter(function(x){ return x.k!=='simulacro'; });
    if(DIFERIDO) todo=todo.filter(function(x){ return SOLO_EN_DIRECTO.indexOf(x.k)<0; });   // (en diferido no se ficha ni se alista)
    var off=apagadasEn(s);
    if(off.length){ var quedan=todo.filter(function(x){ return off.indexOf(secDe(x))<0; }); todo=quedan.length?quedan:[todo[0]]; }
    return todo.length?enSuOrden(todo):[diaEmbarque(s)];
  }
  /**
   * 🔴 26-sep · LA SESIÓN DE CADA ACTIVIDAD (sesion.html?act=1 / ?act=2). Norberto: «en la semana que toquen, quiero una sesión
   * tanto para el estudiante como para el docente explicando la actividad. Usa a NEBULA, el Capitán y el Comandante para
   * explicar lo más importante. Debe quedar muy claro… separarlas de los temas… que el estudiante la pueda ver en diferido…
   * las rúbricas… una versión reducida e interactiva para que sepan exactamente lo que necesitan para tener un 10».
   * El Capitán presenta la misión y el calendario; NEBULA guía el ejemplo resuelto, el ePortfolio y lo que más se olvida; el
   * Comandante (el del docente) explica la rúbrica y despide. Todo sale de SG_SES_ACT (_site_data.SESION_ACTIVIDAD) y de
   * SG_ACTIVIDADES; las fechas, del calendario del grupo.
   */
  function actN(n){ return ACTS.filter(function(x){ return Number(x.n)===Number(n); })[0]||null; }
  // 26-sep · lo que da un reto: [insignias, xp] (SG_RETO_PREMIO, del catálogo; SG_RETOS aquí solo lleva id y nombre)
  function premioDe(id){ return (window.SG_RETO_PREMIO||{})[id]||[[],0]; }
  function misHechos(){
    if(!st.alumno||!st.ficha) return null;
    var r=((st.d&&st.d.reclutas)||[]).filter(function(x){ return x.fid===st.ficha; })[0];
    return r?(r.hechos||[]):null;
  }
  function capitan(pose, cls){ return '<img class="ac-cap'+(cls?' '+cls:'')+'" src="assets/img/capitan/'+pose+'.png" alt="">'; }
  function listaAc(xs){ return '<ul class="ac-lista">'+(xs||[]).map(function(x){ return '<li>'+fuerte(x)+'</li>'; }).join('')+'</ul>'; }
  function construirActividad(n){
    var a=actN(n), D=(window.SG_SES_ACT||{})['a'+n]; if(!a||!D) return [diaHastaPronto()];
    var pl=PLAN.filter(function(p){ return p[1]===a.planeta; })[0]||[], t=[a.reto, '', premioDe(a.reto)[0], premioDe(a.reto)[1]];
    var e=window.SG&&window.SG.entregaDe&&st.inicio&&st.tipo!=='PUA'?window.SG.entregaDe(a, st.inicio, st.pausas):null;
    var X={a:a, D:D, pl:pl, ins:t[2]||[], xp:Number(t[3])||0, e:e, fin:e?e.fecha.getTime():0};
    var out=[diaActPortada(X)];
    var V=(window.SG_VIDEOS||{})[a.video]; if(V) out.push(diaVideo([V,''], 0, 'La misión, en vídeo', 'El vídeo'));
    out.push(diaActMision(X), diaActEntrega(X));
    (n===1?[diaActPlan, diaActImagen, diaActTecnica, diaActReflexiva, diaActEnunciado]
          :[diaActContexto, diaActMatriz, diaActFicha, diaActPaisaje, diaActIA]).forEach(function(f){ out.push(f(X)); });
    out.push(diaActRetos(X), diaActPortfolio(X), diaActCapturas(X), diaActErrores(X), diaActRubrica(X), diaActCalendario(X), diaActCierre(X));
    return out.filter(Boolean).map(function(x){ x.sec=x.sec||'actividad'; x.t='ap'; return x; });
  }
  function actKicker(X, que){ return '<div class="kicker">Actividad '+X.a.n+' · '+que+'</div>'; }
  function diaActPortada(X){
    var BN=window.SG_BADGE_NAMES||{};
    return {k:'act_portada', rot:'Actividad '+X.a.n, montar:relojVivo, html:
      '<div class="dia ac-portada con-fondo">'+(X.pl[0]?'<img class="ac-pl" src="assets/img/planetas/'+esc(X.pl[0])+'.png'+(window.SG_IMGV||'')+'" alt="">':'')
      +'<div class="ac-txt"><div class="kicker">Misión mayor '+esc(X.a.orden)+' · Planeta '+esc(X.a.planeta)+'</div>'
      +'<h1>Actividad '+X.a.n+'</h1><p class="ac-tit">'+esc(X.a.titulo)+'</p><p class="sub"><i>«'+esc(X.a.lema)+'.»</i></p>'
      +'<div class="ac-datos"><span class="ac-d"><b>'+esc(X.a.puntos)+'</b> de los 10 puntos</span>'
      +'<span class="ac-d">Se entrega en la <b>plataforma de UNIR</b>'+(X.e?': <b>'+esc(X.e.texto)+'</b>, 23:59':'')+'</span></div>'
      +(X.fin?'<div class="re-reloj ac-reloj" data-fin="'+X.fin+'" role="timer"><span class="rr-cs" aria-hidden="true">'+window.SG.relojHtml(X.fin)+'</span></div>':'')
      +'</div>'
      +(X.ins.length?'<div class="ac-ins">'+X.ins.map(function(i,k){ return '<figure class="'+(k?'ac-ins-o':'ac-ins-g')+'"><img src="assets/img/insignias/'+esc(i)+'.webp" alt=""><figcaption>'+esc(BN[i]||'')+'</figcaption></figure>'; }).join('')
        +'<small>al registrarla en tu Nave · +'+X.xp+' xp</small></div>':'')
      +'</div>'};
  }
  function relojVivo(el){
    var r=el.querySelector('.re-reloj .rr-cs'); if(!r) return null;
    var f=Number(el.querySelector('.re-reloj').getAttribute('data-fin'));
    var tt=setInterval(function(){ r.innerHTML=window.SG.relojHtml(f); el.querySelector('.re-reloj').classList.toggle('ultimo', f-Date.now()<86400e3); }, 1000);
    return function(){ clearInterval(tt); };
  }
  function diaActMision(X){
    return {k:'act_mision', rot:'La misión', html:
      '<div class="dia ac-mision con-fondo">'+capaEscena('puente')+capitan('senala')
      +'<div class="ac-mision-t">'+actKicker(X, 'El Capitán')+'<h2>'+esc(X.D.mision[0])+'</h2>'
      +'<blockquote class="ac-bocadillo">'+fuerte(X.D.mision[1])+'</blockquote>'
      +'<div class="ac-objetivo"><b>Lo que vas a hacer</b><p>'+fuerte(X.D.objetivo)+'</p></div></div></div>'};
  }
  function diaActEntrega(X){
    var ep=window.SG_PLANTILLA_EP||'', mz=(window.SG_MATRIZ||{}).plantilla||'';
    return {k:'act_entrega', rot:'Qué entregas', html:
      '<div class="dia emb ac-entrega con-fondo">'+capaEscena('hangar')+actKicker(X, 'Qué entregas')
      +'<h2>Dos piezas, en la plataforma de UNIR</h2>'
      +'<div class="ac-dos"><section class="ac-caja pdf"><p class="ac-pct"><b>80 %</b> El documento (PDF)</p>'+listaAc(X.D.pdf)+'</section>'
      +'<section class="ac-caja ep"><p class="ac-pct"><b>20 %</b> Tu ePortfolio</p>'+listaAc(X.D.portfolio)+'</section></div>'
      +'<p class="ac-links">'+(ep?'<a class="btn min" href="'+esc(ep)+'" target="_blank" rel="noopener">Plantilla del ePortfolio ↗</a>':'')
      +(X.a.n===2&&mz?'<a class="btn min" href="'+esc(mz)+'" target="_blank" rel="noopener">Plantilla de la matriz ↗</a>':'')
      +'<a class="btn min" href="guia-recluta.html#docs" target="_blank" rel="noopener">Enunciado y rúbrica ↗</a></p></div>'};
  }
  // ── Actividad 1 · paso a paso, con el ejemplo de Pilar
  function nebulaDice(txt){ return '<div class="ac-neb"><img src="assets/img/personajes/nebula.png" alt=""><p><b>NEBULA:</b> '+txt+'</p></div>'; }
  function diaActPlan(X){
    var E=X.D.ejemplo;
    return {k:'act_plan', rot:'1 · Planifica', html:
      '<div class="dia emb ac-paso con-fondo">'+capaEscena('mesa_plan')+actKicker(X, 'Paso 1')+'<h2>Planifica antes de crear</h2>'
      +'<div class="ac-tres">'+[['Para quién','El alumnado al que va dirigida', E.alumnado],['Qué tema','El tema de aula que trabajas', E.tema],['Qué tarea','Lo que harán con la imagen', E.tarea]].map(function(x){
          return '<div class="ac-plan"><b>'+x[0]+'</b><span>'+x[1]+'</span><em>'+esc(x[2])+'</em></div>'; }).join('')+'</div>'
      +'<p class="ac-nota">En <em>cursiva</em>, lo que decidió <b>'+esc(E.quien)+'</b>. Ideas de tarea con una imagen:</p>'
      +'<div class="ac-chips">'+(X.D.tareas||[]).map(function(x){ return '<span>'+esc(x)+'</span>'; }).join('')+'</div></div>'};
  }
  function diaActImagen(X){
    var E=X.D.ejemplo;
    return {k:'act_imagen', rot:'2 · La imagen', html:
      '<div class="dia emb ac-imagen">'+actKicker(X, 'Paso 2 · la imagen, con IA')+'<h2>Un prompt con finalidad, y al menos una iteración</h2>'
      +'<div class="ac-img-g"><figure><img src="assets/img/ejemplos/'+esc(E.imagen)+'" alt="Las dos versiones de la infografía de Pilar"><figcaption>'+esc(E.quien)+' · '+esc(E.herramienta)+'</figcaption></figure>'
      +'<div><p class="ac-et">El prompt inicial · modelo <b>'+esc(E.modelo)+'</b></p><p class="ac-prompt">'+E.prompt.map(function(p){ return '<span><i>'+esc(p[0])+'</i>'+esc(p[1])+'</span>'; }).join(' ')+'</p>'
      +'<p class="ac-et">La iteración</p><p class="ac-it">'+esc(E.iteracion)+'</p>'
      +'<p class="ac-et">El criterio docente</p><p class="ac-it">'+esc(E.criterio)+'</p></div></div></div>'};
  }
  function diaActTecnica(X){
    var E=X.D.ejemplo, T=X.D.tecnica||[];
    var val=function(k){ return k==='prompt'?E.prompt.map(function(p){ return p[1]; }).join(' '):E[k]||''; };
    return {k:'act_tecnica', rot:'3 · Tabla técnica', montar:montarPestanas, html:
      '<div class="dia emb ac-tabla">'+actKicker(X, 'Paso 3 · la tabla técnica')+'<h2>La tabla técnica: qué hiciste con la IA</h2>'
      +'<div class="ac-tab"><div class="ac-tab-l" role="tablist">'+T.map(function(r,i){ return '<button type="button" role="tab" class="'+(i?'':'on')+'" data-tab-i="'+i+'">'+esc(r[0])+'</button>'; }).join('')+'</div>'
      +'<div class="ac-tab-r">'+T.map(function(r,i){ return '<div class="ac-tab-p" data-tab-p="'+i+'"'+(i?' hidden':'')+'><p class="ac-et">Qué se espera</p><p>'+esc(r[1])+'</p>'
          +'<p class="ac-et">En el ejemplo de '+esc(E.quien.split(',')[0])+'</p><p class="ac-ej">'+esc(val(r[2]))+'</p></div>'; }).join('')+'</div></div>'
      +'<p class="ac-nota">Va en el <b>PDF</b> (captura o extracto) y <b>completa</b> en tu ePortfolio. Pulsa cada fila.</p></div>'};
  }
  function montarPestanas(el){
    Array.prototype.forEach.call(el.querySelectorAll('[data-tab-i]'), function(b){
      b.onclick=function(){ var i=b.getAttribute('data-tab-i');
        Array.prototype.forEach.call(el.querySelectorAll('[data-tab-i]'), function(x){ x.classList.toggle('on', x===b); });
        Array.prototype.forEach.call(el.querySelectorAll('[data-tab-p]'), function(p){ p.hidden=p.getAttribute('data-tab-p')!==i; }); };
    });
    return null;
  }
  function diaActReflexiva(X){
    var E=X.D.ejemplo;
    return {k:'act_reflexiva', rot:'4 · Tabla reflexiva', html:
      '<div class="dia emb ac-refl">'+actKicker(X, 'Paso 4 · la tabla reflexiva')+'<h2>La tabla reflexiva: qué aprendiste tú</h2>'
      +'<div class="ac-preg">'+(X.D.reflexiva||[]).map(function(r){ return '<div><b>'+esc(r[0])+'</b><span>'+esc(r[1])+'</span></div>'; }).join('')+'</div>'
      +nebulaDice('La técnica dice <b>qué hiciste</b>; la reflexiva, <b>qué aprendiste</b>. Va en tu ePortfolio. Así sonaba la de '+esc(E.quien.split(',')[0])+': <i>«'+esc(E.reflexion)+'»</i>')+'</div>'};
  }
  function diaActEnunciado(X){
    var E=X.D.ejemplo;
    return {k:'act_enunciado', rot:'5 · El enunciado', html:
      '<div class="dia emb ac-enun">'+actKicker(X, 'Paso 5 · lo que recibe tu alumnado')+'<h2>El enunciado de la tarea, con la imagen</h2>'
      +'<div class="ac-img-g"><figure><img src="assets/img/ejemplos/'+esc(E.imagen)+'" alt=""></figure>'
      +'<div><p class="ac-et">La tarea de '+esc(E.quien.split(',')[0])+'</p><ol class="ac-enun-l">'+E.enunciado.map(function(x){ return '<li>'+fuerte(x)+'</li>'; }).join('')+'</ol>'
      +'<p class="ac-nota">En cualquier formato (PDF, DOC, PNG, PPT o HTML), <b>visible o enlazado</b> en tu ePortfolio.</p></div></div></div>'};
  }
  // ── Actividad 2 · paso a paso, con el ejemplo de Patricia
  function diaActContexto(X){
    var E=X.D.ejemplo;
    return {k:'act_contexto', rot:'1 · Contextualiza', html:
      '<div class="dia emb ac-paso con-fondo">'+capaEscena('mesa_plan')+actKicker(X, 'Paso 1')+'<h2>Contextualiza una unidad real de tu aula</h2>'
      +'<div class="ac-tres">'+[['Nivel y edad', E.nivel],['Área y tema', E.area],['Criterios de evaluación', E.criterios]].map(function(x){
          return '<div class="ac-plan"><b>'+x[0]+'</b><em>'+esc(x[1])+'</em></div>'; }).join('')+'</div>'
      +'<div class="ac-plan ac-obj"><b>Objetivos didácticos</b>'+listaAc(E.objetivos)+'</div>'
      +'<p class="ac-nota">Así lo contextualizó <b>'+esc(E.quien)+'</b>. No hace falta una unidad larga: que se vean los elementos curriculares de tu nivel.</p></div>'};
  }
  function diaActMatriz(X){
    var E=X.D.ejemplo, M=window.SG_MATRIZ||{}, I=M.inteligencias||[], B=M.bloom||[];
    var celda=function(b, i){ var c=(E.cruces||[]).filter(function(x){ return x[1]===b&&x[2]===i; })[0];
      // (cada cruce, por su planta: sin números, que invitarían a hacerlas en orden)
      return c?'<button type="button" class="ac-mc '+esc(c[3])+'" data-cruce="'+esc(c[0])+'" title="'+esc(c[4])+'">'+esc(c[0])+'</button>':'<span class="ac-mc vacia"></span>'; };
    return {k:'act_matriz', rot:'2 · La matriz', montar:montarMatriz, html:
      '<div class="dia emb ac-matriz">'+actKicker(X, 'Paso 2 · la matriz de programación')+'<h2>8 inteligencias × 6 niveles de Bloom</h2>'
      +'<div class="ac-mz-g"><div class="ac-mz" style="--cols:'+I.length+'"><span></span>'+I.map(function(x){ return '<span class="ac-mz-i">'+esc(x)+'</span>'; }).join('')
      +B.map(function(b){ return '<span class="ac-mz-b">'+esc(b)+'</span>'+I.map(function(i){ return celda(b,i); }).join(''); }).join('')+'</div>'
      +'<div class="ac-mz-d" id="ac-mz-d"><p class="ac-et">El huerto de '+esc(E.quien.split(',')[0])+'</p><p>Pulsa una planta: cada cruce es una actividad, y se hacen <b>en el orden que cada cual quiera</b>.</p>'
      +'<p class="ac-ley"><span class="obligatoria">obligatoria</span><span class="optativa">optativa</span><span class="voluntaria">voluntaria</span></p></div></div>'
      +'<p class="ac-nota">No hace falta llenarla: <b>al menos seis cruces</b>, variados en complejidad (Bloom) y en inteligencias. '
      +(M.plantilla?'<a href="'+esc(M.plantilla)+'" target="_blank" rel="noopener">La plantilla de la matriz ↗</a>':'')+'</p></div>'};
  }
  function montarMatriz(el){
    var E=((window.SG_SES_ACT||{}).a2||{}).ejemplo||{}, d=el.querySelector('#ac-mz-d');
    Array.prototype.forEach.call(el.querySelectorAll('[data-cruce]'), function(b){
      b.onclick=function(){ var c=(E.cruces||[]).filter(function(x){ return String(x[0])===b.getAttribute('data-cruce'); })[0]; if(!c||!d) return;
        Array.prototype.forEach.call(el.querySelectorAll('[data-cruce]'), function(x){ x.classList.toggle('on', x===b); });
        d.innerHTML='<p class="ac-et">'+esc(c[0])+' · '+esc(c[1])+' × '+esc(c[2])+'</p><h3>'+esc(c[4])+'</h3><p>'+esc(c[5])+'</p>'
          +'<p class="ac-ley"><span class="'+esc(c[3])+'">'+esc(c[3])+'</span></p>'; };
    });
    return null;
  }
  function diaActFicha(X){
    var E=X.D.ejemplo;
    return {k:'act_ficha', rot:'3 · Cada actividad', html:
      '<div class="dia emb ac-fichad">'+actKicker(X, 'Paso 3 · seis actividades, completas')+'<h2>Cada actividad, con su ficha entera</h2>'
      +'<div class="ac-ficha">'+(E.ficha||[]).map(function(f){ return '<div><b>'+esc(f[0])+'</b><span>'+esc(f[1])+'</span></div>'; }).join('')+'</div>'
      +nebulaDice('Seis como mínimo, y <b>cada una con todo</b>: objetivo, tarea ajustada a su cruce, recursos (en APA o con enlace y captura), cómo la evalúas, cuánto dura y si es obligatoria, optativa o voluntaria.')+'</div>'};
  }
  function diaActPaisaje(X){
    var E=X.D.ejemplo;
    return {k:'act_paisaje', rot:'4 · El paisaje', html:
      '<div class="dia emb ac-paisaje">'+actKicker(X, 'Paso 4 · el paisaje')+'<h2>Un paisaje: libertad total, sin orden</h2>'
      +'<div class="ac-img-g"><figure><img src="assets/img/ejemplos/'+esc(E.imagen)+'" alt="El paisaje de Patricia: un huerto con ocho plantas marcadas por colores, sin números"></figure>'
      +'<div><p>'+esc(E.paisaje)+'</p>'+listaAc(['Una **imagen interactiva** (en Genially, por ejemplo): **no** una presentación ni algo lineal.',
          'Las actividades de la matriz, **dentro** del territorio, **sin números ni orden**: cada cual entra por donde quiere.',
          'Si todo va en orden (1, 2, 3…), es un **itinerario**; aquí pedimos un **paisaje**.'])+'</div></div></div>'};
  }
  function diaActIA(X){
    return {k:'act_ia', rot:'Si usas IA', html:
      '<div class="dia emb ac-paso con-fondo">'+capaEscena('cero_ensenando')+actKicker(X, 'La IA, bien usada')+'<h2>¿Usas IA? Se cita, y se dice qué cambiaste</h2>'
      +'<p class="sub">Puede ayudarte a completar la matriz o a proponer actividades. Si la usas, en el documento:</p>'
      +'<ol class="emb-pasos">'+(X.D.ia||[]).map(function(x){ return '<li><span>'+fuerte(x)+'</span></li>'; }).join('')+'</ol>'
      +nebulaDice('La IA es un apoyo: <b>no sustituye tu criterio</b>. Conocer bien el contenido es lo que garantiza la calidad.')+'</div>'};
  }
  // ── lo común: los retos, el ePortfolio, lo que más se olvida, la rúbrica, el calendario y el cierre
  function diaActRetos(X){
    var BN=window.SG_BADGE_NAMES||{}, H=misHechos(), n=0;
    var filas=(X.a.retos||[]).map(function(r){ var ins=premioDe(r[0])[0][0], hecho=H&&H.indexOf(r[0])>=0; if(hecho) n++;
      var w=semanaDeReto(r[0]);
      return '<div class="ac-reto'+(hecho?' hecho':'')+'">'+(ins?'<img src="assets/img/insignias/'+esc(ins)+'.webp" alt="">':'<img class="ac-reto-i" src="assets/img/iconos/p/retos.png" alt="">')
        +'<div><b>'+esc(nombreReto(r[0]))+'</b>'+(w?'<small>Semana '+w+(hecho?' · hecho':'')+'</small>':'')+'<p>'+fuerte(r[1])+'</p></div></div>'; }).join('');
    return {k:'act_retos', rot:'Los retos', html:
      '<div class="dia emb ac-retos con-fondo">'+capaEscena('sala_bitacora')+actKicker(X, 'Ya la tienes empezada')+'<h2>Los retos que te dejan media actividad hecha</h2>'
      +(H?'<p class="sub">Llevas <b>'+n+' de '+(X.a.retos||[]).length+'</b>.</p>':'<p class="sub">Los retos no puntúan; la actividad, sí. Pero cada uno de estos deja hecho un trozo de la entrega.</p>')
      +'<div class="ac-retos-g">'+filas+'</div></div>'};
  }
  function diaActPortfolio(X){
    var ep=window.SG_PLANTILLA_EP||'', E=X.D.ejemplo;
    return {k:'act_portfolio', rot:'Tu ePortfolio', html:
      '<div class="dia emb ac-port con-fondo">'+capaEscena('bitacora_legado')+'<img class="ac-neb-g" src="assets/img/personajes/nebula.png" alt="">'
      +'<div class="ac-port-t">'+actKicker(X, 'NEBULA')+'<h2>Tu ePortfolio: el 20 % de la nota</h2>'
      +'<p class="sub">Tu <b>Bitácora es tu ePortfolio</b>: esta actividad tiene su página ahí.</p>'+listaAc(X.D.portfolio)
      +(E.justificacion?'<blockquote class="ac-bocadillo">«'+esc(E.justificacion)+'» <small>— la justificación de '+esc(E.quien.split(',')[0])+'</small></blockquote>':'')
      +'<p class="ac-links">'+(ep?'<a class="btn min" href="'+esc(ep)+'" target="_blank" rel="noopener">La plantilla del ePortfolio ↗</a>':'')
      +'<a class="btn min" href="ayuda.html" target="_blank" rel="noopener">¿Mi enlace abre lo mío? ↗</a></p></div></div>'};
  }
  /**
   * 🔴 26-sep · LAS CAPTURAS, OBLIGATORIAS. Norberto: «es la única prueba y evidencia de haber hecho las cosas en la fecha
   * prevista y ayuda a prevenir problemas de enlaces restringidos o privados… cómo hacer captura en Mac, Windows y Chromebook
   * con atajos de teclado». El Capitán, serio; los atajos, con sus teclas (SG_CAPTURAS, _site_data.CAPTURAS).
   */
  function diaActCapturas(X){
    var C=window.SG_CAPTURAS; if(!C) return null;
    var teclas=function(t){ return String(t).split(' + ').map(function(k){ return '<kbd>'+esc(k)+'</kbd>'; }).join('<i>+</i>'); };
    return {k:'act_capturas', rot:'Haz capturas', html:
      '<div class="dia emb ac-capt con-fondo">'+capaEscena('hangar')+capitan('brazos')
      +'<div class="ac-port-t">'+actKicker(X, 'El Capitán · obligatorio')+'<h2>Haz capturas de todo</h2>'
      +'<div class="ac-capt-g"><div>'+listaAc(C.por_que)+listaAc(C.que)+'</div>'
      +'<div class="ac-atajos">'+(C.atajos||[]).map(function(so){ return '<section><b>'+esc(so[0])+'</b>'
          +so[1].map(function(x){ return '<p>'+teclas(x[0])+'<span>'+esc(x[1])+'</span></p>'; }).join('')
          +'<small>'+esc(so[2])+'</small></section>'; }).join('')+'</div></div></div></div>'};
  }
  function diaActErrores(X){
    return {k:'act_errores', rot:'Lo que más se olvida', html:
      '<div class="dia emb ac-err con-fondo">'+capaEscena('hangar')+'<img class="ac-neb-g" src="assets/img/personajes/nebula.png" alt="">'
      +'<div class="ac-port-t">'+actKicker(X, 'NEBULA avisa')+'<h2>Lo que más se olvida</h2>'
      +'<div class="ac-errs">'+(X.D.errores||[]).map(function(x){ return '<div><b>'+esc(x[0])+'</b><span>'+esc(x[1])+'</span></div>'; }).join('')+'</div>'
      +(window.SG_ORTOGRAFIA?'<p class="ac-nota">'+esc(window.SG_ORTOGRAFIA)+'</p>':'')+'</div></div>'};
  }
  function diaActRubrica(X){
    var R=X.D.rubrica||[], clave='sgRub:a'+X.a.n, hechos={}; try{ hechos=JSON.parse(localStorage.getItem(clave)||'{}')||{}; }catch(e){}
    var num=function(v){ return String(v).replace('.',','); };
    return {k:'act_rubrica', rot:'Para el 10', montar:montarRubrica, html:
      '<div class="dia emb ac-rub">'+cmdCuerpo('reto','ac-cmd')
      +'<div class="ac-rub-t">'+actKicker(X, 'Tu Comandante')+'<h2>Lo que hace falta para el 10</h2>'
      +'<p class="sub">La rúbrica, en corto: cuánto vale cada cosa y lo que pide el <b>sobresaliente</b>. Márcalo cuando lo tengas. <b class="ac-rub-m"></b></p>'
      +'<div class="ac-rub-l" data-rub="'+esc(clave)+'">'+R.map(function(r,i){ return '<label class="ac-rub-f'+(hechos[i]?' on':'')+'"><input type="checkbox" data-rub-i="'+i+'" data-peso="'+r[1]+'"'+(hechos[i]?' checked':'')+'>'
          +'<span class="ac-rub-p">'+num(r[1])+'</span><span class="ac-rub-x"><b>'+esc(r[0])+' <em'+(/portfolio/i.test(r[2])?' class="ep"':'')+'>'+esc(r[2])+'</em></b><small>'+esc(r[3])+'</small></span></label>'; }).join('')+'</div>'
      // 5-oct · la barra pasa a ser una rueda de 10 puntos: cada criterio, del tamaño de lo que vale; lo del portfolio, en turquesa
      +'<div class="ac-rub-aro"><div class="nx-rueda">'+aroRubrica(R)+'<div class="nx-centro"><b class="nx-tot ac-rub-n">0</b><span>de 10</span></div></div>'
      +'</div></div></div>'};
  }
  function aroRubrica(R){
    var Rr=80, C=2*Math.PI*Rr, G=1.6, cum=0, tot=R.reduce(function(a,r){ return a+(Number(r[1])||0); },0)||10;
    return '<svg viewBox="0 0 200 200" role="img" aria-label="La rúbrica sobre 10: cada criterio con lo que vale">'+R.map(function(r,i){
      var ini=cum/tot*C, len=Math.max(0,(Number(r[1])||0)/tot*C-G), col=/portfolio/i.test(r[2])?'#37e0ec':'#f5b043'; cum+=Number(r[1])||0;
      var at=' cx="100" cy="100" r="'+Rr+'" stroke="'+col+'" stroke-dashoffset="'+(-ini).toFixed(2)+'"';
      return '<circle class="nx-pista"'+at+' stroke-dasharray="'+len.toFixed(2)+' 600"/><circle class="nx-f ac-rub-arc" data-rub-arc="'+i+'"'+at+' style="--l:'+len.toFixed(2)+'"/>'; }).join('')+'</svg>';
  }
  function montarRubrica(el){
    var L=el.querySelector('[data-rub]'); if(!L) return null;
    var clave=L.getAttribute('data-rub');
    var pinta=function(){ var tot=0, h={};
      Array.prototype.forEach.call(L.querySelectorAll('[data-rub-i]'), function(c){ if(c.checked){ tot+=Number(c.getAttribute('data-peso'))||0; h[c.getAttribute('data-rub-i')]=1; } c.closest('label').classList.toggle('on', c.checked); });
      tot=Math.round(tot*10)/10;
      Array.prototype.forEach.call(el.querySelectorAll('[data-rub-arc]'),function(a){ a.classList.toggle('on', !!h[a.getAttribute('data-rub-arc')]); });
      contar(el.querySelector('.ac-rub-n'), tot, tot%1?1:0);
      el.querySelector('.ac-rub-m').textContent=tot>=10?'¡todo listo para el 10!':tot>=9?'sobresaliente a la vista':tot>=5?'vas por buen camino':'marca lo que ya tienes';
      try{ localStorage.setItem(clave, JSON.stringify(h)); }catch(e){} };
    L.addEventListener('change', pinta); pinta();
    return null;
  }
  function diaActCalendario(X){
    var lun=function(w){ var f=lunesDe(w); return f?f.getDate()+' de '+MESES_L[f.getMonth()]:''; };
    var paso=function(k, tit, cuando, txt){ return '<div class="ac-cal-p '+k+'"><b>'+tit+'</b><em>'+cuando+'</em><span>'+txt+'</span></div>'; };
    return {k:'act_calendario', rot:'Las fechas', montar:relojVivo, html:
      '<div class="dia emb ac-cal con-fondo">'+capaEscena('capitan_ventana')+capitan('tablet', 'ac-cap-d')
      +'<div class="ac-cal-t">'+actKicker(X, 'El Capitán')+'<h2>Las fechas de la misión</h2><div class="ac-cal-l">'
      +paso('lanza', 'Se lanza', 'Semana '+X.a.sem+(lun(X.a.sem)?' · '+lun(X.a.sem):''), 'Se presenta en clase y se abre esta sesión.')
      +paso('entrega', 'Se entrega', X.e?esc(X.e.texto)+', 23:59':'Último día de la semana '+X.a.entrega, 'En la <b>plataforma de UNIR</b>. Después, regístrala en <b>Mis retos</b> (+'+X.xp+' xp).')
      +paso('resuelve', 'Se resuelve', 'Semana '+X.a.resuelve+(lun(X.a.resuelve)?' · '+lun(X.a.resuelve):''), 'La corregimos juntos en clase.')
      +'</div>'+(X.fin?'<div class="re-reloj ac-reloj" data-fin="'+X.fin+'" role="timer"><span class="rr-cs" aria-hidden="true">'+window.SG.relojHtml(X.fin)+'</span></div>':'')+'</div></div>'};
  }
  function diaActCierre(X){
    return {k:'act_cierre', rot:'Dudas', montar:conRetrato(null), html:
      '<div class="dia hasta-pronto con-fondo"><div class="dia-fondo" style="background-image:url(\'assets/img/pres/perfil_en_vuelo.webp\')" aria-hidden="true"></div>'+cmdCuerpo('saludo')
      +'<div class="hp-txt"><h2>¿Dudas? Al foro de la asignatura</h2><p class="sub">En la <b>plataforma de UNIR</b>. Y esta sesión la tienes siempre en tu Nave, en <b>El Archivo</b>, para volver cuando quieras.</p></div></div>'};
  }
  /**
   * 🔴 26-sep · LA SESIÓN EN DIFERIDO, PARA EL RECLUTA, SIN PAJA. Norberto: «hay mucha paja, que para el docente es interesante,
   * pero para el estudiante solo añade ruido. Elimina: cómo os fue, vuestras dudas, han movido ficha, coleccionistas… los retos
   * (cambia por una diapositiva con todos los retos de ese tema); el relámpago es en clase, elimínalo… Añade una de ranking con
   * 3 pestañas: total, escuadrón y coleccionistas: los 3 primeros y luego uno más, el estudiante que está viendo, y uno menos».
   * El docente, y quien sigue la clase en directo, ven la sesión entera: esto es solo para el diferido.
   */
  var FUERA_DIFERIDO=['ticket','ticket_dudas','movido','simulacro'], RANKINGS_SESION=['semanal','top','coleccion','escuadrones'];
  function paraDiferido(sl, s){
    var out=[], rk=false;
    sl.forEach(function(x){
      if(x.k==='retos-semana'){ var r=diaRetosTema(s); if(r) out.push(r); return; }
      if(x.k==='reto' && x.rot==='Relámpago') return;
      if(RANKINGS_SESION.indexOf(x.k)>=0){ if(!rk){ rk=true; var R=diaRankingDif(); if(R) out.push(R); } return; }
      if(FUERA_DIFERIDO.indexOf(x.k)>=0) return;
      out.push(x);
    });
    return out;
  }
  function diaRetosTema(s){
    var t=Number(s.tema_n)||0; if(!t) return null;
    var P=window.SG_RETO_PREMIO||{}, H=misHechos(), pl=planeta(t)||[];
    var ids=catReto().map(function(r){ return r[0]; }).filter(function(id){ return id!=='S7' && Number((P[id]||[])[2])===t; });   // (S7 es secreto)
    if(!ids.length) return null;
    var donde=function(id){ return /^L/.test(id)?['clase','En clase · 15 min, o después, cuando tú quieras']:/^B/.test(id)?['casa','En casa']:/^X/.test(id)?['act','Al entregar la actividad']:['otro','Cuando quieras']; };
    var n=0, filas=ids.map(function(id){ var p=P[id]||[[],0], ins=(p[0]||[])[0], d=donde(id), w=semanaDeReto(id), hecho=H&&H.indexOf(id)>=0; if(hecho) n++;
      return '<div class="rtt'+(hecho?' hecho':'')+'">'+(ins?'<img src="assets/img/insignias/'+esc(ins)+'.webp" alt="">':'<img class="rtt-i" src="assets/img/iconos/p/retos.png" alt="">')
        +'<div class="rtt-t"><b>'+esc(nombreReto(id))+'</b><span class="rtt-d '+d[0]+'">'+d[1]+(w?' · semana '+w:'')+'</span></div>'
        +'<em>'+(hecho?'<img class=ico src=assets/img/iconos/p/hecho.png alt> hecho':'+'+p[1]+' xp')+'</em></div>'; }).join('');
    return {k:'retos_tema', sec:'misiones', rot:'Los retos', html:
      '<div class="dia emb con-fondo">'+capaFondo(s)+'<div class="kicker"><img class=ico src=assets/img/iconos/p/retos.png alt> Tema '+t+(pl[1]?' · '+esc(pl[1]):'')+'</div>'
      +'<h2>Los retos de este tema</h2>'
      +'<p class="sub">'+(H?'Llevas <b>'+n+' de '+ids.length+'</b>. ':'')+'El relámpago se hace en clase… o después, cuando tú quieras; el principal, en casa. Se registran en tu Nave.</p>'
      +'<div class="rtt-l">'+filas+'</div></div>'};
  }
  /**
   * 🔴 17-nov · LA SESIÓN DE UNA SEMANA, PARA REPARTIR SIN CUENTA. El enlace `sesion.html?embed=1&diferido=1&per=…&sem=N` lo abre
   * cualquiera (el Panel UNIR lo manda al alumnado que no juega). Sin cuenta no se sabe quién mira, y el mazo entero era el del
   * docente: ranking con alias y XP, «han movido ficha», quién superó las misiones, lo que escribió cada uno en el ticket y los
   * resultados de cada escuadrón, y se abría hasta una semana que aún no ha llegado. Aquí se queda solo lo que es de la asignatura
   * (la clase, los vídeos, la entrega, los retos del tema y el cierre): nada de lo que sea de las personas del grupo.
   * Es la lista de lo que SÍ sale, a propósito: una diapositiva nueva no se cuela sin que alguien la mire.
   */
  var PUBLICAS_SIN_CUENTA=['portada','pregunta','video','entrega','retos_tema','retos-semana','tripulante','insignias','hito','genially',
    'ticket_form','hasta','plantilla'];
  function sinCuentaSemana(){ return DIFERIDO && !st.alumno && !st.yo; }
  function paraSinCuenta(sl, s){
    var out=[]; sl.forEach(function(x){
      if(x.k==='retos-semana'){ var r=diaRetosTema(s); if(r) out.push(r); return; }
      if(PUBLICAS_SIN_CUENTA.indexOf(x.k)>=0) out.push(x);
    });
    return out.length?out:sl.slice(0,1);
  }
  function diaRankingDif(){
    var R=vivos(); if(!R.length) return null;
    var yo=R.filter(function(x){ return x.fid===st.ficha; })[0]||null, prof=yo?yo.profe:st.profeMio;
    var col=function(p){ return (p.coleccion&&p.coleccion.pct)||0; };
    var tabs=[['total','Total', R, function(p){ return p.xp||0; }, function(v){ return v+' xp'; }],
              ['escuadron','Tu escuadrón', R.filter(function(p){ return prof && p.profe===prof; }), function(p){ return p.xp||0; }, function(v){ return v+' xp'; }],
              ['coleccion','Coleccionistas', R, col, function(v){ return String(Math.round(v*10)/10).replace('.',',')+' %'; }]].filter(function(t){ return t[2].length; });
    var lista=function(t){
      var L=t[2].slice().sort(function(a,b){ return t[3](b)-t[3](a) || (b.xp||0)-(a.xp||0) || String(a.alias).localeCompare(String(b.alias)); });
      var i=yo?L.indexOf(L.filter(function(x){ return x.fid===yo.fid; })[0]):-1, fila=function(p, k){
        return '<li class="'+(yo&&p.fid===yo.fid?'yo':'')+(k<3?' top':'')+'"><span class="rkd-p">'+(k+1)+'</span>'+(window.SG.avatarImg?window.SG.avatarImg(p.avatar,p.alias,'',p.xp,st.tipo):'')
          +'<b>'+(yo&&p.fid===yo.fid?'Tú':esc(p.alias))+'</b><em>'+t[4](t[3](p))+'</em></li>'; };
      var html=L.slice(0,3).map(fila).join('');
      if(i>=3){ var desde=Math.max(3,i-1); if(desde>3) html+='<li class="rkd-sep" aria-hidden="true">···</li>';
        for(var k=desde;k<=Math.min(L.length-1,i+1);k++) html+=fila(L[k],k); }
      return '<ol class="rkd-l">'+html+'</ol>';
    };
    return {k:'ranking_dif', rot:'Ranking', montar:function(el){
        Array.prototype.forEach.call(el.querySelectorAll('[data-rkd]'), function(b){ b.onclick=function(){ var k=b.getAttribute('data-rkd');
          Array.prototype.forEach.call(el.querySelectorAll('[data-rkd]'), function(x){ x.classList.toggle('on', x===b); });
          Array.prototype.forEach.call(el.querySelectorAll('[data-rkd-p]'), function(p){ p.hidden=p.getAttribute('data-rkd-p')!==k; }); }; });
        return null; }, html:
      '<div class="dia emb rkd"><div class="kicker"><img class=ico src=assets/img/iconos/p/rankings.png alt> El ranking</div><h2>Cómo va la tripulación</h2>'
      +'<div class="rkd-tabs" role="tablist">'+tabs.map(function(t,i){ return '<button type="button" role="tab" class="'+(i?'':'on')+'" data-rkd="'+t[0]+'">'+t[1]+'</button>'; }).join('')+'</div>'
      +tabs.map(function(t,i){ return '<div data-rkd-p="'+t[0]+'"'+(i?' hidden':'')+'>'+lista(t)+'</div>'; }).join('')
      +'<p class="ac-nota">Los tres primeros y, si no estás entre ellos, quien va justo delante, tú y quien te sigue.</p></div>'};
  }
  function construir(s, n){
    // 24-sep · el desenlace («La batalla de la Ciudadela Gris») no se proyecta: se abre en la Nave de cada cual tras la batalla
    var TB=(window.SG_TRAS_BATALLA||[]).map(function(x){ return x.id; });
    // 26-sep · en la semana 1, lo que ya lleva la presentación (el tráiler, la sinopsis, la Bitácora y la Nave) no se repite
    var yaEnPres=Number(s.sem)===1&&hayPresentacion()?(window.SG_EMBARQUE||[]).filter(function(x){ return x[0]==='video'; })
          .map(function(x){ return ((window.SG_VIDEOS||{})[x[1]]||{}).id; }):[];
    var vids=(s.videos||[]).filter(function(v){ var id=(v[0]||{}).id; return TB.indexOf(id)<0 && yaEnPres.indexOf(id)<0; }), deTipo=function(t){ return vids.filter(function(v){ return tipoVideo(v)===t; }); };
    // `t` dice en qué tiempo de la clase va cada diapositiva: 'ap' antes de la presentación,
    // 'ci' después. Es lo único que hace falta para poder pegar el embed dos veces.
    // 24-sep · Norberto: «cambia el orden: 1) Portada 2) Llamada a filas 3) La pregunta» (en las semanas 1 y 2, «Únete»
    // entre la portada y la llamada: primero se entra, después se pasa lista)
    var d=[diaPortada(s, n)], L=semanas(), iS=iDe(L, s);
    if(st.per && comoDocente() && (Number(s.sem)||1)<=2) d.push(diaUnete());   // 19-sep · semanas 1 y 2
    if(st.per) d.push(diaLlamada());
    d=d.concat(diasPregunta(s));
    // 20-sep · al empezar un tema, lo que dijisteis al cerrar el anterior: primero cómo fue, después las dudas
    if(primeraDelTema(L, iS)) diasTicket(L, iS).forEach(function(x){ d.push(x); });
    else if(iS===1 && hayPresentacion()) diasTicketPresentacion().forEach(function(x){ d.push(x); });
    var fo=diaForo(s); if(fo) d.push(fo);   // el mensaje de la semana, justo antes del vídeo
    // 24-sep · la intro del planeta, con su nombre en la barra (como el cierre): «Rumbo al planeta»
    deTipo('inicio').forEach(function(v,i){ d.push(Object.assign(diaVideo(v, i, 'Para empezar', /·\s*intro\b/i.test((v[0]&&v[0].titulo)||'')?'Rumbo al planeta':''), {sec:'videos'})); });
    var en=diaEntrega(s); if(en) d.push(en);   // 25-sep · la entrega de la actividad (semanas 4-5 y 7-8)
    /**
     * 17-sep · LA SESIÓN CRECE CON LO QUE SE DESBLOQUEA (Norberto: «la primera semana debería ser más sencilla; no hace falta
     * ranking, coleccionista… no ha habido tiempo. En la primera y segunda no queremos agobiar»). «Han movido ficha», desde la
     * semana 2 (ya hay una semana hecha); podio, top 5 y escuadrones, cuando los Rankings (c2) llevan una semana abiertos;
     * coleccionistas, cuando los héroes (c3) llevan una semana; la oferta, con su capítulo (c10).
     */
    var sem=Number(s.sem)||1, yaRank=capituloEn('c2', sem-1), yaColec=capituloEn('c3', sem-1), yaOferta=capituloEn('c10', sem);
    [diaAnteriores(s)].concat(diasReflexion(s), [sem>=2?diaMovido():null, yaRank?diaSemanal():null, yaRank?diaTop():null, yaColec?diaColeccion(s):null,
      diaSimulador(s), diaVotacion(s), yaRank?diaEscuadrones():null, yaOferta?diaOferta():null])
      .forEach(function(x){ if(x) d.push(x); });
    if(!(Number(s.sem)===1&&hayPresentacion())) d=d.concat(diapositivasNuevas(s));
    var as=diaAsedio(s); if(as) d.push(as);
    d.forEach(function(x){ x.t='ap'; });     // todo lo de arriba es APERTURA
    var ci=[];
    deTipo('tema').forEach(function(v,i){ ci.push(Object.assign(diaVideo(v, i, 'Rumbo al planeta', 'Rumbo al planeta'), {sec:'misiones'})); });
    deTipo('mision').forEach(function(v,i){ ci.push(Object.assign(diaVideo(v, i, 'La misión', 'Vídeo de la misión'), {sec:'misiones'})); });
    // 21-sep · y justo detrás del vídeo de la misión, la actividad que puntúa y los retos que la construyen
    ci=ci.concat(diasActividad(s));
    var rs=diaRetosSemana(s); if(rs) ci.push(rs);
    var tp=diaTripulante(s); if(tp) ci.push(tp);   // 24-sep · el tripulante que se recupera esta semana
    ci=ci.concat(diasMisiones(s));
    // 🔴 El Genially del grupo (el panel), EMBEBIDO: es donde empieza la clase de verdad. Si el docente
    // tiene uno propio («Mis enlaces»), el suyo; si no, el oficial del grupo; si no, el Panel de
    // control maestro de STARGATE. Y NUNCA cuando la sesión ya va DENTRO del Genially: sería el
    // panel dentro de sí mismo.
    deTipo('cierre').forEach(function(v,i){ ci.push(Object.assign(diaVideo(v, i, 'Para cerrar el planeta', 'Cierre del planeta'), {sec:'cierre'})); });
    /**
     * 🔴 23-sep · UN FRAGMENTO SE GANA, Y NO SE PROYECTA. Norberto: «solo quien lo recupera». Hasta hoy la sesión lo
     * proyectaba «ya para todos» dos semanas después: eso era regalarlo en clase. Solo sale el que no tiene reto —el
     * Fragmento Prohibido—, que es de todos al final del viaje.
     */
    var FR=window.SG_FRAGMENTOS||[], yaFr={};
    FR.filter(function(f){ return !f.reto && Number(f.publica)===Number(s.sem); }).forEach(function(f,i){
      yaFr[f.id]=1;
      ci.push(Object.assign(diaVideo([{id:f.id, titulo:f.titulo}, f.nota||'La recompensa del bloque'], i, 'El fragmento, ya para todos', 'Fragmento'), {sec:'cierre'}));
    });
    // (un fragmento con reto NO se proyecta nunca: se gana en la Nave de cada uno)
    // 🔴 24-sep · y ninguno sale dos veces: el Fragmento Prohibido salía repetido en la semana 15 (por las dos vías)
    deTipo('fragmento').forEach(function(v,i){
      var id=(v[0]||{}).id, f=FR.filter(function(x){ return x.id===id; })[0];
      if(yaFr[id] || (f && (f.reto || Number(f.publica)!==Number(s.sem)))) return;
      yaFr[id]=1;
      ci.push(Object.assign(diaVideo(v, i, 'La recompensa del bloque', 'Fragmento'), {sec:'cierre'}));
    });
    // 20-sep · y si esta sesión cierra el tema, lo último es el ticket de salida, para rellenarlo en clase
    // 23-sep · y al final, la despedida: el comandante saluda. Salvo si la clase cierra el tema: entonces lo último es el
    // ticket (Norberto: «la última diapositiva es el ticket embebido»), y el saludo ya lo puso la portada.
    var tf=ultimaDelTema(L, iS)?diaTicketForm(s):null;
    // 24-sep · y la ÚLTIMA clase del viaje acaba con «Vuelve después de la batalla para ver el desenlace» (Norberto): el
    // Fragmento Prohibido no se proyecta, se abre en su Nave cuando acaba el viaje. Va detrás del ticket final.
    var finViaje=iS===L.length-1 && FR.some(function(f){ return !f.reto; });
    // 27-sep · la misión de la Ruta: la que lleva al planeta siguiente al cerrar el tema N, y Vaeon en la última clase
    if(ultimaDelTema(L, iS) && temaDe(s)>=1 && temaDe(s)<=8){ var ru=diaRuta('m'+temaDe(s)); if(ru) ci.push(ru); }
    if(iS===L.length-1){ var rv=diaRuta('m9'); if(rv) ci.push(rv); }
    if(tf) ci.push(tf);
    // 27-sep · y el juego del final, detrás del ticket (con el ticket dentro de su sala de espera, si la clase lo tiene)
    var dd=diaDirecto(s, tf?ticketDe(s):null); if(dd) ci.push(dd);
    if(finViaje) ci.push(diaHastaPronto(true)); else if(!tf) ci.push(diaHastaPronto(false, null, L[iS+1]));
    ci.forEach(function(x){ x.t='ci'; });

    // El tramo del medio. Proyectando desde la web (sin Genially) va el panel del grupo EMBEBIDO, que
    // es donde está la teoría y la práctica guiada; dentro del Genially no se puede (sería el panel
    // dentro de sí mismo), así que ahí va una tarjeta que dice dónde seguir.
    /**
     * 🔴 21-sep · EL SEGUNDO TIEMPO **ES** EL PANEL. Norberto, con la diapositiva «Ahora, el despegue» delante:
     * «sustituye el contenido de esta diapositiva por el Genially del panel de control del grupo del profesor».
     * Salía la tarjeta de texto —que solo dice dónde seguir— siempre que la sesión se abría SIN grupo (sesion.html
     * a pelo, que es como se mira antes de clase): `st.per` vacío cortaba antes de mirar si había panel. Y panel hay
     * siempre: el del docente, el del grupo o, en último término, el Panel de control maestro de STARGATE. La tarjeta
     * se queda solo para el único sitio donde el embebido es imposible: dentro del propio Genially.
     */
    /**
     * 🔴 23-sep · Y NADA MÁS. Norberto: «El despegue: recuerda, embebe el Genially de panel de control directamente.
     * Nada más». Quedaba la tarjeta de texto («Ahora, el despegue… sal de este panel») en los dos modos que viven DENTRO
     * del Genially: al final del tramo de apertura y en medio de la sesión entera incrustada. Ahí el despegue ES el
     * propio Genially —embeberlo sería el Genially dentro de sí mismo—, así que la diapositiva simplemente no está: se
     * acaba la apertura y el docente sigue pasando su Genially. El rótulo «2 · Despegue · en el Genially» de arriba ya
     * lo dice sin una tarjeta de por medio.
     */
    var medio=[];
    // 11-nov · donde hay lección (de estreno, el aula de Norberto), la lección ES el despegue: sin Genially
    var lec=leccionDe(s);
    if(lec) medio=diasLeccion(s, lec);
    else {
      var panel=panelDelMazo(!EMBED || VENTANA || DIFERIDO);
      if(panel) medio.push({k:'genially', t:'pr', rot:'El despegue', html:
        '<div class="dia genially"><iframe src="'+esc(panel)+'" title="Panel de control de la clase" loading="lazy" allowfullscreen allow="fullscreen"></iframe></div>'});
    }
    // 7-dic · tras el despegue (Genially o lección), las herramientas del tema, si la semana las trae (sección «herramientas»)
    medio=medio.concat(diasHerramientas(s));

    var todo = TRAMO==='ap' ? d : TRAMO==='ci' ? ci : d.concat(medio, ci);
    /**
     * 🔴 20-sep · UN TRAMO PUEDE QUEDARSE VACÍO, y entonces no había NADA que pintar: `st.slides[0]` no existía
     * y el embed se quedaba en negro. Pasa con `?tramo=cierre` en una semana sin vídeos de cierre ni misiones.
     * Mejor decir que ese tramo no tiene nada esta semana que dejar la pantalla muerta delante de la clase.
     */
    if(!todo.length) todo=[{k:'vacio', t:TRAMO||'ap', rot:'Nada por aquí', html:
      '<div class="dia puente"><div class="pu-caja"><div class="kicker">'+(TRAMO==='ci'?'Tercer tiempo':'Este tiempo')+'</div>'
      +'<h2>Esta semana no hay nada aquí</h2>'
      +'<p class="sub">La semana '+esc(String(s.sem))+' no trae nada para este tramo. Sigue con tu Genially: el resto de la sesión está en los otros embeds.</p></div></div>'}];
    // (el recluta no «enseña la Nave simulada»: es la del docente)
    if(!comoDocente()) todo=todo.filter(function(x){ return x.k!=='simulacro'; });
    if(DIFERIDO) todo=todo.filter(function(x){ return SOLO_EN_DIRECTO.indexOf(x.k)<0; });   // (en diferido no se ficha ni se alista)
    /**
     * 18-sep · LA SESIÓN A MEDIDA. Cada docente quita en «Mis enlaces» las secciones que no quiere; al recluta que le
     * sigue le pasa lo mismo (se mira la elección de SU Comandante). Nunca se queda vacía: como poco, la portada.
     */
    var off=apagadasEn(s);
    if(off.length){ var quedan=todo.filter(function(x){ return off.indexOf(secDe(x))<0; }); todo=quedan.length?quedan:[todo[0]]; }
    return enSuOrden(todo);
  }

  /**
   * ════════ 🔴 11-nov · LA LECCIÓN: EL BLOQUE CENTRAL SIN GENIALLY ════════
   *
   * Norberto: «Quiero hacer COMPLETAS las presentaciones… La parte central es Genially. Me gustaría poder prescindir de
   * Genially y hacerlo todo dentro de nuestra plataforma… clases muy prácticas con mínimo de teoría». De estreno, solo en su
   * aula (LECCION_AULAS: PER y Comandante, en _site_data.py); `?leccion=1` la enseña en cualquier grupo y `?leccion=0` la quita.
   * Donde hay lección, va en lugar del Genially del despegue, con la misma sección («despegue»): la rueda la apaga y la mueve.
   * El contenido es dato (SG_LECCIONES, por semana); cada tipo de diapositiva lo pinta la pieza del motor (GP.leccion).
   */
  // 11-nov · la pieza es del motor (GamificaPro sdk/leccion.js, `GP.leccion`, copiada en el build): aquí solo quién la ve
  // (LECCION_AULAS y los PUA fuera), la piel (clases, fondo, iconos, el cronómetro del relámpago), lo que STARGATE le añade (el
  // tablero de la práctica en vivo y la galería, más abajo) y la llamada.
  /**
   * 🔴 7-dic · GENIALLY DE SERIE; LAS LECCIONES STARGATE, SI EL DOCENTE LAS ELIGE. Norberto: «vamos a volver a usar los GENIALLY en
   * STARGATE, si no, tengo que trabajar dos veces. Para no perder el trabajo hecho… un interruptor de presentaciones para elegir entre
   * Genially o [las lecciones]… la misma base para todos… y llegado el momento aparece el genially embebido con los planetas». Las aulas
   * de LECCION_AULAS pueden elegir (en «Configurar las diapositivas»); lo elegido va en su perfil (GP.notas.guardarAjuste, clave
   * `presentacion`: «leccion» o nada) y vale para todos sus grupos. Viaja en su mazo (`lec`) a la presentación de dos pantallas y a
   * quien le sigue en directo; en diferido, el Genially. `?leccion=1` sigue enseñándola para mirarla.
   */
  function leccionPosible(s){
    var G=window.GP&&window.GP.leccion; if(!G) return null;
    return G.elegir(window.SG_LECCIONES, s&&s.sem, {busqueda:location.search, aulas:window.SG_LECCION_AULAS, per:st.per,
      quien:(!st.alumno&&st.miNombre)||st.profeMio, fuera:st.tipo==='PUA'});
  }
  function leccionDe(s){
    var L=leccionPosible(s); if(!L) return null;
    if(/[?&]leccion=1\b/.test(location.search)) return L;
    return quiereLeccion()?L:null;
  }
  /** ¿Puede este docente elegir? (su aula está en LECCION_AULAS, sea cual sea la semana) */
  function puedeElegirLeccion(){
    if(st.alumno||!st.per||st.tipo==='PUA'||!(window.GP&&window.GP.leccion)) return false;
    var quien=String(st.miNombre||'').trim();
    return (window.SG_LECCION_AULAS||[]).some(function(a){ return a&&a[0]===st.per&&(!a[1]||a[1]===quien); });
  }
  function quiereLeccion(){
    if(PRES) return !!(PZ&&PZ.lec);
    if(st.alumno){ var m=mazoDocente(); return !!(m&&m.lec); }
    var N=window.GP&&window.GP.notas; if(!N||!N.ajusteDe) return false;
    oirPerfil();
    return N.ajusteDe(NOTAS.perfil, 'presentacion')==='leccion';
  }
  /**
   * ════════ 7-dic · HERRAMIENTAS PARA JUGAR Y NEURAL QUIZ, TRAS EL DESPEGUE ════════
   * Norberto: «en el tema 6 de juego, añade logos y enlaces directos y descripciones de varias herramientas, kahoot, wayground, wordwall,
   * gimkit, blooket… Habla de NEURALQUIZ, explica qué es y dedica un par de diapositivas». El contenido es dato (SG_HERRAMIENTAS, por
   * semana, en _site_data.py → HERRAMIENTAS_SESION); aquí, la piel. Cada tarjeta y cada punto aparece al pasar (→, o pulsando la
   * rejilla): `frag` y `data-f`. Para todo el profesorado; la rueda la apaga y la mueve (sección «herramientas»).
   */
  var HJ_IMG='assets/img/herramientas/';
  function diasHerramientas(s){
    var H=(window.SG_HERRAMIENTAS||{})[String(s&&s.sem)];
    if(!Array.isArray(H)) return [];
    return H.map(function(d){ return d.tipo==='neural'?diaNeural(s, d):diaHerramientas(s, d); });
  }
  function diaHerramientas(s, d){
    var cs=d.cartas||[], n=cs.length;
    return {k:d.k, sec:'herramientas', t:'pr', rot:d.rot, frag:n, html:
      '<div class="dia hj con-fondo">'+capaFondo(s)
      +'<div class="kicker"><img class=ico src=assets/img/iconos/p/dados.png alt> '+esc(d.kicker)+'</div><h2>'+esc(d.titulo)+'</h2>'
      +(d.sub?'<p class="sub">'+esc(d.sub)+'</p>':'')
      +'<div class="hj-rejilla" data-revelable data-f="'+n+'" role="button" tabindex="0" aria-label="Descubrir la siguiente herramienta">'
      +cs.map(function(c, i){
        var cab=c.logo?'<img class="hj-logo" src="'+HJ_IMG+esc(c.logo)+'.webp" alt="" width="180" height="180">'
          :'<span class="hj-logo hj-ico"><img src="assets/img/iconos/p/'+esc(c.icono||'pregunta')+'.png" alt=""></span>';
        return '<div class="hj-c" data-f="'+(i+1)+'" style="--i:'+i+'">'
          +'<div class="hj-cab">'+cab+'<div class="hj-nom"><b>'+esc(c.nom)+'</b>'+(c.antes?'<em>'+esc(c.antes)+'</em>':'')+'</div></div>'
          +'<p class="hj-que">'+esc(c.que)+'</p>'
          +(c.para?'<p class="hj-para"><span>Para</span>'+esc(c.para)+'</p>':'')
          +(c.url?'<a class="hj-ir btn min" href="'+esc(c.url)+'" target="_blank" rel="noopener">'+esc(c.web||'Abrir')+' <span aria-hidden="true">↗</span></a>':'')
          +'</div>';
      }).join('')+'</div>'
      +'<p class="rev-sola rev-antes" data-revelable data-f="'+n+'">'+pistaRev('Pulsa o pasa para descubrir la siguiente', 'dados')+'</p></div>'};
  }
  function diaNeural(s, d){
    var ps=d.puntos||[], n=ps.length;
    return {k:d.k, sec:'herramientas', t:'pr', rot:d.rot, frag:n, html:
      '<div class="dia hj-nq'+(d.fondo?' hj-fondo':'')+'">'
      +'<div class="hj-nq-img"><img src="'+HJ_IMG+esc(d.img)+'.webp" alt="" loading="lazy"></div>'
      +'<div class="hj-nq-txt"><div class="kicker"><img class=ico src=assets/img/herramientas/neuralquiz.webp alt> '+esc(d.kicker)+'</div>'
      +'<h2>'+esc(d.titulo)+'</h2>'+(d.sub?'<p class="sub">'+esc(d.sub)+'</p>':'')
      +'<ul class="hj-pts" data-revelable data-f="'+n+'" role="button" tabindex="0" aria-label="Descubrir el siguiente punto">'
      +ps.map(function(p, i){
        return '<li class="hj-p" data-f="'+(i+1)+'"><img src="assets/img/iconos/p/'+esc(p.icono||'estrella')+'.png" alt=""><div><b>'+esc(p.t)+'</b><span>'+esc(p.d)+'</span></div></li>';
      }).join('')+'</ul>'
      +(d.url?'<a class="hj-ir btn primary min" href="'+esc(d.url)+'" target="_blank" rel="noopener">'+esc(d.web||'Abrir')+' <span aria-hidden="true">↗</span></a>':'')
      +'</div></div>'};
  }
  var LC_ICONO={cabecera:'libro', consejo:'diana'};
  var LC_CORTO={'Lingüística':'Ling.', 'Lógico-matemática':'Lóg.-mat.', 'Visual-espacial':'Visual', 'Corporal-cinestésica':'Corporal',
    'Musical':'Musical', 'Interpersonal':'Interp.', 'Intrapersonal':'Intrap.', 'Naturalista':'Natural.'};
  function diasLeccion(s, L){
    var M=window.SG_MATRIZ||{}, ACT=window.SG_SES_ACT||{};
    return window.GP.leccion.dias(L, {
      base:{sec:'despegue', t:'pr'}, fondo:capaFondo(s), fuerte:fuerte,
      clases:{dia:'dia leccion lct-{tipo} con-fondo', kicker:'kicker', boton:'lc-btn btn min', botonPrincipal:'lc-btn btn primary min'},
      icono:function(n){ return LC_ICONO[n]?'<img class=ico src=assets/img/iconos/p/'+LC_ICONO[n]+'.png alt>':''; },
      textos:{matrizAria:'Matriz de programación: 8 inteligencias por 6 niveles de Bloom', mzvAria:'La matriz de la clase: 8 inteligencias por 6 niveles de Bloom'},
      // 15-nov · y la plantilla del ePortfolio (PLANTILLA_EPORTFOLIO), para el Tema 1: un dato, un sitio
      enlaces:{MATRIZ:M.plantilla||'', PORTFOLIO:window.SG_PLANTILLA_EP||''},
      // el ejemplo de la matriz es el de la sesión de la Actividad (SG_SES_ACT; un dato, un sitio): cruces = [planta, nivel, inteligencia, tipo, título, tarea]
      matriz:{columnas:M.inteligencias||[], filas:M.bloom||[], corto:LC_CORTO, ejemplo:function(d){
        var EJ=(ACT[d.ejemplo]||{}).ejemplo||{};
        return {unidad:{fuerte:(EJ.area||'')+' · '+(EJ.nivel||''), texto:' · el huerto de '+String(EJ.quien||'').split(',')[0]+': cada planta, una actividad'},
          celdas:(EJ.cruces||[]).map(function(c){ return {col:c[2], fila:c[1], titulo:c[4], texto:c[5], tipo:c[3], marca:c[0]}; })};
      }},
      // manos a la obra: el cronómetro del relámpago, con su rótulo
      cronometro:{montar:montarCrono, html:function(min){
        return cronoRelampago(min).replace(/(<div class="rc-eyebrow">)[\s\S]*?(<\/div>)/, '$1<img class=ico src=assets/img/iconos/p/tiempo.png alt> El reloj de la práctica$2'); }},
      // 11-nov (2) · la práctica en vivo: el tablero junto al reloj y la galería de enlaces (la pieza pone el visor)
      extras:{manos:{html:function(d){ return lcRetoDeLaPractica(d)+lcPracticaHtml('manos'); }, montar:montarPractica('manos')},
              galeria:{html:function(){ return lcPracticaHtml('galeria'); }, montar:montarPractica('galeria')},
              // 11-nov (3) · la matriz de la clase: el tema, abrir y cerrar, y la rejilla que se llena (GP.leccion.cruces)
              matrizvivo:{html:lcMatrizVivoHtml, montar:montarMatrizVivo}}
    });
  }
  /**
   * ════════ 🔴 11-nov (3) · LA MATRIZ DE LA CLASE, EN VIVO ════════
   *
   * Norberto eligió «Matriz en vivo» de las herramientas propuestas. La rejilla y el «pulsa una casilla» son de la pieza (tipo
   * «matrizvivo», GP.leccion.cruces); aquí, lo de STARGATE: sobre la pregunta en directo de siempre (sin servidor nuevo), el
   * docente escribe un tema y abre una pregunta cuyo texto es SG_MATRIZ_VIVO.prefijo + tema; cada recluta manda UN cruce,
   * «inteligencia × nivel · su actividad» (lo puede cambiar), y la rejilla se llena al llegar. Solo el docente con grupo y en
   * directo; el recluta lo manda desde la sesión que sigue (pintarSeguir) o desde la Nave (recluta.js).
   */
  var LC_MZV=window.SG_MATRIZ_VIVO||{prefijo:'Matriz en vivo · ', tema:'', separa:' · ', por:' × ', inteligencias:[], bloom:[], pista:''};
  function esMatrizVivo(p){ return !!(p&&p.id&&String(p.texto||'').indexOf(LC_MZV.prefijo)===0); }
  function cruceMzv(t){
    t=String(t||''); var i=t.indexOf(LC_MZV.separa); if(i<0) return null;
    var cab=t.slice(0, i).split(LC_MZV.por), idea=t.slice(i+LC_MZV.separa.length).trim();
    if(cab.length!==2||(LC_MZV.inteligencias||[]).indexOf(cab[0])<0||(LC_MZV.bloom||[]).indexOf(cab[1])<0||!idea) return null;
    return {im:cab[0], bl:cab[1], idea:idea};
  }
  function lcMatrizVivoHtml(){
    if(practicaPosible()) return '<div class="lc-practica lc-mzv-ctl" aria-live="polite"><p class="lc-pr-cargando">Conectando con la clase…</p></div>';
    return '<p class="lc-pr-al">'+(st.alumno?'Cuando tu Comandante abra la matriz, te saldrá abajo: elige <b>talento</b> y <b>nivel</b> y escribe tu actividad.'
      :'La matriz se llena en clase: cada recluta manda un cruce desde su móvil.')+'</p>';
  }
  function montarMatrizVivo(el){
    var ctl=el.querySelector('.lc-mzv-ctl'), M=window.SG&&window.SG.MOTOR, G=window.GP&&window.GP.leccion;
    if(!ctl||!M||!G||!practicaPosible()) return null;
    var cur={p:null, de:'', resp:[], ocupado:false, tema:String(LC_MZV.tema||'')}, pararR=null, vivo=true, total=(LC_MZV.inteligencias||[]).length*(LC_MZV.bloom||[]).length;
    var pinta=function(){
      if(!vivo) return;
      var p=cur.p, abierta=!!(p&&p.abierta&&esMatrizVivo(p)), mia=cur.de&&p&&p.id===cur.de;
      var lista=(mia?cur.resp:[]).map(function(r){ var c=cruceMzv(r.texto); return c?{col:c.im, fila:c.bl, texto:c.idea, quien:r.alias||'Recluta'}:null; }).filter(Boolean);
      var R=G.cruces(el, lista), h='';
      if(!abierta){
        h+='<label class="lc-mzv-tema"><span>El tema</span><input type="text" maxlength="80" data-mzv-tema placeholder="Por ejemplo, el agua"></label>'
          +'<button type="button" class="btn primary" data-mzv="abrir"'+(cur.ocupado?' disabled':'')+'>Abrir la matriz en sus móviles</button>'
          +(p&&p.abierta&&!esMatrizVivo(p)?'<p class="lc-pr-pista"><b>Cierra la pregunta en directo que tienes abierta.</b></p>':'');
      } else h+='<p class="lc-mzv-t">Tema: <b>'+esc(String(p.texto).slice(LC_MZV.prefijo.length))+'</b></p>';
      if(R.cruces||abierta){
        h+='<div class="lc-pr-cifras"><span class="lc-pr-c ok"><b>'+R.cruces+'</b> cruce'+(R.cruces===1?'':'s')+'</span><span class="lc-pr-c voy"><b>'+R.casillas+'</b> de '+total+' casillas</span></div>';
        var vac=R.vacias.columnas.concat(R.vacias.filas);
        if(R.cruces&&vac.length) h+='<p class="lc-pr-nombres"><b>Sin nadie:</b> '+vac.map(function(x){ return '<span>'+esc(x)+'</span>'; }).join('')+'</p>';
      }
      if(abierta) h+='<button type="button" class="btn min" data-mzv="cerrar"'+(cur.ocupado?' disabled':'')+'>Cerrar la matriz</button>';
      if(ctl.getAttribute('data-h')!==h){
        ctl.setAttribute('data-h', h); ctl.innerHTML=h;
        var t=ctl.querySelector('[data-mzv-tema]'); if(t) t.value=cur.tema;   // (el valor, fuera de la huella: escribir no repinta)
      }
    };
    var pararE=M.vigilarEnVivo(st.per, function(d){
      var p=(d||{}).pregunta; cur.p=(p&&p.id)?p:null;
      if(esMatrizVivo(cur.p) && cur.p.id!==cur.de){
        cur.de=cur.p.id; cur.resp=[]; if(pararR) pararR();
        pararR=M.vigilarRespuestas(st.per, cur.p.id, function(l){ cur.resp=l||[]; pinta(); });
      }
      pinta();
    });
    ctl.addEventListener('input', function(e){ if(e.target.hasAttribute&&e.target.hasAttribute('data-mzv-tema')) cur.tema=e.target.value; });
    ctl.addEventListener('keydown', function(e){ if(e.target.hasAttribute&&e.target.hasAttribute('data-mzv-tema')){ e.stopPropagation(); if(e.key==='Enter'){ var b=ctl.querySelector('[data-mzv="abrir"]'); if(b) b.click(); } } });   // (las flechas no pasan de diapositiva)
    ctl.addEventListener('click', function(e){
      if(e.target.closest&&e.target.closest('.lc-mzv-tema')){ e.stopPropagation(); return; }
      var b=e.target.closest&&e.target.closest('[data-mzv]'); if(!b) return;
      e.stopPropagation();
      var a=b.getAttribute('data-mzv'), tema=String(cur.tema||'').trim();
      if(a==='abrir'&&!tema){ var t=ctl.querySelector('[data-mzv-tema]'); if(t) t.focus(); return; }
      cur.ocupado=true; pinta();
      var hecho=function(){ cur.ocupado=false; pinta(); };
      var fallo=function(err){ cur.ocupado=false; pinta(); if(window.SG&&window.SG.avisar) window.SG.avisar('No ha funcionado', (err&&err.message)||String(err), true); };
      if(a==='abrir') M.lanzarPregunta(st.per, LC_MZV.prefijo+tema, st.miNombre||'').then(hecho, fallo);
      else if(a==='cerrar') M.cerrarPregunta(st.per).then(hecho, fallo);
    });
    return function(){ vivo=false; try{ if(pararE) pararE(); if(pararR) pararR(); }catch(e){} };
  }
  /**
   * ════════ 🔴 11-nov (2) · LA PRÁCTICA EN VIVO: «ME HE ATASCADO» Y LA GALERÍA ════════
   *
   * Sobre la pregunta en directo de siempre (lanzarPregunta / vigilarRespuestas / responderPregunta): sin servidor nuevo. El
   * docente abre «el tablero» en «Manos a la obra» (una pregunta cuyo texto empieza por SG_PRACTICA.prefijo); a cada recluta le
   * salta en la Nave y en la sesión con «Voy bien», «Me he atascado» y una caja para pegar su enlace (lo puede cambiar). Aquí:
   * cuántos van bien, cuántos tienen ya enlace y QUIÉN está atascado; y en la galería, los enlaces, con el visor.
   * Solo el docente con grupo y en directo (no en diferido ni en la presentación del alumnado).
   */
  var LC_PRAC=window.SG_PRACTICA||{prefijo:'Manos a la obra · ', texto:'', atascado:'Me he atascado', voy:'Voy bien'};
  function esPractica(p){ return !!(p&&p.id&&String(p.texto||'').indexOf(LC_PRAC.prefijo)===0); }
  /** voy · atascado · enlace (con su url) */
  function estadoPractica(txt){
    var t=String(txt||'').trim(), u=t.match(/https?:\/\/[^\s<>"']+/i);
    if(u) return {k:'enlace', url:u[0].replace(/[).,;]+$/,'')};
    if(t.toLowerCase()===String(LC_PRAC.atascado).toLowerCase()||/atascad/i.test(t)) return {k:'atascado'};
    return {k:'voy', txt:t};
  }
  /**
   * 🔴 29-nov · ¿RETO O TAREA DE CLASE? Norberto, en «Manos a la obra» del tema 5: «realmente no entiendo este reto. ¿Es reto o es
   * tarea de clase?». Las dos cosas, y no lo decía: cada práctica lleva en el dato el reto al que sirve (`reto`, LECCIONES) y aquí
   * se dice cuál es, si se hace entero en clase (relámpago) o es el primer paso de uno que se entrega después, con «Ver el reto».
   */
  function lcRetoDeLaPractica(d){
    var id=d&&d.reto; if(!id) return '';
    var r=filaReto(id, true); if(!r) return '';   // (en un PUA, una práctica de un reto que no tiene es solo de clase)
    var t=tituloReto(r[1]), rel=/^L\d$/.test(id), act=/^X\d$/.test(id);
    var que=rel?'Esta práctica <b>es vuestro reto relámpago «'+esc(t)+'»</b>: se hace aquí, en clase, y se registra en la Nave con el enlace.'
      :act?'Esta práctica es el primer paso de la <b>'+esc(t.replace(/\s*entregada.*$/i,''))+'</b>: se termina y se entrega después.'
      :'Esta práctica es el primer paso del <b>'+esc(etiquetaReto(r[1]).toLowerCase())+' «'+esc(t)+'»</b>: se termina en casa y se registra en la Nave.';
    return '<div class="lc-su-reto"><p>'+que+'</p>'+botonReto(id)+'</div>';
  }
  /**
   * 🔴 29-nov · EL TABLERO DE OTRA CLASE NO SE ENSEÑA COMO SI FUERA DE HOY. Norberto: «creo que se ha quedado colgado. Ahora estoy
   * preparando la clase y aparece eso. En la clase anterior también aparecía». El tablero es la pregunta en directo del grupo: se
   * queda abierta hasta que alguien la cierra, y al preparar la clase siguiente salían sus cifras y su «A ayudar». Ahora, un tablero
   * abierto hace más de LC_PRAC_VIEJO se dice que es de otra clase (con su día), sin sus cifras, y se abre el de hoy con un botón
   * (abrir uno nuevo sustituye al viejo); la galería tampoco enseña los enlaces de otra clase.
   */
  var LC_PRAC_VIEJO=6*36e5;
  function msDe(t){
    if(!t) return 0; if(typeof t==='number') return t; if(t.toMillis) return t.toMillis();
    if(t.seconds!=null) return t.seconds*1000; if(t._seconds!=null) return t._seconds*1000;
    var d=new Date(t).getTime(); return isNaN(d)?0:d;
  }
  function practicaVieja(p){ var ms=msDe(p&&p.t); return !!ms && Date.now()-ms>LC_PRAC_VIEJO; }
  function diaCorto(p){ var ms=msDe(p&&p.t); if(!ms) return ''; try{ return new Date(ms).toLocaleDateString('es-ES',{weekday:'long', day:'numeric', month:'long'}); }catch(e){ return ''; } }
  function practicaPosible(){ return !st.alumno && !!st.per && !DIFERIDO && !!(window.SG&&window.SG.MOTOR&&window.SG.MOTOR.vigilarEnVivo); }
  function lcPracticaHtml(modo){
    if(practicaPosible()) return '<div class="lc-practica lc-pr-'+modo+'" aria-live="polite"><p class="lc-pr-cargando">Conectando con la clase…</p></div>';
    if(st.alumno && modo==='manos') return '<p class="lc-pr-al">Cuando tu Comandante abra el tablero, te saldrá abajo: <b>«'+esc(LC_PRAC.voy)+'»</b>, <b>«'+esc(LC_PRAC.atascado)+'»</b> o pega tu enlace.</p>';
    if(modo==='galeria') return '<p class="lc-pr-al">La galería se llena en clase con los enlaces que pegáis en «Manos a la obra».</p>';
    return '';
  }
  function montarPractica(modo){
    return function(el){
      var caja=el.querySelector('.lc-practica'), M=window.SG&&window.SG.MOTOR;
      if(!caja||!M||!practicaPosible()) return null;
      var cur={p:null, de:'', resp:[], ocupado:false}, pararR=null, vivo=true;
      var pinta=function(){
        if(!vivo) return;
        var p=cur.p, vieja=!!(p&&esPractica(p)&&practicaVieja(p)), abierta=!!(p&&p.abierta&&esPractica(p))&&!vieja, mia=cur.de&&p&&p.id===cur.de&&!vieja;
        var R=mia?cur.resp:[], E=R.map(function(r){ return {r:r, e:estadoPractica(r.texto)}; });
        var cuenta=function(k){ return E.filter(function(x){ return x.e.k===k; }); };
        var en=cuenta('enlace'), at=cuenta('atascado'), vo=cuenta('voy');
        var h='';
        if(modo==='manos'){
          if(vieja&&p.abierta) h+='<p class="lc-pr-viejo">Sigue abierto el tablero de otra clase'+(diaCorto(p)?' (del '+esc(diaCorto(p))+')':'')+'. Sus respuestas no se cuentan aquí.</p>'
            +'<div class="lc-bots"><button type="button" class="btn primary" data-lc-pr="abrir"'+(cur.ocupado?' disabled':'')+'>Abrir el de hoy</button>'
            +'<button type="button" class="btn min" data-lc-pr="cerrar"'+(cur.ocupado?' disabled':'')+'>Solo cerrarlo</button></div>';
          else if(!abierta) h+='<button type="button" class="btn primary" data-lc-pr="abrir"'+(cur.ocupado?' disabled':'')+'>Abrir el tablero en sus móviles</button>'
            +'<p class="lc-pr-pista">Les sale en la Nave y en la sesión: «'+esc(LC_PRAC.voy)+'», «'+esc(LC_PRAC.atascado)+'» o pegar su enlace.'
            +(p&&p.abierta&&!esPractica(p)?' <b>Cierra la pregunta en directo que tienes abierta.</b>':'')+'</p>';
          else h+='<div class="lc-pr-cifras"><span class="lc-pr-c ok"><b>'+en.length+'</b> con enlace</span><span class="lc-pr-c voy"><b>'+vo.length+'</b> '+esc(LC_PRAC.voy.toLowerCase())+'</span>'
            +'<span class="lc-pr-c at"><b>'+at.length+'</b> atascado'+(at.length===1?'':'s')+'</span></div>'
            +(at.length?'<p class="lc-pr-nombres"><b>A ayudar:</b> '+at.map(function(x){ return '<span>'+esc(x.r.alias||'?')+'</span>'; }).join('')+'</p>':'')
            +'<button type="button" class="btn min" data-lc-pr="cerrar"'+(cur.ocupado?' disabled':'')+'>Cerrar el tablero</button>';
        } else {
          h+='<p class="lc-pr-pista"><b>'+en.length+'</b> enlace'+(en.length===1?'':'s')+(abierta?' · el tablero sigue abierto: van llegando':'')+'</p>';
          h+=en.length?'<div class="lc-galeria">'+en.map(function(x, i){
              var host=''; try{ host=new URL(x.e.url).hostname.replace(/^www\./,''); }catch(e){}
              var gen=/(^|\.)genial(ly)?\.(com|ly)$/.test(host);
              return '<div class="lc-gal-t" style="--i:'+i+'"><b>'+esc(x.r.alias||'Recluta')+'</b><span>'+esc(host)+'</span><div class="lc-bots">'
                +(gen?'<button type="button" class="btn primary min" data-lc-ver="'+esc(x.e.url)+'" data-lc-tit="'+esc(x.r.alias||'')+'">Verlo aquí</button>':'')
                +'<a class="btn min" href="'+esc(x.e.url)+'" target="_blank" rel="noopener">Abrir aparte &#8599;</a></div></div>'; }).join('')+'</div>'
            :'<p class="lc-pr-vacia">Aún no ha llegado ningún enlace. '+(abierta?'En cuanto lo peguen, aparece aquí.':'Abre el tablero en «Manos a la obra».')+'</p>';
        }
        if(caja.getAttribute('data-h')!==h){ caja.setAttribute('data-h', h); caja.innerHTML=h; }
      };
      var pararE=M.vigilarEnVivo(st.per, function(d){
        var p=(d||{}).pregunta; cur.p=(p&&p.id)?p:null;
        if(esPractica(cur.p) && cur.p.id!==cur.de){
          cur.de=cur.p.id; cur.resp=[]; if(pararR) pararR();
          pararR=M.vigilarRespuestas(st.per, cur.p.id, function(l){ cur.resp=l||[]; pinta(); });
        }
        pinta();
      });
      caja.addEventListener('click', function(e){
        var b=e.target.closest&&e.target.closest('[data-lc-pr]'); if(!b) return;
        e.stopPropagation();
        var a=b.getAttribute('data-lc-pr'); cur.ocupado=true; pinta();
        var hecho=function(){ cur.ocupado=false; pinta(); };
        var fallo=function(err){ cur.ocupado=false; pinta(); if(window.SG&&window.SG.avisar) window.SG.avisar('No ha funcionado', (err&&err.message)||String(err), true); };
        if(a==='abrir') M.lanzarPregunta(st.per, LC_PRAC.prefijo+LC_PRAC.texto, st.miNombre||'').then(hecho, fallo);
        else if(a==='cerrar') M.cerrarPregunta(st.per).then(hecho, fallo);
      });
      return function(){ vivo=false; try{ if(pararE) pararE(); if(pararR) pararR(); }catch(e){} };
    };
  }

  // ---------- pintado ----------
  /**
   * Los tres tiempos de la clase, a la vista del docente (y de quien mira la pantalla): en cuál
   * estamos y qué queda. Con `?tramo=` solo se enseña el que toca, marcando que hay más antes o
   * después. Es un rótulo, no un menú: no se navega desde aquí para no tentar a nadie en directo.
   */
  var TRAMOS=[['ap','1 · Apertura'],['pr','2 · Despegue'],['ci','3 · Cierre']];
  /**
   * 17-sep · Y SE PULSAN. Norberto: «sería fantástico hacer clic e ir directamente a esas sesiones». Cada tiempo lleva a
   * su primera diapositiva; el que está en el Genially (cuando la sesión va dentro de él) no se pulsa.
   */
  function tramos(){
    if(st.pres||st.act) return '';   // 26-sep · la presentación y las actividades no tienen inicio, Genially y cierre: son de una pieza
    var hay={}; st.slides.forEach(function(x){ hay[x.t||'ap']=true; });
    return '<div class="ses-tramos" id="ses-tramos" role="navigation" aria-label="Los tres tiempos de la clase">'+TRAMOS.map(function(x){
      var suyo=hay[x[0]];
      return '<button type="button" class="tr'+(suyo?'':' fuera')+'" data-t="'+x[0]+'"'
        +(suyo?' title="Ir a '+esc(x[1].replace(/^\d · /,''))+'"':' disabled title="Este tiempo va en tu Genially"')+'>'
        +esc(x[1])+(suyo?'':' · en el Genially')+'</button>';
    }).join('')+'</div>';
  }
  function irATramo(t){
    for(var k=0;k<st.slides.length;k++){ if((st.slides[k].t||'ap')===t){ if(k!==st.i) ir(k); break; } }
    var mazo=root.querySelector('#mazo'); if(mazo) try{ mazo.focus({preventScroll:true}); }catch(e){}
  }

  /**
   * 17-sep · LOS DOS BOTONES DE PROYECTAR, DENTRO DE LA PRESENTACIÓN: pantalla completa (también con la tecla F) y, desde
   * la web, abrir la sesión en una ventana aparte. Discretos, arriba a la derecha, junto al contador.
   */
  var IC_PANTALLA='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var IC_SALIR='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var IC_VENTANA='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M14 4h6v6M20 4l-8 8M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var IC_NOTAS='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 3h11a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6zM6 3v18M10 8h5M10 12h5M10 16h3" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  /**
   * 🔴 17-oct · LAS NOTAS FUERA DE LO QUE SE PROYECTA (Norberto: «el docente comparte su pantalla en clase»; «la mayoría van a ir a
   * pelo… un guion o unas recomendaciones de cómo interactuar con esa diapositiva sería fantástico»). La pieza es del motor (GamificaPro
   * sdk/notas.js, `GP.notas`, la misma de DPG): «Notas en otra ventana» (sigue la diapositiva por el mismo navegador) y «Notas en el
   * móvil» (un QR a notas.html; solo el equipo docente del grupo, también en las reglas: mod_notas). Aquí, qué se manda: el título y el
   * guion de esta diapositiva y de la siguiente (window.SG_GUIONES, de _guiones_sg.json: por su `k`, o «s3:k», «act1:k», «pres:k» para
   * una sesión concreta) y, en la primera, el consejo del Capitán. El recluta no lo manda nunca.
   */
  var NOTAS={em:null};
  function urlNotas(){ return new URL(window.GP.notas.enlace('', st.per||'demo'), location.href).toString(); }
  function notasFuera(){
    if(!NOTAS.em) NOTAS.em=window.GP.notas.emisor({ per:st.per||'demo', url:urlNotas(), alCambiar:function(e){
      Array.prototype.forEach.call(document.querySelectorAll('[data-notas-ventana]'),function(b){ b.classList.toggle('on', e.ventana); });
    } });
    return NOTAS.em;
  }
  function claveSes(){ return st.act?'act'+st.act:st.pres?'pres':'s'+st.sem; }
  function guionPorDefecto(sl){ var G=window.SG_GUIONES||{}; return (sl&&(G[claveSes()+':'+sl.k]||G[sl.k]||sl.guion))||null; }
  // 17-oct · lo de cada docente: las suyas, de su perfil (mod_profes/stargate__<uid>: `notas`, `notasOn`, `notasBase`; valen para todos
  // sus grupos), se editan en la ventana de notas o en el móvil; aquí se escucha el perfil y se manda el guion que toca (GP.notas.efectivo)
  function guionDe(sl){ var N=window.GP&&window.GP.notas; return N?N.efectivo(guionPorDefecto(sl), NOTAS.perfil, claveSes(), sl&&sl.k||''):{guion:guionPorDefecto(sl)}; }
  // (escuchar el perfil una vez: las notas de la clase y las de la rueda, al día)
  function oirPerfil(){
    var N=window.GP&&window.GP.notas; if(!N||NOTAS.oye||!st.yo) return;
    var huella=function(){ return JSON.stringify(ocultasOjo())+'|'+(N.ajusteDe?N.ajusteDe(NOTAS.perfil,'presentacion'):''); };
    NOTAS.oye=N.escucharPerfil(function(p){ var antes=huella(); NOTAS.perfil=p;
      if(NOTAS.oye&&huella()!==antes) repintarOjo();   // 29-nov · el ojo: lo que ha ocultado, fuera de su clase (7-dic: y Genially o lecciones)
      if(NOTAS.oye) publicarNotas(); if(NOTAS.rueda&&NOTAS.rueda.rejilla) NOTAS.rueda.rejilla.alDia(); })||true;
  }
  // 19-oct · las notas de cada diapositiva de esta clase, editables en la rueda «Configurar las diapositivas» (GP.mazo.notasRejilla)
  function notasRueda(){
    var N=window.GP&&window.GP.notas; if(!N||st.alumno||!st.slides.length) return null;
    oirPerfil();
    var vistas={}, items=st.slides.filter(function(sl){ if(!sl||!sl.k||vistas[sl.k]) return false; vistas[sl.k]=1; return true; })
      .map(function(sl){ return { k:sl.k, titulo:sl.rot||sl.k, eti:'', sl:sl }; });
    NOTAS.rueda={ items:items,
      ver:function(it){ var e=guionDe(it.sl); return { lineas:e.guion||[], propias:!!e.propio }; },
      guardar:function(it, lin){ return N.guardarMia(claveSes(), it.k, lin, guionPorDefecto(it.sl)); },
      original:function(it){ return N.guardarMia(claveSes(), it.k, [], guionPorDefecto(it.sl)); },
      puede:function(){ return !!NOTAS.perfil; },
      html:function(lin){ return N.html(lin); } };
    return NOTAS.rueda;
  }
  function publicarNotas(){
    var N=window.GP&&window.GP.notas; if(!N||PRES||st.alumno||!st.slides.length) return;
    oirPerfil();
    var sl=st.slides[st.i], sg=st.slides[st.i+1], s=semanas()[st.sem-1]||{}, e=guionDe(sl);
    var parte=function(x, i, g){ return { titulo:x.rot||'', guion:g, nota:i===0&&s.consejo&&!st.act?'El consejo del Capitán: '+s.consejo:'' }; };
    var ses=st.act?'La sesión de la Actividad '+st.act:st.pres?'La presentación de la asignatura':'Semana '+st.sem+(s.tema_n?' · Tema '+s.tema_n:'');
    notasFuera().publicar(N.paquete(parte(sl, st.i, e.guion), sg?parte(sg, st.i+1, guionDe(sg).guion):null, { i:st.i, de:st.slides.length, sesion:ses,
      ses:claveSes(), clave:sl.k||'', propio:e.propio, base:e.base, cambiado:e.cambiado, tiene:e.tiene }));
  }
  document.addEventListener('click', function(ev){
    var N=window.GP&&window.GP.notas; if(!N||!ev.target.closest) return;
    if(ev.target.closest('[data-notas-ventana]')){ ev.preventDefault(); var em=notasFuera(); publicarNotas();
      if(em.estado().ventana) em.cerrar(); else if(!em.abrir()) alert('El navegador no ha dejado abrir la ventana: permite las ventanas emergentes de esta web y vuelve a probar.'); }
    else if(ev.target.closest('[data-notas-movil]')){ ev.preventDefault(); publicarNotas(); N.ventanaQR({ emisor:notasFuera(), url:urlNotas(), QR:window.QRCode }); }
  });
  /**
   * 🔴 17-oct · EL MODO PRESENTADOR (Norberto: «el modo presentador va también a STARGATE, igual que en DPG»). La pieza es del motor
   * (GamificaPro sdk/presentador.js, `GP.presentador`, la misma de DPG). Al pulsar «Emitir en directo», la pregunta «Una pantalla ·
   * simple» / «Dos pantallas · presentador» (la primera vez, simple; con «Recordar mi elección», ya no se pregunta). Quien elige
   * «simple» sigue exactamente como hoy. Con «dos pantallas», la presentación (sesion.html?…&presentar=1) va en una ventana aparte, la
   * que se comparte: solo la diapositiva, sigue a esta y 🔴 no escribe nada (ni emite, ni notas). Esta se queda como mando, con la
   * siguiente en pequeño y las notas. Para cambiar: el icono de las dos pantallas, junto a los demás. Sin avisos ni visitas nuevas.
   */
  var PRES=q.get('presentar')==='1', GPP=window.GP&&window.GP.presentador, PRES_CLAVE='sg-sesion';
  /*
   * 🔴 16-nov · DOS PANTALLAS, AL REVÉS (Norberto: «quiero que la ventana que se abre sea el panel del docente y la que se queda en la
   * página sea lo que ve el estudiante»; lo mismo que DPG hizo hoy, web-camino clase.js). `&aparte=1`: en la ventana emergente, el MANDO
   * (la sesión entera del docente, en la misma diapositiva y emitiendo si ya emitía: `&i=` y `&directo=1`); en la pestaña de siempre, que
   * pasa a presentación (`&presentar=1&aparte=1`), «Volver a una pantalla» y «Abrir mi panel», que solo salen al mover el ratón.
   */
  var APARTE=q.get('aparte')==='1', MANDO_APARTE=APARTE&&!PRES;
  var I_URL=q.get('i')!=null&&q.get('i')!==''?Math.max(0, parseInt(q.get('i'),10)||0):null, DIR_URL=q.get('directo')==='1';
  if(I_URL!=null||DIR_URL) try{ var uL=new URL(location.href); uL.searchParams.delete('i'); uL.searchParams.delete('directo'); history.replaceState(null,'',uL); }catch(e){}
  if(PRES) document.body.classList.add('embed','ses-presenta');
  var PZ={m:null, p:null, on:false, vista:null, ini:false, salta:false};
  var IC_DOS='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M2 6h9v7H2zM13 6h9v7h-9zM5 17h3M6.5 13v4M16 17h3M17.5 13v4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  /** Lo que viaja: lo mismo que se emite al directo (sin esperar a que el directo esté encendido). */
  function estadoSesion(){
    var o=ocurrencia(st.i); if(!o) return null;
    var sl=st.slides[st.i]||{};
    return {activa:true, sem:st.sem, pres:!!st.pres, act:st.act||0, k:o.k, n:o.n, f:st.f||0, i:st.i, de:st.slides.length,
      rot:String(sl.rot||'').slice(0,80), mazo:mazoParaEmitir(), t:Date.now(), por:st.miNombre||''};
  }
  function presMandar(){ if(PZ.m&&PZ.on){ var e=estadoSesion(); if(e) PZ.m.mandar(e); } }
  /** La URL de esta sesión con cambios (null quita el parámetro); siempre con su semana y sin «embed» ni «ventana». */
  function urlCon(c){
    var u=new URL(location.href); u.searchParams.set('sem', st.sem); u.searchParams.delete('embed'); u.searchParams.delete('ventana');
    Object.keys(c||{}).forEach(function(k){ if(c[k]==null) u.searchParams.delete(k); else u.searchParams.set(k, String(c[k])); });
    return u.toString();
  }
  function presUrl(){ return urlCon({ presentar:'1' }); }
  /** 16-nov · en la presentación de la pestaña de siempre: volver a ser la sesión del docente (y seguir emitiendo si emitía el mando). */
  function presVolver(emitia){ location.replace(urlCon({ presentar:null, aparte:null, directo:emitia?'1':null })); }
  /** 16-nov · «Abrir mi panel»: si se ha cerrado la ventana del mando, otra vez (es un clic: el navegador la deja abrir). */
  function presPanel(){
    var w=GPP?GPP.abrir(urlCon({ presentar:null, aparte:'1' }), (st.per||'demo')+'_mando'):null;
    if(!w) alert('El navegador ha bloqueado la ventana de tu panel: permite las ventanas emergentes de esta web y vuelve a probar.');
  }
  /** 16-nov · en la presentación de la pestaña de siempre, los dos botones (solo se ven al mover el ratón, como en DPG). */
  function presBotonesAparte(){
    if(!PRES||!APARTE||document.getElementById('ses-pres-aparte')) return;
    var d=document.createElement('div'); d.id='ses-pres-aparte'; d.className='ses-pres-aparte';
    d.innerHTML='<button type="button" class="btn min" data-pa="panel">Abrir mi panel</button><button type="button" class="btn min" data-pa="una">Volver a una pantalla</button>';
    d.addEventListener('click', function(ev){ var b=ev.target.closest('[data-pa]'); if(!b) return;
      if(b.getAttribute('data-pa')==='panel') presPanel(); else { if(PZ.p) PZ.p.destruir(); presVolver(false); } });
    document.body.appendChild(d);
    var t=null, mueve=function(){ d.classList.add('on'); clearTimeout(t); t=setTimeout(function(){ d.classList.remove('on'); }, 2500); };
    document.addEventListener('pointermove', mueve); mueve();
  }
  function presIniciar(){
    if(PZ.ini||!GPP||st.alumno) return; PZ.ini=true;
    if(PRES){ presBotonesAparte();
      PZ.p=GPP.presentacion({ per:st.per||'demo', alEstado:seguirMando, alAcc:function(a){
        if(/^volver(:1)?$/.test(a)){ if(APARTE) presVolver(a==='volver:1'); return; }
        if(lupaDesde(a)) return;
        // 16-nov · el visor de ejemplos («Verlo aquí» / «Cerrar») que se abre en el mando sale también aquí
        var v=/^lcver:(\d+)$/.exec(a), bv=v&&root.querySelectorAll('.lienzo [data-lc-ver]')[+v[1]]; if(bv){ bv.click(); return; }
        if(a==='lcx'){ var bx=root.querySelector('.lienzo .lc-visor:not([hidden]) .lc-visor-x'); if(bx) bx.click(); return; }
        var m=/^yt:(\d+)$/.exec(a), y=m&&root.querySelectorAll('.lienzo .yt')[+m[1]]; if(y) y.click(); } }); return; }
    // (11-nov · al cargar, una presentación que ya estaba abierta no enciende el mando sola, salvo con «dos pantallas» recordado: la que
    // Chrome reabre al reiniciar como pestaña normal lo hacía temblar. Para volver a ella, el icono: reutiliza esa misma ventana)
    PZ.m=GPP.mando({ per:st.per||'demo', ignorar:!MANDO_APARTE&&GPP.recordado(PRES_CLAVE)!=='presentador', alCambiar:presOn, alPide:presMandar,
      alTecla:function(key, shift){ document.dispatchEvent(new KeyboardEvent('keydown',{key:key, shiftKey:shift})); } });
    // 16-nov · «Verlo aquí» y «Cerrar» del visor de ejemplos: se abre aquí y también en la presentación (lo que ve la clase)
    document.addEventListener('click', function(ev){
      if(!PZ.on||!ev.target.closest) return;
      var b=ev.target.closest('.lienzo [data-lc-ver]');
      if(b){ PZ.m.acc('lcver:'+Array.prototype.indexOf.call(root.querySelectorAll('.lienzo [data-lc-ver]'), b)); return; }
      if(ev.target.closest('.lienzo .lc-visor-x')) PZ.m.acc('lcx');
    }, true);
    // (en el mando, el vídeo suena en la presentación)
    document.addEventListener('click', function(ev){
      if(!PZ.on||!ev.target.closest) return; var y=ev.target.closest('.lienzo .yt'); if(!y||y.classList.contains('on')) return;
      ev.stopPropagation(); ev.preventDefault(); PZ.m.acc('yt:'+Array.prototype.indexOf.call(root.querySelectorAll('.lienzo .yt'), y));
    }, true);
  }
  /** En la presentación: la diapositiva del mando (como la sigue el recluta, sin bloqueos ni rótulos). */
  function seguirMando(s){
    if(!s||!st.slides.length) return;
    // 29-nov · las que el docente oculta con el ojo, tampoco en la presentación (van en su mazo)
    var oj=s.mazo&&Array.isArray(s.mazo.ojo)?s.mazo.ojo.map(String):[], otroOjo=JSON.stringify(oj)!==JSON.stringify(PZ.ojo||[]); PZ.ojo=oj;
    var lec=!!(s.mazo&&s.mazo.lec); if(lec!==!!PZ.lec){ PZ.lec=lec; otroOjo=true; }   // 7-dic · Genially o lecciones, como el mando
    if(!!s.pres!==!!st.pres || Number(s.act||0)!==Number(st.act||0) || (Number(s.sem)&&Number(s.sem)!==Number(st.sem))){
      st.pres=!!s.pres; st.act=Number(s.act)||0; if(Number(s.sem)) st.sem=Number(s.sem); st.i=0; pintar(); }
    else if(otroOjo) pintar();
    var va=dondeVa(s), i=va.i;
    if(i>=0&&i!==st.i) ir(i, false, true);
    if(i>=0&&i===st.i&&s.f!=null){ var sl=st.slides[i], f=Math.max(0, Math.min((sl&&sl.frag)||0, Number(s.f)||0)); if(f!==st.f){ st.f=f; frags(); } }
  }
  function presOn(on){
    PZ.on=!!on;
    document.body.classList.toggle('ses-mando-on', PZ.on);
    // 11-nov · en la sesión abierta en «ventana aparte» (embed) el icono no se pintaba: presentando, no había cómo volver a una pantalla
    var ctl=root.querySelector('.ses-ctl');
    if(PZ.on&&ctl&&!ctl.querySelector('[data-ses-presentar]')){ var cu=ctl.querySelector('.cuenta'), mm=ctl.querySelector('#ses-mas-m'); (mm||ctl).insertAdjacentHTML('beforeend', presBoton()); if(cu&&!mm) ctl.appendChild(cu); }
    Array.prototype.forEach.call(document.querySelectorAll('[data-ses-presentar]'),function(b){ b.classList.toggle('on', PZ.on); });
    var p=document.getElementById('ses-mando');
    if(PZ.on&&!p){
      p=document.createElement('aside'); p.id='ses-mando'; p.className='ses-mando'; p.setAttribute('aria-label','Tu centro de mando');
      p.innerHTML='<div class="ses-mando-cab"><b>'+(MANDO_APARTE?'Tu panel':'Presentando en otra ventana')+'</b><span>'+(MANDO_APARTE?'Tu clase ve la otra pestaña: compártela o proyéctala. Desde aquí la pasas y sale al momento.':'Comparte o proyecta esa ventana: desde aquí la pasas y sale al momento.')+'</span>'
        +'<button type="button" class="btn min" data-ses-mando-cerrar>Volver a una pantalla</button></div>'
        +'<div class="ses-mando-sig"><small id="ses-mando-sig-t">La siguiente</small><div class="ses-mando-mini" id="ses-mando-mini"></div></div><div class="ses-mando-notas" id="ses-mando-notas"></div>';
      root.parentNode.insertBefore(p, root.nextSibling);
      p.querySelector('[data-ses-mando-cerrar]').onclick=presUna;
    }
    if(p) p.hidden=!PZ.on;
    if(p&&PZ.on&&window.GP&&window.GP.divisor) window.GP.divisor.poner('#mazo .lienzo', { antes:p, clave:'sg-mando', reserva:56, min:200, texto:'Arrastra para agrandar o achicar la diapositiva (doble clic: el tamaño de serie)' });   // (19-oct · GamificaPro sdk/divisor.js)
    if(PZ.on){
      var N=window.GP&&window.GP.notas;
      if(N&&!PZ.vista) PZ.vista=N.vista(document.getElementById('ses-mando-notas'), { per:st.per||'demo' });
      publicarNotas(); pintaSiguiente(); presMandar();
    } else if(PZ.vista){ PZ.vista.destruir(); PZ.vista=null; document.getElementById('ses-mando-notas').innerHTML='';
      var N2=window.GP&&window.GP.notas; if(N2) try{ var bn=new BroadcastChannel(N2.canal(st.per||'demo')); bn.postMessage({tipo:'adios'}); bn.close(); }catch(e){} }
  }
  function pintaSiguiente(){
    var caja=document.getElementById('ses-mando-mini'), t=document.getElementById('ses-mando-sig-t'); if(!caja) return;
    var s=st.slides[st.i+1];
    t.textContent=s?'La siguiente · '+(st.i+2)+' / '+st.slides.length:'Es la última';
    caja.innerHTML=s?'<div class="mazo ses-mini"><div class="lienzo">'+s.html+'</div></div>':'';
    var m=caja.firstChild; if(!m) return;
    var escala=function(){ var w=caja.clientWidth; if(w) m.style.transform='scale('+(w/1100).toFixed(4)+')'; };
    escala(); if(window.ResizeObserver&&!caja._ro) (caja._ro=new ResizeObserver(function(){ var x=caja.firstChild; if(x){ m=x; escala(); } })).observe(caja);
  }
  function presAbrir(){
    if(MANDO_APARTE) return true;   // (ya es el mando aparte: la presentación es la pestaña de la que salió)
    // 16-nov · al revés: la emergente es el mando (esta sesión, en la misma diapositiva y emitiendo si emitía) y esta pestaña, la presentación
    var w=GPP&&PZ.m?GPP.abrir(urlCon({ presentar:null, aparte:'1', i:st.i, directo:DIRECTO.on?'1':null }), (st.per||'demo')+'_mando'):null;
    if(!w){ alert('El navegador ha bloqueado la ventana de tu panel: sigues con una pantalla. Para usar dos, permite las ventanas emergentes de esta web y vuelve a probar.'); return false; }
    PZ.salta=true;   // (la emisión la sigue el mando: al irse, esta pestaña no la apaga)
    if(PZ.m){ PZ.m.destruir(); PZ.m=null; }
    location.replace(urlCon({ presentar:'1', aparte:'1' }));
    return true;
  }
  function presCerrar(){ if(PZ.m) PZ.m.cerrar(); presOn(false); }
  /** Volver a una pantalla (el icono y el botón del mando): cierra la presentación y, si «dos pantallas» estaba recordado, recuerda «una»
   *  (11-nov · antes el botón del mando no lo cambiaba y «Emitir en directo» volvía a abrir la ventana: «no me deja cambiar a una pantalla»). */
  function presUna(){
    if(GPP&&GPP.recordado(PRES_CLAVE)) GPP.recordar(PRES_CLAVE,'simple');
    // 16-nov · el mando aparte: la presentación vuelve a ser la sesión de siempre (emitiendo, si emitía este) y esta ventana se cierra.
    // (Sin «cierra»: si la pestaña la abrió la Nave, la presentación se cerraría entera en vez de volver)
    if(MANDO_APARTE){ if(PZ.m) PZ.m.acc(DIRECTO.on?'volver:1':'volver'); PZ.salta=DIRECTO.on; presOn(false);
      setTimeout(function(){ try{ window.close(); }catch(e){} }, 200); return; }
    presCerrar();
  }
  function presBoton(){ return '<button type="button" class="ses-ic ses-pres'+(PZ.on?' on':'')+'" data-ses-presentar title="Una o dos pantallas: la presentación en una ventana aparte (la que compartes) y esta como tu mando" aria-label="Presentar en otra ventana">'+IC_DOS+'<span>Una o dos pantallas</span></button>'; }
  function presAyuda(){
    GPP.ayuda({ nombre:'Presentación · STARGATE', nota:'El mando va en esta ventana: comparte solo la de la presentación.', alAbrir:presAbrir });
  }
  function presElegir(marcado){
    GPP.elegir({ clave:PRES_CLAVE, marcado:marcado, pie:'Comparte solo la ventana de la presentación', alAyuda:presAyuda,
      alElegir:function(m){ if(m==='presentador') presAbrir(); else if(PZ.on) presCerrar(); } });
  }
  /** Al pulsar «Emitir en directo» (es un clic: la ventana se puede abrir ahí mismo). */
  function presAlEmitir(){
    if(!GPP||!PZ.m||PZ.on) return;
    var r=GPP.recordado(PRES_CLAVE);
    if(r==='presentador') presAbrir(); else if(r!=='simple') presElegir(null);
  }
  document.addEventListener('click', function(ev){
    if(!ev.target.closest||!ev.target.closest('[data-ses-presentar]')||!GPP||!PZ.m) return;
    ev.preventDefault();
    if(PZ.on) presUna(); else presElegir('presentador');
  });
  function enPantalla(){ return !!(document.fullscreenElement||document.webkitFullscreenElement)||document.body.classList.contains('proyectando'); }
  /**
   * 🔴 23-dic · MENOS BOTONES (Norberto: «las clases en directo tienen muchos botones, podrías ocultarlos»). A la vista, lo que se usa
   * con la clase delante: emitir, la lupa y la pantalla completa. Lo que se pulsa una vez (ventana aparte, dos pantallas, notas, sonido y
   * la guía de NEBULA), en «Más», con su nombre. Las «Herramientas» viven en su pestaña del borde derecho (`ponerAula`). Y a pantalla
   * completa los mandos se van solos a los tres segundos y medio sin mover el ratón (`despierta`).
   */
  var MAS=false, IC_MAS='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="5" cy="12" r="2.1" fill="currentColor"/><circle cx="12" cy="12" r="2.1" fill="currentColor"/><circle cx="19" cy="12" r="2.1" fill="currentColor"/></svg>';
  function controles(){
    var fs=enPantalla();
    var ventana=(!EMBED?'<button type="button" class="ses-ic" data-ses-ventana title="Abrir la sesión en una ventana aparte, solo con la presentación" aria-label="Abrir en una ventana aparte">'+IC_VENTANA+'<span>En una ventana aparte</span></button>':'');
    var mas=st.alumno?'':ventana
      +((!EMBED||VENTANA||PZ.on)&&window.GP&&window.GP.presentador?presBoton():'')
      +(window.GP&&window.GP.notas?'<button type="button" class="ses-ic ses-notas" data-notas-ventana title="Notas en otra ventana (la que no compartes)" aria-label="Notas en otra ventana">'+IC_NOTAS+'<span>Notas en otra ventana</span></button>':'')
      +'<button type="button" class="ses-ic ses-son'+(suenaSesion()?'':' mudo')+'" id="ses-son" title="'+(suenaSesion()?'Quitar el sonido (M)':'Poner el sonido (M)')+'" aria-label="'+(suenaSesion()?'Quitar el sonido':'Poner el sonido')+'">'+(suenaSesion()?IC_SON:IC_MUDO)+'<span>'+(suenaSesion()?'Quitar el sonido':'Poner el sonido')+'</span></button>'
      // 28-sep · NEBULA, otra vez: repite la guía de lo que hay en pantalla (la primera vez sale sola)
      +(st.per&&st.yo&&window.SG&&SG.GUIA?'<button type="button" class="ses-ic ses-guia" id="ses-guia" title="Guíame otra vez (NEBULA)" aria-label="Guíame otra vez"><img src="assets/img/personajes/nebula.png" alt="" width="20" height="20" style="object-fit:contain"><span>Guíame otra vez</span></button>':'');
    return '<div class="ses-ctl">'
      +(!st.alumno&&st.per&&st.yo?'<button type="button" class="ses-directo'+(DIRECTO.on?' on':'')+'" id="ses-directo">'+(DIRECTO.on?'En directo':'Emitir<span class="sd-mas"> en directo</span>')+'</button>':'')
      +(st.alumno?ventana:'')
      +(window.GP&&window.GP.lupa?window.GP.lupa.botonHTML({ icono:LUPA_ICO, clase:'ses-ic ses-lupa', textos:{ lupa:'Lupa: pulsa donde quieras ampliar (Esc o 0 vuelven). Sin lupa, pulsar un texto lo abre grande' } }):'')
      +'<button type="button" class="ses-ic" id="ses-pantalla" title="'+(fs?'Salir de pantalla completa (F)':'Pantalla completa (F)')+'" aria-label="'+(fs?'Salir de pantalla completa':'Pantalla completa')+'">'+(fs?IC_SALIR:IC_PANTALLA)+'</button>'
      +(mas?'<div class="ses-mas"><button type="button" class="ses-ic'+(MAS?' on':'')+'" id="ses-mas-b" aria-expanded="'+MAS+'" aria-controls="ses-mas-m" title="Más opciones" aria-label="Más opciones">'+IC_MAS+'</button>'
        +'<div class="ses-mas-m" id="ses-mas-m"'+(MAS?'':' hidden')+'>'+mas+'</div></div>':'')
      +'<div class="cuenta">'+(st.i+1)+' / '+st.slides.length+'</div></div>';
  }
  function abrirMas(si){
    MAS=!!si; var b=root.querySelector('#ses-mas-b'), m=root.querySelector('#ses-mas-m'); if(!b||!m) return;
    m.hidden=!MAS; b.classList.toggle('on', MAS); b.setAttribute('aria-expanded', String(MAS));
  }
  document.addEventListener('click', function(ev){
    var t=ev.target; if(!t.closest) return;
    if(t.closest('#ses-mas-b')){ abrirMas(!MAS); return; }
    if(MAS&&!t.closest('#ses-son')) abrirMas(false);   // (al elegir o al pulsar fuera; el sonido se queda, para ver que ha cambiado)
  }, true);   // (en captura: al pulsar el sonido su icono se repinta, y ya no se sabría de qué botón era)
  document.addEventListener('keydown', function(e){ if(e.key==='Escape'&&MAS){ abrirMas(false); var b=root.querySelector('#ses-mas-b'); if(b) b.focus(); } });
  /** A pantalla completa, los mandos se van solos; vuelven al mover el ratón, tocar o llegar con el tabulador. */
  var QUIETO=0;
  var RATON='';
  function despierta(ev){
    // (el navegador manda «movimientos» sin que el ratón se mueva cuando cambia lo de debajo: esos no cuentan)
    if(ev&&ev.type==='pointermove'){ var xy=ev.screenX+','+ev.screenY; if(xy===RATON) return; RATON=xy; }
    clearTimeout(QUIETO); document.body.classList.remove('sg-quieto');
    if(enPantalla()) QUIETO=setTimeout(function(){ if(enPantalla()&&!MAS&&!(window.SG&&SG.GUIA&&SG.GUIA.activa&&SG.GUIA.activa())) document.body.classList.add('sg-quieto'); }, 3500);
  }
  ['pointermove','pointerdown','focusin','fullscreenchange','webkitfullscreenchange'].forEach(function(t){ document.addEventListener(t, despierta, true); });

  /**
   * 🔴 23-dic · EL PANEL LATERAL QUE SE ESCONDE SOLO (GamificaPro sdk/lateral.js, `GP.lateral`, común con DPG). Norberto: «la barra lateral
   * para responder podría ocultarse cuando no se necesite […] y salir automáticamente cuando haya que responder […] que se vea más grande
   * la presentación […] que los estudiantes, incluso el docente, pueda con una pestaña ocultarla o desocultarla».
   *   · Recluta: `.ses-al` (preguntas, tablero, votación). Sale con algo por contestar y se esconde al contestar (`panelAlumno`).
   *   · Docente: `.ses-aula` (Herramientas). Solo con su pestaña: que no le encoja la diapositiva sin haberlo pedido.
   * En el ordenador la diapositiva se aparta y crece al cerrarlo; en pantallas menores va encima; en el móvil en vertical, el del recluta
   * sigue debajo de la diapositiva. 🔴 `pintar()` rehace el mazo entero: los nodos del panel se GUARDAN (LAT) y se vuelven a colocar; si se
   * crearan otra vez, la pieza empezaría de cero y reabriría lo que la persona acaba de cerrar.
   */
  var LAT={ aula:null, al:null }, IC_LAT='<svg class="ses-lat-f" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function lateral(o){
    var L=window.GP&&window.GP.lateral, nada=function(){};
    if(L) return L.poner(o);
    var x={ necesita:nada, aviso:nada, quitar:nada, estado:function(){ return { abierto:!o.panel.hidden }; }, cerrar:function(){ o.panel.hidden=true; },
      abrir:function(){ o.panel.hidden=false; if(o.alCambiar) o.alCambiar(true); }, alternar:function(){ x[o.panel.hidden?'abrir':'cerrar'](); } };
    o.panel.hidden=o.fuera!=='abierto'; o.pestana.onclick=x.alternar; return x;
  }
  function nodos(html){ var d=document.createElement('div'); d.innerHTML=html; return Array.prototype.slice.call(d.children); }
  /** El alto del mazo con la diapositiva entera: al abrir el panel, la diapositiva encoge a su lado y la página no da un salto. */
  function altoMazo(){ var m=root.querySelector('#mazo'); if(m&&m.clientWidth) document.body.style.setProperty('--sg-alto', Math.round(m.clientWidth*9/16)+'px');
    var b=m&&m.querySelector('.barra-pasos'); if(b) document.body.style.setProperty('--sg-barra', (b.classList.contains('gpba-fija')?0:b.offsetHeight)+'px'); }   // (el rótulo y el tiempo, encima de la barra aunque tenga tres filas)
  /**
   * 23-dic · LA BARRA DE PASOS SE ESCONDE AL PRESENTAR (GamificaPro sdk/barras.js, `GP.barras`, común con DPG). Norberto: «Que se oculte durante
   * la presentación […] y aparezca cuando haya que usarse». Los mandos de arriba ya se iban solos (`despierta`); lo que quedaba fijo, quitándole
   * alto a la diapositiva, era esta barra (con muchas diapositivas, dos o tres filas).
   *   · Cuándo: a pantalla completa siempre; dentro del Genially o en su ventana, desde la segunda diapositiva y en un ordenador. En la página
   *     normal, en el móvil en vertical (son rayitas), con dos pantallas y con la guía de NEBULA, en su sitio.
   *   · Vuelve al llevar el ratón al borde de abajo, con su asa (que dice por dónde vas) o con la B.
   * 🔴 `pintar()` rehace el mazo y la barra es otro nodo: se quita y se pone otra vez, y si ya estaba recogida no vuelve a asomarse (`gracia`).
   */
  var BAR=null, BAR_ANTES=false;
  function barRecoge(){
    if(PRES||PZ.on||innerWidth<=720||(window.SG&&SG.GUIA&&SG.GUIA.activa&&SG.GUIA.activa())) return false;
    return enPantalla()||(EMBED&&st.i>0&&innerWidth>=900&&innerHeight>=500);
  }
  function barPoner(){
    if(BAR){ BAR.quitar(); BAR=null; }
    var mazo=root.querySelector('#mazo'), b=mazo&&mazo.querySelector('.barra-pasos');
    if(!b||PRES||!window.GP||!GP.barras) return;
    BAR=GP.barras.poner({ abajo:[b], raiz:mazo, gracia:BAR_ANTES?0:1600, cuando:barRecoge,
      textos:{ abajo:{ mostrar:'Mostrar los pasos de la sesión (B)', ocultar:'Esconder los pasos (B)' } },
      alCambiar:function(l,si){ BAR_ANTES=si; altoMazo(); escalarLeccion(); encajar(); } });
    barAlDia();
  }
  function barAlDia(){ if(!BAR) return; BAR.alDia(); BAR.texto('abajo', (st.i+1)+' / '+st.slides.length); }
  function barTecla(){ var e=BAR&&BAR.estado().abajo; if(!e||!e.recogida) return; if(e.vista) BAR.ocultar('abajo'); else BAR.mostrar('abajo', 6000); }
  function alMoverLateral(){
    altoMazo(); var fin=Date.now()+360;   // (la lección crece por zoom: se vuelve a medir mientras se desliza)
    (function paso(){ altoMazo(); escalarLeccion(); if(Date.now()<fin) requestAnimationFrame(paso); })();
  }
  function ponerAula(){
    var mazo=root.querySelector('#mazo'), es=!st.alumno&&st.per&&st.yo, A=LAT.aula;
    if(A&&(!es||A.per!==st.per)){ A.lat.quitar(); A=LAT.aula=null; }
    if(!mazo||!es) return;
    /**
     * 18-sep · LAS HERRAMIENTAS DE CLASE, DENTRO DE LA PRESENTACIÓN. Norberto: «un botón en todas las páginas de la
     * presentación con el aula organizado: estudiantes conectados, selector aleatorio, temporizadores, dar premios,
     * iniciar pregunta o votación. Solo aparecería si detecta que eres docente». Son las de siempre (aula.html) en un
     * panel lateral: no hay dos que mantener. Lo que lances desde ahí se pinta en la sesión de quien te sigue.
     * (20-sep · arriba, porque abajo tapaba la barra de pasos; 23-dic · una pestaña en el borde derecho, bajo los mandos.)
     */
    if(!A){
      var n=nodos('<aside class="ses-aula" id="ses-aula" aria-label="Herramientas de clase"><div class="ses-aula-cab"><b>Herramientas de clase</b>'
        +'<button type="button" class="btn min" id="ses-aula-x">Cerrar</button></div>'
        +'<iframe title="Herramientas de clase" data-src="aula.html?per='+encodeURIComponent(st.per)+'&embed=1&panel=1"></iframe></aside>'
        +'<button type="button" class="ses-aula-b" id="ses-aula-b">'+IC_LAT
        +'<img src="assets/img/nave/iconos/clase.png" alt="" width="18" height="18" draggable="false"><span>Herramientas</span></button>');
      A=LAT.aula={ per:st.per, panel:n[0], pest:n[1] };
      mazo.appendChild(A.panel); mazo.appendChild(A.pest);
      var marco=A.panel.querySelector('iframe');
      A.lat=lateral({ panel:A.panel, pestana:A.pest, asas:[A.panel.querySelector('.ses-aula-cab')],
        textos:{ abrir:'Herramientas de clase: quién ha fichado, al azar, pregunta, votación, premios y el tiempo', cerrar:'Esconder las herramientas' },
        alCambiar:function(si){ if(si&&!marco.getAttribute('src')) marco.src=marco.getAttribute('data-src'); alMoverLateral(); },
        alAcabar:function(){ altoMazo(); escalarLeccion(); encajar(); } });
      A.panel.querySelector('#ses-aula-x').onclick=function(){ A.lat.cerrar(); };
    } else {
      // 🔴 22-dic · si llegan datos con «Herramientas» abierto, sigue abierto (antes se cerraba solo, en plena clase)
      if(!A.lat.estado().abierto) A.panel.querySelector('iframe').removeAttribute('src');   // (cerrado, no se recarga por detrás)
      mazo.appendChild(A.panel); mazo.appendChild(A.pest);
    }
    if(!SEG.escAula){ SEG.escAula=true; document.addEventListener('keydown',function(e){
      var a=document.getElementById('ses-aula');
      if(e.key==='Escape'&&a&&!a.hidden&&LAT.aula) LAT.aula.lat.cerrar(); }); }
  }
  /** El panel del recluta y lo que va siempre a la vista (el rótulo de a quién sigue y el tiempo): justo detrás de la diapositiva. */
  function ponerPanelAlumno(mazo){
    var P=LAT.al, lz=mazo.querySelector('.lienzo');
    if(!P){
      var n=nodos('<div class="ses-al-fijo"></div><div class="ses-al vacio" id="ses-al" role="region" aria-label="Participa"></div>'
        +'<button type="button" class="ses-lat-b" id="ses-al-b">'+IC_LAT+'<span class="ses-lat-t">Participa</span><i data-gplt-aviso hidden></i></button>');
      P=LAT.al={ fijo:n[0], panel:n[1], pest:n[2] };
    }
    if(P.panel.parentNode!==mazo) [P.pest,P.panel,P.fijo].forEach(function(x){ mazo.insertBefore(x, lz?lz.nextSibling:null); });
    if(!P.lat) P.lat=lateral({ panel:P.panel, pestana:P.pest, cuando:'(min-width:721px)', fuera:'abierto',
      textos:{ abrir:'Mostrar el panel para participar', cerrar:'Esconder el panel' },
      alCambiar:alMoverLateral, alAcabar:function(){ altoMazo(); escalarLeccion(); encajar(); } });
    return P;
  }
  /** ¿Hay algo por contestar? Con eso el panel sale solo; al contestar se ve un momento que ha llegado y se esconde. */
  function panelAlumno(P, vivo){
    var p=SEG.d.pregunta, vt=SEG.voto, preg=!!(p&&p.abierta&&p.id), falta=[];
    // (hasta saber si ya contestó, no se abre: al recargar salía y se iba)
    if(preg&&!SEG.mia&&SEG.miaSabe===p.id) falta.push('p:'+p.id);
    var votar=!!(vt&&!SEG.yaVote&&SEG.votoSabe===vt.id), luego=votar&&vt.stargateModo==='diferido';
    if(votar&&!luego) falta.push('v:'+vt.id);   // (la que dura días no interrumpe la clase: solo lo dice la pestaña)
    if(vivo&&SEG.perdido) falta.push('x:'+(SEG.perdido.rot||''));
    var hay=preg||!!vt||!!(vivo&&SEG.perdido), eP=preg&&SEG.mia&&esPractica(p)?estadoPractica(SEG.mia.texto):null;
    P.panel.classList.toggle('vacio', !hay); P.pest.hidden=!hay&&!vivo;
    P.lat.aviso(falta.length?'Responde':luego?'Vota':eP&&eP.k!=='enlace'?'Tu enlace':'');
    clearTimeout(P.t);
    if(!falta.length&&hay&&P.falta){ P.t=setTimeout(function(){ P.falta=false; P.lat.necesita(false); }, 1800); return; }
    P.falta=!!falta.length; P.lat.necesita(P.falta, falta.join('|'));
    if(!P.falta) P.t=setTimeout(function(){ if(!P.falta) P.lat.necesita(false); }, 600);   // (si estaba escribiendo cuando se cerró la pregunta, la caja ya no está)
    if(P.pest.hidden&&P.lat.estado().abierto&&P.lat.estado().plegable) P.lat.cerrar();
  }
  function marcarPantalla(){
    var b=root.querySelector('#ses-pantalla'); if(!b) return;
    var fs=enPantalla();
    b.innerHTML=fs?IC_SALIR:IC_PANTALLA;
    b.title=fs?'Salir de pantalla completa (F)':'Pantalla completa (F)';
    b.setAttribute('aria-label', fs?'Salir de pantalla completa':'Pantalla completa');
    barAlDia();
  }
  function pantallaCompleta(){
    var mazo=root.querySelector('#mazo'); if(!mazo) return;
    if(document.body.classList.contains('proyectando')){ document.body.classList.remove('proyectando'); marcarPantalla(); return; }
    if(document.fullscreenElement||document.webkitFullscreenElement){ (document.exitFullscreen||document.webkitExitFullscreen).call(document); return; }
    // pantalla completa sobre el MAZO (la tira de preparación queda fuera). Si el navegador no deja —dentro de un
    // Genially que no la permite—, el mazo ocupa todo lo que tiene.
    encenderDirecto();   // 17-sep · quien proyecta, emite (sus reclutas lo siguen desde la Nave)
    var falla=function(){ document.body.classList.add('proyectando'); marcarPantalla(); };
    var pide=mazo.requestFullscreen||mazo.webkitRequestFullscreen;
    if(!pide) falla();
    else { try{ var r=pide.call(mazo); if(r&&r.catch) r.catch(falla); }catch(e){ falla(); } }
    try{ mazo.focus({preventScroll:true}); }catch(e){}
  }
  document.addEventListener('fullscreenchange', marcarPantalla);
  document.addEventListener('webkitfullscreenchange', marcarPantalla);
  function abrirEnVentana(){
    var u=new URL(location.href);
    u.searchParams.set('embed','1'); u.searchParams.set('ventana','1'); u.searchParams.set('sem', st.sem);
    if(st.per) u.searchParams.set('per', st.per);
    var W=(window.screen&&screen.availWidth)||1440, H=(window.screen&&screen.availHeight)||900;
    var w=Math.min(1600,W-40), h=Math.min(1000,H-60), x=Math.max(0,Math.round((W-w)/2)), y=Math.max(0,Math.round((H-h)/2));
    // (el mismo nombre que el ⧉ de la consola: pulsar dos veces no abre dos)
    var v=window.open(u.href, 'sg_sesion_'+String(st.per||'').replace(/[^\w-]/g,'_'), 'popup=yes,width='+w+',height='+h+',left='+x+',top='+y);
    if(v){ try{ v.focus(); }catch(e){} return; }
    if(window.SG&&SG.avisar) SG.avisar('El navegador ha bloqueado la ventana', 'Permite las ventanas emergentes de esta web (el icono de la barra de direcciones) y vuelve a pulsar el botón.');
  }
  function marcarTramo(){
    var sl=st.slides[st.i], t=(sl&&sl.t)||'ap';
    Array.prototype.forEach.call(root.querySelectorAll('#ses-tramos .tr'),function(x){
      x.classList.toggle('on', x.getAttribute('data-t')===t);
    });
  }

  /**
   * 🔴 25-sep · EN DIFERIDO, LAS SEMANAS DELANTE. Norberto: «que puedan cambiar fácilmente a las anteriores. Puedes ponerles
   * una primera página con las semanas iluminando o resaltando la actual». Es la primera diapositiva de cada sesión en
   * diferido (y el primer paso de la barra de abajo, para volver): las semanas ya llegadas se abren, la de esta semana
   * brilla, la que estás viendo va marcada y las que faltan esperan con candado.
   */
  /** 26-sep · ir a una sesión: 0 = la presentación de la asignatura; N = la semana N (en la diapositiva `i`) */
  function irASesion(sem, i){
    // (0 = la presentación; 'a1'/'a2' = la sesión de una actividad; N = la semana N)
    var mA=String(sem).match(/^a(\d)$/);
    st.act=mA?Number(mA[1]):0; st.pres=!mA&&!Number(sem); if(!mA&&Number(sem)) st.sem=Number(sem); st.i=i||0;
    try{ var u=new URL(location.href); ['pres','act','sem'].forEach(function(k){ u.searchParams.delete(k); });
      if(st.act) u.searchParams.set('act',String(st.act)); else if(st.pres) u.searchParams.set('pres','1'); else u.searchParams.set('sem',st.sem);
      history.replaceState(null,'',u); }catch(e){}
    pintar();
  }
  function diaSemanas(lista){
    var hoy=Number(st.semHoy)||1, viendo=st.pres||st.act?0:(Number(st.sem)||hoy);
    return {k:'semanas', sec:'semanas', rot:'Las semanas', t:'ap', html:
      '<div class="dia dif-semanas con-fondo">'+capaEscena('pasillo')+'<div class="kicker">Las sesiones de clase</div>'
      +'<h2>¿Qué semana quieres ver?</h2>'
      +'<p class="sub">Cada sesión, tal como se vio en clase. Se van abriendo según avanza el curso.</p>'
      +'<div class="dif-grid">'
      // 26-sep · la presentación de la asignatura, siempre abierta y la primera: las notas, las fechas y cómo va todo
      +(hayPresentacion()?'<button type="button" class="dif-s dif-pres'+(st.pres?' viendo':'')+'" data-dif-sem="0">'
        +'<img class="ico dif-pl-i" src="assets/img/iconos/p/notas.png" alt=""><b>Presentación</b><span>La asignatura: notas, fechas y cómo funciona</span>'
        +(st.pres&&!st.act?'<em>La que estabas viendo</em>':'')+'</button>':'')
      +lista.map(function(x){
          // (26-sep · la 15, sin tema, con su planeta: el de la Estática, como en el resto de la sesión)
          var k=Number(x.sem)||0, pl=Number(x.tema_n)?planeta(x.tema_n):(x.planeta||null), abierta=k<=hoy;
          var cls='dif-s'+(k===hoy?' hoy':'')+(k===viendo?' viendo':'')+(abierta?'':' cerrada');
          var dentro=(pl?'<img class="dif-pl" src="assets/img/planetas/'+esc(pl[0])+'.png'+(window.SG_IMGV||'')+'" alt="" loading="lazy">':'<span class="dif-pl"></span>')
            +'<b>Semana '+k+'</b><span>'+esc(x.tema||'')+'</span>'
            +(k===hoy?'<em>Esta semana</em>':k===viendo?'<em>La que estabas viendo</em>':'')
            +(abierta?'':'<img class="ico dif-candado" src="assets/img/iconos/p/candado.png" alt="">');
          // 26-sep · y detrás de su semana, la sesión de la actividad que se lanza en ella (en orden, como en la tira)
          var acts=window.SG_SES_ACT?ACTS.filter(function(a){ return Number(a.sem)===k; }).map(function(a){ var ab=Number(a.sem)<=hoy;
            var dn='<img class="ico dif-pl-i" src="assets/img/iconos/p/notas.png" alt=""><b>Actividad '+a.n+'</b><span>'+esc(a.titulo)+'</span>'
              +(st.act===Number(a.n)?'<em>La que estabas viendo</em>':'')+(ab?'':'<img class="ico dif-candado" src="assets/img/iconos/p/candado.png" alt="">');
            return ab?'<button type="button" class="dif-s dif-pres dif-act'+(st.act===Number(a.n)?' viendo':'')+'" data-dif-act="'+a.n+'">'+dn+'</button>'
                     :'<div class="dif-s dif-pres dif-act cerrada" title="Se abre la semana '+a.sem+'">'+dn+'</div>'; }).join(''):'';
          return (abierta?'<button type="button" class="'+cls+'" data-dif-sem="'+k+'">'+dentro+'</button>'
                         :'<div class="'+cls+'" title="Se abre la semana '+k+'">'+dentro+'</div>')+acts;
        }).join('')+'</div></div>',
      montar:function(el){
        Array.prototype.forEach.call(el.querySelectorAll('[data-dif-sem]'), function(b){
          b.onclick=function(){ DIF_ELEGIDA=false; irASesion(Number(b.getAttribute('data-dif-sem')), 1); };   // (a su primera diapositiva: la 0 es este índice)
        });
        Array.prototype.forEach.call(el.querySelectorAll('[data-dif-act]'), function(b){
          b.onclick=function(){ irASesion('a'+b.getAttribute('data-dif-act'), 1); };
        });
        var yo=el.querySelector('.dif-s.viendo')||el.querySelector('.dif-s.hoy'); if(yo&&yo.focus) try{ yo.focus({preventScroll:true}); }catch(e){}
        return null;
      }};
  }
  /**
   * 🔴 26-sep · LA TIRA, EN ORDEN Y POR TEMAS. Norberto: «reorganiza las sesiones A1 y A2 cronológicamente según la semana que
   * toca explicarlo (normalmente primero la sesión del tema y después se explica la actividad)… una caja que englobe las
   * sesiones y actividades de un tema: 1, 2 y Act 1 con «1 · Fôrge»; 3 y 4, Ecos… minimalista». La P va delante, suelta; cada
   * actividad, detrás de la semana que la lanza (`sem`: la 2 y la 6, clases 4 y 9 del calendario oficial); y cada tema, en su
   * caja con su número y su planeta (la 15, la Estática).
   */
  function tira(){
    var L=semanas(), grupos=[], g=null;
    L.forEach(function(x){
      var t=Number(x.tema_n)||0;
      if(!g||g.t!==t){ g={t:t, x:x, items:[]}; grupos.push(g); }
      g.items.push({sem:Number(x.sem)});
      if(window.SG_SES_ACT) ACTS.forEach(function(a){ if(Number(a.sem)===Number(x.sem)) g.items.push({act:Number(a.n)}); });
    });
    var on=function(it){ return it.act?st.act===it.act:(!st.pres&&!st.act&&it.sem===st.sem); };
    var chip=function(it){ return it.act
      ?'<button type="button" class="s pres act'+(on(it)?' on':'')+'" data-act="'+it.act+'" title="La sesión de la Actividad '+it.act+'">A'+it.act+'</button>'
      :'<button type="button" class="s'+(on(it)?' on':'')+'" data-sem="'+it.sem+'">'+it.sem+'</button>'; };
    var nombre=function(g){ var pl=g.t?planeta(g.t):(g.x.planeta||null); return (g.t?g.t+' · ':'')+(pl?pl[1]:''); };
    return '<div class="sem-tira">'+(hayPresentacion()?'<button type="button" class="s pres'+(st.pres&&!st.act?' on':'')+'" data-pres="1" title="La presentación de la asignatura (sesión 1)">P</button>':'')
      +grupos.map(function(g){ return '<div class="sem-g'+(g.items.some(on)?' on':'')+'"><span class="sem-g-t">'+esc(nombre(g))+'</span>'
        +'<div class="sem-g-b">'+g.items.map(chip).join('')+'</div></div>'; }).join('')
      +'</div>';
  }


  function prep(s){
    return '<div class="prep">'
      +'<div class="prep-cab"><div><div class="eyebrow violet">Solo para ti · no se proyecta</div>'
      +'<h3>Antes de empezar</h3></div>'
      +'<div class="prep-b"><a class="btn min bz-acceso" href="buzon.html?desde=sesion&per='+encodeURIComponent(st.per||'')+'" target="_blank" rel="noopener">¿Dudas? ¿Algo falla?</a> '
      // 23-sep · Norberto: «para escoger las diapositivas, mejor un botón en "Solo para ti / Antes de empezar" que ponga
      // "Configurar diapositivas"». La misma ventana que la rueda del banner del grupo (SG.CFGSESION, común a las dos)
      +(st.per&&st.miNombre&&!st.alumno&&window.SG&&window.SG.CFGSESION
        ?'<button type="button" class="btn" id="prep-cfg"><img class=ico src=assets/img/iconos/p/ajustes.png alt> Configurar diapositivas</button> ':'')
      +'<button type="button" class="btn" data-ses-ventana title="Sin la web alrededor: solo la presentación">⧉ En una ventana aparte</button> '
      // 17-oct · las notas de cada diapositiva, fuera de lo que se proyecta (GamificaPro sdk/notas.js): en otra ventana o en el móvil
      +(!st.alumno&&window.GP&&window.GP.notas?'<button type="button" class="btn" data-notas-ventana title="La nota y el guion de cada diapositiva, en una ventana aparte: llévala a la pantalla que no compartes">Notas en otra ventana</button> '
        +(st.per&&st.yo?'<button type="button" class="btn" data-notas-movil title="Un QR: las notas en tu móvil o tu iPad, solo con tu cuenta de docente">Notas en el móvil</button> ':''):'')
      +'<button type="button" class="btn primary" id="proyectar">▶ Proyectar la sesión</button></div></div>'
      /**
       * 17-sep · Norberto: «en la página de la sesión echo en falta un botón para copiar el código HTML directamente». Los
       * mismos tres que la consola (apertura y cierre, que se pegan antes y después de tu presentación, y la entera), sin
       * grupo dentro: se deduce de quién la abre.
       */
      +'<p class="ses-copiar"><span class="small muted">Código de inserción para tu Genially:</span> '
        +[['apertura','1 · Apertura'],['cierre','3 · Cierre'],['','La sesión entera'],['pres','La presentación de la asignatura'],['act1','La Actividad 1'],['act2','La Actividad 2']].map(function(x){
          return '<button type="button" class="btn min" data-copiar-ses="'+x[0]+'">&lt;/&gt; '+x[1]+'</button>'; }).join(' ')+'</p>'
      +(s.consejo?'<div class="card consejo"><b>El consejo del Capitán.</b> '+esc(s.consejo)+'</div>':'')
      // 2-oct · lo que se descubre: la pista proyectada le habla a la clase; cómo se maneja, solo aquí
      +'<p class="small muted prep-rev"><b>Cartas y sellos:</b> lo que llega boca abajo o sellado se descubre pulsándolo, con <b>→</b> o con <b>R</b> (R lo vuelve a esconder). <b>M</b> quita o pone el sonido.</p>'
      +(s.clases?'<p class="small muted">'+esc(s.clases)+'</p>':'')
      +(s.foro?'<details class="foro-det"><summary>El mensaje de esta semana para el foro de la plataforma de UNIR (para copiar)</summary>'
        +'<pre class="foro-msg">'+esc(conComandante(s.foro).split('{id-del-PER}').join(st.per||'{id-del-PER}'))+'</pre>'
        +'<button type="button" class="btn small" id="copiarForo">Copiar el mensaje</button></details>':'')
      +'</div>';
  }

  function pintar(){
    var lista=semanas(), n=lista.length;
    if(st.sem<1) st.sem=1; if(st.sem>n) st.sem=n;
    var s=lista[st.sem-1];
    if(!s){ root.innerHTML='<div class="card"><h3>Sin semanas que enseñar</h3></div>'; return; }
    // 26-sep · la presentación de la asignatura es su propia sesión (st.pres); la semana 1, una semana más
    // 26-sep · y la sesión de cada actividad (st.act): el recluta, desde la semana en que se lanza
    if(st.act&&st.alumno){ var aA=actN(st.act); if(!aA||Number(aA.sem)>Number(st.semHoy)) st.act=0; }
    st.slides=st.act?construirActividad(st.act):st.pres&&hayPresentacion()?construirEmbarque(lista[0]||s,n):construir(s,n);
    if(DIFERIDO&&st.alumno&&!st.pres&&!st.act) st.slides=paraDiferido(st.slides, s);   // 26-sep · menos paja para el recluta
    else if(sinCuentaSemana()&&!st.pres&&!st.act) st.slides=paraSinCuenta(st.slides, s);   // 17-nov · y sin cuenta, solo lo de la asignatura
    if(DIFERIDO) st.slides=[diaSemanas(lista)].concat(st.slides);   // 25-sep · en diferido, el índice de semanas delante
    st.slides=conOjo(st.slides);   // 29-nov · sin las que este docente oculta con el ojo (en la rueda, todas)
    if(OJO.sigue){ var iOj=st.slides.map(function(x){ return x.oj; }).indexOf(OJO.sigue); if(iOj>=0) st.i=iOj; OJO.sigue=null; }
    if(DIF_ELEGIDA && st.i===0 && st.slides.length>1) st.i=1;
    if(st.i>=st.slides.length) st.i=st.slides.length-1;
    if(st.i<0) st.i=0;
    if(st.fuera){ try{ st.fuera(); }catch(e){} st.fuera=null; }
    rastroAcademia();

    root.innerHTML=(EMBED||PRES ? '' : st.aviso+prep(s)+tira())
      +'<div class="mazo" id="mazo" tabindex="0" aria-live="polite">'
      +'<div class="lienzo">'+st.slides[st.i].html+'</div>'
      +'<button type="button" class="nav ant" id="ant" aria-label="Anterior">‹</button>'
      +'<button type="button" class="nav sig" id="sig" aria-label="Siguiente">›</button>'
      // con varios grupos: cambiar de grupo sin salir del Genially (abajo, en la barra: arriba tapaba títulos)
      +'<div class="barra-pasos">'+(EMBED && st.yo ? '<button type="button" class="ses-salir-b" id="ses-salir-b" title="Cerrar sesión ('+esc(st.yo.correo||'')+')">⏻</button>' : '')
      +(st.grupos && st.grupos.length > 1 ? '<button type="button" class="ses-cambiar" id="ses-cambiar" title="Cambiar de grupo">⇄ '+esc(st.nombre||'Grupo')+'</button>' : '')
      // 16-nov · los tres tiempos, al principio de esta barra: arriba se montaban encima de «En directo» y «Herramientas»
      // (el mazo es más estrecho que la pantalla, así que medirlo por el ancho de la ventana no bastaba) y a la izquierda tapaban el antetítulo
      +tramos()+st.slides.map(function(d,i){
          // (19-sep · data-sec: la sección de «Configurar la sesión» a la que pertenece; con ella se hacen sus capturas)
          return '<button type="button" class="p'+(i===st.i?' on':'')+(i<st.i?' past':'')+'" data-i="'+i+'" data-sec="'+esc(secDe(d))+'" title="'+esc(d.rot)+'"><span>'+esc(d.rot)+'</span></button>';
        }).join('')+'</div>'
      +controles()
      +'</div>';
    wire();
    altoMazo(); barPoner(); ponerAula();   // (la pestaña y el panel de «Herramientas», los mismos nodos de antes)
    montar();
    marcarTramo();
    // 17-sep · en directo: el docente que proyecta dentro de su Genially emite solo; el recluta, sigue
    // (30-sep · si el docente la apaga a mano, se queda apagada: antes cada repintado la volvía a encender)
    var bd=root.querySelector('#ses-directo'); if(bd) bd.onclick=function(){ if(DIRECTO.on){ DIRECTO.aMano=true; apagarDirecto(); } else { DIRECTO.aMano=false; encenderDirecto(); presAlEmitir(); } };
    if((EMBED||DIR_URL) && !st.alumno && st.per && st.yo && !DIRECTO.aMano) encenderDirecto(); else emitir();
    lupaIniciar(); publicarNotas(); presIniciar(); if(PZ.on) pintaSiguiente();
    if(st.alumno && !DIFERIDO){ seguirDocente(); SEG.dibujado=''; pintarSeguir(); }
  }
  /**
   * Cada diapositiva puede traer `montar(lienzo)` (la llamada a filas en directo, el ticket que se
   * lee al llegar) y devolver con qué se apaga al irse; y `frag`: cuántas cosas se destapan de una
   * en una con → antes de pasar a la siguiente (el podio: 3.º, 2.º… y el 1.º).
   */
  function montar(){
    var lienzo=root.querySelector('.lienzo'), sl=st.slides[st.i]; if(!lienzo||!sl) return;
    var dia=lienzo.firstElementChild; if(dia) dia.classList.add('entra');
    frags();
    if(sl.montar){ try{ st.fuera=sl.montar(lienzo)||null; }catch(e){ st.fuera=null; } }
    escalarLeccion(); encajar(); encajarLuego();
    guiar(false);
  }
  /**
   * 🔴 13-nov · LO QUE SE VE EN CLASE, MÁS GRANDE (Norberto: «estudiantes que decían que se veía muy pequeño y no se podía ampliar»).
   * El laboratorio lo midió: proyectada a 1920×1080, el 93 % del texto de la lección quedaba por debajo del 2,2 % del alto de la
   * pantalla (la letra tenía topes en px); en 1280×720, el 21 %. Dos piezas de GamificaPro:
   *   · GP.leccion.escalar: la diapositiva de la lección se diseña a 1280×720 y, en una pantalla mayor, crece entera (zoom CSS).
   *     Nunca encoge: en la ventana normal, igual que antes.
   *   · GP.lupa: pulsar un bloque con texto lo abre grande; el botón de la lupa amplía la diapositiva donde se pulse; pellizco y
   *     Ctrl + rueda, también; Esc o 0 vuelven. Con dos pantallas, lo que se amplía en el mando sale igual en la presentación
   *     (por el canal del presentador, `acc`; nada por el directo de Firestore). Para todos: docente, presentación y recluta.
   */
  /**
   * 🔴 7-dic · TODAS LAS DIAPOSITIVAS, 16:9 (Norberto: «quiero que las diapositivas siempre tengan la misma proporción, 16:9… ahora hay
   * descuadres»). En una pantalla de ordenador la diapositiva es una caja 16:9 dentro del lienzo (stargate.css, «16:9»): en la ventana,
   * el lienzo mide 16:9; a pantalla completa, proyectando o dentro del Genially, la caja se centra con bandas si la pantalla es de otra
   * proporción. La lección mide esa caja (no el lienzo) y crece desde 1280×720; `--sg-z` deshace el zoom en su ancho y su alto.
   */
  function escalarLeccion(){
    var L=window.GP&&window.GP.leccion, l=root.querySelector('#mazo .lienzo'), d=l&&l.firstElementChild;
    if(!(L&&L.escala&&d&&d.classList.contains('leccion'))) return;
    var r=l.getBoundingClientRect(), w=Math.min(r.width, r.height*16/9), h=Math.min(r.height, r.width*9/16);
    var f=L.escala(w, h, [1280,720]);
    d.style.zoom=f>1?String(f):''; d.style.setProperty('--sg-z', f>1?String(f):'1');
  }
  /**
   * 7-dic · LO QUE NO CABE EN LA CAJA 16:9, ENCOGE UN POCO. En la ventana de un portátil (1366×768) 22 de las 230 diapositivas
   * no cabían (el relámpago con sus insignias, el ticket de salida, la actividad): antes estiraban la diapositiva (el descuadre).
   * Ahora el contenido se reduce (zoom, hasta el 70 %) dentro de la misma caja, y `--sg-z` le devuelve el tamaño de la caja; si
   * ni así cabe, se desplaza dentro. Proyectada a 1920×1080, caben todas a tamaño normal. Se mide al montar, cuando llega lo que
   * se pinta después (los datos de la clase) y al cambiar el tamaño. En el móvil (sin caja 16:9), nada.
   */
  function encajar(){
    var l=root.querySelector('#mazo .lienzo'), d=l&&l.firstElementChild;
    if(!d||d.classList.contains('leccion')) return;
    d.style.zoom=''; d.style.removeProperty('--sg-z');
    if(getComputedStyle(l).containerType!=='size') return;
    for(var k=0;k<4;k++){
      var z=Number(d.style.getPropertyValue('--sg-z'))||1, h=d.clientHeight, sh=d.scrollHeight;
      if(!h||sh<=h+4) break;
      var nz=Math.max(0.7, Math.floor(z*h/sh*1000)/1000); if(nz>=z-0.005) break;
      d.style.zoom=String(nz); d.style.setProperty('--sg-z', String(nz));
    }
  }
  var ENCAJE=null;
  function encajarLuego(){ clearTimeout(ENCAJE); ENCAJE=setTimeout(function(){ encajar(); ENCAJE=setTimeout(encajar, 1100); }, 350); }
  window.addEventListener('resize', altoMazo);
  window.addEventListener('resize', escalarLeccion);
  window.addEventListener('resize', encajarLuego);
  document.addEventListener('fullscreenchange', function(){ setTimeout(function(){ altoMazo(); escalarLeccion(); }, 60); encajarLuego(); });
  var LUPA=null, LUPA_ICO='assets/img/iconos/lupa.png';
  function lupaIniciar(){
    var Z=window.GP&&window.GP.lupa; if(!Z) return;
    if(!LUPA) LUPA=Z.poner('#mazo .lienzo', {
      evitar: Z.EVITAR+',[data-revelable]:not(.on),.cara[data-quien],.ses-ficha,.lc-visor,.ll-mando',
      // 16-nov (Norberto: «te has pasado con los zooms, algunos no funcionan o no hacen falta… está más pensado para texto o tablas
      // pequeñas»): sin figuras ni imágenes, y `vale` (la de serie del motor) solo deja abrir tablas y texto que se ve a menos de 16 px.
      bloques: Z.BLOQUES.replace(/,figure|,img/g,'')+',.lc-tarjeta,.lc-pieza,.lc-consejo,.lc-prompt,.lc-criterio,.lc-unidad,.lc-mz-det,.card',
      vale: function(el){ return Z.letraPequena ? Z.letraPequena(el,16) : true; },
      alCambiar: function(v){ if(PZ.on&&PZ.m) PZ.m.acc('lupa:'+JSON.stringify(v)); },
      alLector: function(r){ if(PZ.on&&PZ.m) PZ.m.acc('lector:'+JSON.stringify(r||[])); }
    });
    LUPA.lupa(document.documentElement.classList.contains('gpz-lupa-on'));   // (el botón, repintado, con su estado)
  }
  function lupaDesde(a){
    if(!LUPA) lupaIniciar(); if(!LUPA) return false;
    try{
      if(a.indexOf('lupa:')===0){ LUPA.vista(JSON.parse(a.slice(5))); return true; }
      if(a.indexOf('lector:')===0){ LUPA.abrir(JSON.parse(a.slice(7))); return true; }
    }catch(e){}
    return false;
  }

  /**
   * 🔴 28-sep · NEBULA GUÍA AL DOCENTE, DENTRO DE LA SESIÓN EN DIRECTO (el motor: assets/js/guia-docente.js). Norberto:
   * «la primera vez que se lanza un juego, que aparezca NEBULA y vaya resaltando lo que debe pulsar; la siguiente,
   * invítale a cambiar de juego; la tercera, déjale explorar». Así con todo lo que el docente CONFIGURA en clase:
   *   · n0 = la primera vez: paso a paso, señalando qué pulsar (avanza sola al pulsarlo);
   *   · n1 = la segunda: una sola invitación a probar otra cosa;
   *   · desde la tercera, nada (el botón de NEBULA de arriba la repite cuando quiera).
   * Cuenta un USO, no una visita: lanzar el juego, tocar la llamada, abrir las Herramientas… (uso). Si pasa de largo, la
   * próxima vez vuelve a salir. `cuando(sl)` dice en qué diapositivas sale; las generales (sin k) salen en cualquiera.
   */
  var JUEGO='iframe.ru-juego', AULA='#ses-aula iframe';
  var GUIAS=[
    { k:'directo', titulo:'El juego del final', uso:{marco:JUEGO, sel:'#b-lanzar'},
      n0:[
        {marco:JUEGO, sel:'#atajos', espera:true, ms:20000, t:'Hoy toca el <b>juego del final</b>. Para empezar fácil, pulsa <b>«Clásico»</b>: Defensa, 3 minutos, las preguntas del tema de la semana.'},
        {marco:JUEGO, sel:'#qr', t:'Tu clase entra desde su <b>Nave</b> (pestaña «En vivo», si estás emitiendo) o con este <b>QR</b>. No hay que escribir ningún código.'},
        {marco:JUEGO, sel:'#jugadores', t:'Aquí van apareciendo. Si esta clase tiene ticket, entran al marcar <b>«Ya he hecho mi ticket»</b>.'},
        {marco:JUEGO, sel:'#b-lanzar', espera:true, ms:600000, t:'Cuando estén dentro, pulsa <b>«Lanzar»</b>.'},
        {marco:JUEGO, sel:'#mando', ms:30000, t:'Tu <b>Mando</b>: ±20 s, más fácil o más difícil, el <b>cañón de plasma</b> (tres) y <b>reparar</b>. Si les ves apurados, échales una mano: les llega el aviso al móvil.'}
      ],
      n1:[{marco:JUEGO, sel:'#modos', t:'¿Probamos <b>otro juego</b>? La <b>Caza</b> es todos contra todos; el <b>Duelo</b>, dos escuadrones que tiran de una baliza. Elige uno aquí.'}] },
    { k:'llamada', titulo:'La llamada a filas', uso:{sel:'#ses-ll-tocar'},
      n0:[
        {sel:'#ses-ll .ll-m', t:'La <b>llamada a filas</b>: tu clase ficha desde su Nave y gana xp. Elige cuánto tiempo queda abierta (30 min va bien).'},
        {sel:'#ses-ll-sobre', t:'El regalo de quien fiche: una <b>cápsula al azar</b> (casi siempre créditos, a veces un sobre), un sobre de cromos o nada.'},
        {sel:'#ses-ll-tocar', espera:true, ms:120000, t:'Pulsa <b>«Tocar llamada a filas»</b>.'},
        {sel:'#ses-ll-gente', ms:8000, t:'Van apareciendo sus caras al fichar. La llamada se cierra sola; o ciérrala tú cuando quieras.'}
      ],
      n1:[{sel:'#ses-ll-sobre', t:'Quien fiche se lleva una <b>cápsula al azar</b>. Si prefieres un sobre o nada, elígelo antes de tocar la llamada.'}] },
    { k:'', clave:'relampago', pri:1, titulo:'El reto relámpago', cuando:function(){ return !!document.querySelector('.rel-crono [data-rc="go"]'); }, uso:{sel:'.rel-crono [data-rc="go"]'},
      n0:[{sel:'.rel-crono [data-rc="go"]', espera:true, ms:600000, t:'Este reto es <b>relámpago</b>: se hace en clase. Cuando lo lances, pulsa <b>«Empezar»</b> y toda la clase verá la cuenta atrás.'}] },
    { k:'asedio', titulo:'El Asedio', cuando:function(){ var f=document.querySelector(JUEGO); return !!(f&&/vista=lanza/.test(f.src)); }, uso:'visto',
      n0:[{marco:JUEGO, sel:'#v-lanza .reglas', t:'El <b>Asedio</b> se abre <b>solo</b> el lunes de esta semana y se cierra al empezar la semana 12 (con vacaciones en medio, al volver): tú solo lo presentas. Los premios se pagan solos al cerrarse.'},
          {marco:JUEGO, sel:'#v-lanza details.mas', t:'Si quieres probarlo antes o moverlo, aquí puedes <b>abrirlo o cerrarlo a mano</b>.'}] },
    // las generales: en cualquier diapositiva, cuando no hay otra
    { k:'', clave:'proyectar', titulo:'Antes de empezar', uso:{sel:'#proyectar'}, cuando:function(){ return !EMBED && !document.fullscreenElement && !!document.querySelector('#proyectar'); },
      n0:[{sel:'#proyectar', t:'Cuando empiece la clase, pulsa <b>«Proyectar»</b>: la sesión a pantalla completa, y tu clase la sigue desde su Nave, en la misma diapositiva que tú.'}] },
    { k:'', clave:'herramientas', titulo:'Tus herramientas', uso:{sel:'#ses-aula-b'}, cuando:function(){ return !!document.querySelector('#ses-aula-b'); },
      n0:[
        {sel:'#ses-aula-b', espera:true, ms:60000, t:'Todo lo de clase está en esta pestaña: <b>Herramientas</b>. Púlsala.'},
        {marco:AULA, sel:'[data-au="premios"]', ms:15000, t:'<b>Premiar</b>: a quien quieras, a los presentes o uno al azar.'},
        {marco:AULA, sel:'[data-au="pregunta"]', t:'<b>Pregunta</b>: lanzas una pregunta y ves sus respuestas en directo.'},
        {marco:AULA, sel:'[data-au="voto"]', t:'<b>Votación</b>: la clase decide.'},
        {marco:AULA, sel:'[data-au="tiempo"]', t:'<b>Tiempo</b>: un reloj que ve toda la clase. Al acabar, pulsa otra vez la pestaña (o Esc): se esconde y la diapositiva vuelve a crecer.'}
      ],
      n1:[{sel:'#ses-aula-b', t:'¿Lanzas hoy una <b>pregunta en directo</b>? <b>Herramientas → Pregunta</b>: la clase responde desde el móvil.'}] }
  ];
  var guiaLista=false, guiaVista={}, guiaUsos={};
  var claveGuia=function(g){ return g.clave||g.k; };
  /**
   * 28-sep · EN LA NAVE ESCUELA, LA GUÍA SIEMPRE. Norberto: «en la nave escuela debería activar el onboarding para el docente
   * en función de la semana. Ahora no me sale ninguno». La Escuela es para ensayar: cada semana que se elige trae la guía
   * completa de lo que tiene, aunque ya se haya usado, y lo que se hace ahí NO cuenta (si contara, al llegar a su grupo de
   * verdad NEBULA ya no le enseñaría nada).
   */
  // 30-sep · y en el grupo DEMO: es adonde lleva «Empezar la clase» desde la consola de ensayo (la Nave Escuela se retira)
  var enEscuela=function(){ return st.per===(window.SG_PER_ESCUELA||'nave-escuela') || st.per===(window.SG_PER_DEMO||'demo-stargate'); };
  function esDocenteEnSesion(){ return !st.alumno && !!st.per && !!st.yo && !!(window.SG && SG.GUIA); }
  // contar el uso (una vez por página y guía): lanzar, tocar, abrir…
  function vigilarUso(g){
    var c=claveGuia(g); if(guiaUsos[c]) return; guiaUsos[c]=true;
    if(g.uso==='visto' || enEscuela()) return;
    SG.GUIA.alPulsar(g.uso, function(){ SG.GUIA.anotar(c); });
  }
  function guiar(forzar){
    if(!esDocenteEnSesion()) return;
    if(!guiaLista){ guiaLista=true; SG.GUIA.cargar(st.yo).then(function(){ guiar(forzar); }); return; }
    // se deja un respiro: el marco del juego o las Herramientas tardan en pintarse
    setTimeout(function(){
      var sl=st.slides[st.i]; if(!sl) return;
      if(SG.GUIA.activa() && !forzar) return;
      if(!forzar && document.querySelector('.cfg-capa')) return;   // 29-nov · preparando en la rueda: la guía, después (no encima)
      var cands=GUIAS.filter(function(g){ return (g.k ? g.k===sl.k : true) && (!g.cuando || g.cuando(sl)); });
      // primero las de esta diapositiva; las generales, solo si no hay otra
      cands.sort(function(a,b){ return (b.k||b.pri?1:0)-(a.k||a.pri?1:0); });
      cands.forEach(vigilarUso);
      for(var j=0;j<cands.length;j++){
        var g=cands[j], c=claveGuia(g), v=enEscuela()?0:SG.GUIA.veces(c), pasos=forzar?g.n0:(v===0?g.n0:v===1?g.n1:null);
        if(!pasos || (!forzar && guiaVista[c])) continue;
        guiaVista[c]=true;
        SG.GUIA.recorrido(pasos, { titulo:g.titulo, alAcabar:function(){ if(g.uso==='visto' && !enEscuela()) SG.GUIA.anotar(c); }, alSaltar:function(){ if(g.uso==='visto' && !enEscuela()) SG.GUIA.anotar(c); } });
        return;
      }
      if(forzar) SG.GUIA.recorrido([{t:'En esta diapositiva no hay nada que configurar. Pasa con <b>→</b>; cuando llegue algo nuevo, te lo enseño.'}], {titulo:'Todo en orden'});
    }, forzar?50:1200);
  }
  document.addEventListener('click', function(ev){ var b=ev.target.closest&&ev.target.closest('#ses-guia'); if(b){ ev.preventDefault(); guiar(true); } });
  function frags(){
    var lienzo=root.querySelector('.lienzo'); if(!lienzo) return;
    Array.prototype.forEach.call(lienzo.querySelectorAll('[data-f]'),function(x){ x.classList.toggle('on', Number(x.getAttribute('data-f'))<=st.f); });
    // 2-oct · lo que está escondido no lo lee un lector de pantalla (la cara de abajo de la carta, lo sellado, lo empañado)
    Array.prototype.forEach.call(lienzo.querySelectorAll('[data-revelable]'),function(r){
      var on=r.classList.contains('on');
      Array.prototype.forEach.call(r.querySelectorAll('.carta-b,.rev-dentro,.rev-texto'),function(x){ x.setAttribute('aria-hidden', on?'false':'true'); });
      Array.prototype.forEach.call(r.querySelectorAll('.carta-a,.rev-sello,.rev-velo'),function(x){ x.setAttribute('aria-hidden', on?'true':'false'); });
    });
    var dia=lienzo.firstElementChild, sl=st.slides[st.i]; if(dia&&sl&&sl.frag) dia.classList.toggle('revelada', st.f>=sl.frag);
  }
  /**
   * 2-oct · DESCUBRIR. Todo pasa por aquí (pulsar, →, R, el cronómetro): pone el paso, lo pinta, lo emite a quien sigue al
   * docente y suena en la pantalla que proyecta. Quien sigue al docente en directo no descubre por su cuenta: lo ve llegar.
   */
  function fijarF(f){
    var sl=st.slides[st.i]; if(!sl||!sl.frag) return false;
    f=Math.max(0, Math.min(sl.frag, f)); if(f===st.f) return false;
    if(st.alumno&&enDirecto()){ avisoBloqueo(); return false; }
    var antes=st.f; st.f=f; frags(); emitir();
    sonarRev(sl, antes, f);
    return true;
  }
  /** R: descubre todo lo que quede o, si ya está todo, lo vuelve a esconder. */
  function alternarRev(){ var sl=st.slides[st.i]; if(sl&&sl.frag) fijarF(st.f<sl.frag?sl.frag:0); }
  function avanzar(){
    var sl=st.slides[st.i];
    if(sl&&sl.frag&&st.f<sl.frag){ fijarF(st.f+1); return; }
    ir(st.i+1);
  }
  function retroceder(){
    var sl=st.slides[st.i];
    if(sl&&sl.frag&&st.f>0&&st.f<sl.frag){ fijarF(st.f-1); return; }
    ir(st.i-1, true);
  }
  // pulsar lo escondido lo descubre (y no pasa de diapositiva); ya descubierto, el clic no hace nada especial
  root.addEventListener('click', function(e){
    var r=e.target.closest&&e.target.closest('.lienzo [data-revelable]'); if(!r||r.classList.contains('on')) return;
    if(e.target.closest('.cara[data-quien],a,button')) return;   // (en el podio, la cara de quien ya ha subido abre su ficha)
    e.preventDefault(); e.stopPropagation(); fijarF(st.f+1);
  });

  /**
   * 🔴 29-sep · EL RASTRO PARA LA ACADEMIA DE LA CERO. La clase de ensayo (la del grupo DEMO, sin ser su docente) y la sesión
   * en diferido del grupo de la Academia apuntan hasta dónde se ha llegado, en ESTE navegador (SG.rastroAcademia): la Academia
   * da por hecha «una clase entera» cuando se llega a la última diapositiva. No escribe en ningún servidor, y en cualquier otro
   * grupo no apunta nada.
   */
  function rastroAcademia(){
    var R=window.SG&&window.SG.rastroAcademia; if(!R||!st.slides||!st.slides.length) return;
    var demo=st.per===(window.SG_PER_DEMO||'demo-stargate')&&!st.miNombre&&!st.alumno, aca=DIFERIDO&&st.per&&st.per===window.SG_PER_ACADEMIA;
    if(!demo&&!aca) return;
    var k=st.per+':'+(st.act?'act'+st.act:st.pres?'pres':(st.sem||0)), prev=null;
    try{ prev=((JSON.parse(localStorage.getItem('sgAcademia')||'{}')||{}).clase||{})[k]||null; }catch(e){}
    var v={ max:Math.max(Number(prev&&prev.max)||0, st.i), total:st.slides.length, dif:!!DIFERIDO }, o={}; o[k]=v;
    R({ clase:o });
  }
  function ir(i, hacia_atras, desdeDirecto){
    var n=st.slides.length;
    if(i<0||i>=n) return;
    /**
     * 🔴 18-sep · Norberto: «el estudiante no puede moverse libremente por las diapositivas; puede interaccionar solo
     * con la diapositiva en la que está el comandante, pero tiene bloqueado cambiar, avanzar o retroceder. La suya
     * cambia sola cuando el docente cambia». Mientras el docente emita, la navegación del recluta está cerrada
     * (fichar, votar y responder siguen funcionando). En cuanto apaga el directo, vuelve a moverse solo.
     */
    if(st.alumno && !desdeDirecto && i!==st.i && enDirecto()){ avisoBloqueo(); return; }
    st.i=i;
    rastroAcademia();
    // al volver atrás a un podio, se ve entero; al llegar de frente, se destapa de uno en uno
    st.f=hacia_atras&&st.slides[i].frag?st.slides[i].frag:0;
    if(st.fuera){ try{ st.fuera(); }catch(e){} st.fuera=null; }
    cerrarFicha();
    callarPendientes(); if(!desdeDirecto) sonar('pagina');
    var lienzo=root.querySelector('.lienzo');
    if(lienzo){
      lienzo.innerHTML=st.slides[i].html;
      wireYt(lienzo);
      montar();
      // la barra y el contador se refrescan solos: son lo único que cambia fuera del lienzo
      Array.prototype.forEach.call(root.querySelectorAll('.barra-pasos .p'),function(b,k){
        b.className='p'+(k===i?' on':k<i?' past':'');
      });
      var c=root.querySelector('.cuenta'); if(c) c.textContent=(i+1)+' / '+n;
      marcarTramo(); barAlDia();
    } else pintar();
    emitir(); publicarNotas(); if(PZ.on) pintaSiguiente();
  }

  // ── el docente emite dónde está (con un respiro: pasar tres diapositivas seguidas es UNA escritura)
  function ocurrencia(i){ var sl=st.slides[i]; if(!sl) return null; var n=0; for(var j=0;j<i;j++) if(st.slides[j].k===sl.k) n++; return {k:sl.k, n:n}; }
  /**
   * 🔴 16-oct · el mazo del docente viaja con cada diapositiva (ver `mazoDocente`): quién lo presenta, lo que apaga, su orden, su
   * panel ('' si no lo lleva) y la lista de diapositivas (`ks`), con la que el recluta comprueba que tiene las mismas.
   */
  function mazoParaEmitir(){
    var ks=st.slides.map(function(x){ return x.k; });
    var m={ quien:String(st.miNombre||''), off:apagadas(), orden:ordenGuardado(),
      panel:ks.indexOf('genially')>=0 ? panelPropio() : '', ks:ks };
    var oj=st.alumno?[]:ocultasOjo(); if(oj.length) m.ojo=oj.slice(0,120);   // 29-nov · las que oculta con el ojo (sin ojo, el mazo de siempre)
    if(!st.alumno&&quiereLeccion()) m.lec=1;   // 7-dic · las Lecciones STARGATE en lugar del Genially (sin ella, el Genially)
    return m;
  }
  /**
   * 🔴 16-oct · LA EMISIÓN ES DEL MOTOR (GamificaPro sdk/directo.js, `GP.directo.emisor`, común con DPG), con lo mismo que se publicó
   * hoy aquí: un respiro de 350 ms (pasar tres diapositivas seguidas es UNA escritura), lo ya mandado no se repite (la firma) y la
   * emisión que falla ya no se traga en silencio: el botón dice «Sin señal», se apunta en el registro de fallos y se vuelve a mandar
   * sola (con un respiro que crece: 2, 4, 6… hasta 10 s).
   */
  function emisor(){
    if(DIRECTO.em) return DIRECTO.em;
    var D=window.GP&&window.GP.directo, M=window.SG&&window.SG.MOTOR; if(!D||!M) return null;
    DIRECTO.em=D.emisor({
      mandar:function(d){ return M.publicarEnVivo(st.per, d); },
      respiro:350,
      alCambiar:function(x){ DIRECTO.fallos=x.fallos; pintarDirecto(); },
      apuntar:function(e){ if(M.apuntarFallo) M.apuntarFallo(e, 'sesion-directo'); }
    });
    return DIRECTO.em;
  }
  function emitir(){
    if(PRES) return;   // (la presentación solo sigue)
    presMandar();
    if(!DIRECTO.on||st.alumno||!st.per) return;
    var M=window.SG&&window.SG.MOTOR, o=ocurrencia(st.i); if(!M||!M.publicarEnVivo||!o) return;
    var em=emisor(); if(!em) return;
    var mz=mazoParaEmitir(), firma=st.sem+'|'+o.k+'|'+o.n+'|'+st.f+'|'+JSON.stringify(mz);
    em.emitir(firma, function(){
      var sl=st.slides[st.i]||{};
      return {sesion:{activa:true, sem:st.sem, pres:!!st.pres, act:st.act||0, k:o.k, n:o.n, f:st.f||0, i:st.i, de:st.slides.length,
        rot:String(sl.rot||'').slice(0,80), mazo:mz, t:Date.now(), por:st.miNombre||''}};
    });
  }
  function encenderDirecto(){
    if(PRES||st.alumno||!st.per||!st.yo||DIRECTO.on) return;
    DIRECTO.on=true; if(emisor()) DIRECTO.em.olvidar(); emitir(); pintarDirecto();
  }
  function apagarDirecto(){
    if(!DIRECTO.on) return;
    DIRECTO.on=false; DIRECTO.fallos=0; if(DIRECTO.em) DIRECTO.em.parar(); pintarDirecto();
    var M=window.SG&&window.SG.MOTOR; if(M&&M.publicarEnVivo&&st.per) M.publicarEnVivo(st.per, {sesion:{activa:false, t:Date.now()}}).catch(function(){});
  }
  function pintarDirecto(){
    var b=root.querySelector('#ses-directo'); if(!b) return;
    var sinSenal=DIRECTO.on&&DIRECTO.fallos>0;
    b.classList.toggle('on', DIRECTO.on);
    b.classList.toggle('sin-senal', sinSenal);
    // (23-sep · en el teléfono se queda en «Emitir»: con el texto entero, los mandos tapaban las flechas)
    b.innerHTML=sinSenal?'Sin señal<span class="sd-mas"> · reintentando</span>':DIRECTO.on?'En directo':'Emitir<span class="sd-mas"> en directo</span>';
    b.title=sinSenal?'No llega a tus reclutas: lo estoy volviendo a mandar solo. Si dura, revisa la conexión.'
      :DIRECTO.on?'Tus reclutas ven esta sesión a tu ritmo desde su Nave. Pulsa para dejar de emitir.':'Que tus reclutas la sigan a tu ritmo desde su Nave';
  }
  window.addEventListener('pagehide', function(){ if(DIRECTO.on&&!PZ.salta){ var M=window.SG&&window.SG.MOTOR; if(M&&M.publicarEnVivo) M.publicarEnVivo(st.per,{sesion:{activa:false,t:Date.now()}}).catch(function(){}); } });

  // ── el recluta sigue al docente
  function indiceDe(k, n){ var c=-1; for(var i=0;i<st.slides.length;i++){ if(st.slides[i].k===k){ c++; if(c===Number(n||0)) return i; } } return -1; }
  /**
   * 🔴 16-oct · ADÓNDE VA EL RECLUTA (y nunca se queda quieto sin decirlo). Lo normal: la misma diapositiva (`k` y su vez `n`). Si no
   * la tiene (un mazo viejo, una página guardada de antes), con la lista del docente (`ks`) va a la última que sí tienen los dos,
   * y `exacto` es false: el rótulo dice dónde está su Comandante y ofrece ponerse al día.
   */
  function dondeVa(s){
    // (16-oct · la regla es del motor: GamificaPro sdk/directo.js, común con DPG; sin la pieza, la misma diapositiva o nada)
    var D=window.GP&&window.GP.directo;
    if(D) return D.dondeVa(st.slides.map(function(x){ return x.k; }), s);
    var i=indiceDe(s.k, s.n); return {i:i, exacto:i>=0};
  }
  // (lo que monta el mazo; la lista `ks` no: solo sirve para el plan B, y con el docente en los dos tramos del Genially cambia sin que cambie nada)
  function firmaMazo(s){ var m=s&&s.mazo; return m&&typeof m==='object' ? JSON.stringify([m.quien, m.off, m.orden, m.panel, m.ojo||[]]) : ''; }
  function seguirDocente(){
    if(!st.alumno||!st.per||SEG.parar) return;
    var M=window.SG&&window.SG.MOTOR; if(!M||!M.vigilarEnVivo) return;
    SEG.parar=M.vigilarEnVivo(st.per, function(d){
      SEG.d=d||{};
      var s=SEG.d.sesion;
      // 16-oct · el mazo cambia (otro docente, otra configuración, empieza o acaba el directo): se rehace con el que toca
      var fm=enDirecto()?firmaMazo(s):'', otroMazo=fm!==SEG.mazoDe; SEG.mazoDe=fm;
      if(SEG.on && s && s.activa && (Date.now()-Number(s.t||0))<3*3600e3){
        if(!!s.pres!==!!st.pres || Number(s.act||0)!==Number(st.act||0) || (!s.pres&&!s.act&&Number(s.sem)&&Number(s.sem)!==Number(st.sem))){
          st.pres=!!s.pres; st.act=Number(s.act)||0; if(Number(s.sem)) st.sem=Number(s.sem); st.i=0; pintar(); }
        else if(otroMazo) pintar();
        var va=dondeVa(s), i=va.i;
        SEG.perdido=va.exacto?null:{rot:String(s.rot||'')};
        if(i>=0&&i!==st.i) ir(i, false, true);
        // 2-oct · y lo que el docente ha descubierto (la carta volteada, el sello roto, el podio); sin `f`, como antes
        if(va.exacto&&i===st.i&&s.f!=null){ var slS=st.slides[i], fS=Math.max(0, Math.min((slS&&slS.frag)||0, Number(s.f)||0)); if(fS!==st.f){ st.f=fS; frags(); } }
      }
      else { SEG.perdido=null; if(otroMazo) pintar(); }   // (el directo ha acabado: vuelve a su propio mazo)
      var p=SEG.d.pregunta;
      if(p&&p.abierta&&p.id&&SEG.miaDe!==p.id){ SEG.miaDe=p.id; SEG.mia=null;
        if(M.miRespuesta) M.miRespuesta(st.per, p.id, st.ficha).then(function(r){ SEG.mia=r; SEG.miaSabe=p.id; pintarSeguir(); }, function(){ SEG.miaSabe=p.id; pintarSeguir(); });
        else SEG.miaSabe=p.id; }
      pintarSeguir();
    });
    // 18-sep · y las votaciones: si el docente lanza una desde su aula, se pinta aquí encima, sin salir de la presentación
    // (19-oct · sin los recuentos de cada voto, que aquí no se pintan: vigilarVotacionesAlumno, en motor.js)
    if(M.vigilarVotaciones && !SEG.pararVotos) SEG.pararVotos=(M.vigilarVotacionesAlumno||M.vigilarVotaciones)(st.per, function(l){
      var ahora=Date.now(), v=(l||[]).filter(function(x){ return x.isActive && !(x.stargateCierra && ahora>Number(x.stargateCierra)); })[0]||null;
      if((v&&v.id)!==(SEG.voto&&SEG.voto.id)){ SEG.voto=v; SEG.yaVote=false;
        if(v && M.miPapeleta) M.miPapeleta(st.per, v.id, st.ficha).then(function(pp){ SEG.yaVote=Object.keys(pp||{}).some(function(k){ return Number((pp||{})[k])>0; }); SEG.votoSabe=v.id; pintarSeguir(); }, function(){ SEG.votoSabe=v.id; pintarSeguir(); });
        else if(v) SEG.votoSabe=v.id; }
      else SEG.voto=v;
      pintarSeguir();
    });
  }
  /** El temporizador del aula, a la vista del recluta: se cuenta aquí (el docente solo manda cuándo acaba). */
  function relojAlumno(){
    var s=SEG.d&&SEG.d.sesion, c=s&&s.crono, el=root.querySelector('#ses-al-reloj');
    if(!el||!c) return;
    var q=Math.max(0, Math.round((Number(c.hasta)-Date.now())/1000));
    el.textContent=Math.floor(q/60)+':'+('0'+(q%60)).slice(-2);
    var caja=el.closest('.ses-al-crono'); if(caja) caja.classList.toggle('ultimos', q<=10);
    if(q<=0 && SEG.relojIv){ clearInterval(SEG.relojIv); SEG.relojIv=null; pintarSeguir(); }
  }
  function aliasMio(){ var r=vivos().filter(function(x){ return x.fid===st.ficha; })[0]; return (r&&r.alias)||''; }
  /** ¿El docente está emitiendo ahora mismo? (lo que bloquea al recluta) */
  function enDirecto(){
    var d=SEG.d&&SEG.d.sesion;
    return !!(st.alumno && !DIFERIDO && d && d.activa && (Date.now()-Number(d.t||0))<3*3600e3);
  }
  /** Un parpadeo en el rótulo: se ha intentado mover y no toca. Sin ventanas ni regañinas. */
  function avisoBloqueo(){
    var c=root.querySelector('.ses-al-sigo'); if(!c) return;
    c.classList.remove('avisa'); void c.offsetWidth; c.classList.add('avisa');
  }
  function pintarSeguir(){
    if(!st.alumno) return;
    var mazo=root.querySelector('#mazo'); if(!mazo) return;
    var s=SEG.d.sesion, vivo=s&&s.activa&&(Date.now()-Number(s.t||0))<3*3600e3, p=SEG.d.pregunta;
    // 23-dic · el panel lateral (en el móvil, debajo de la diapositiva) y, aparte, lo que siempre se ve: a quién sigue y el tiempo
    var P=ponerPanelAlumno(mazo), caja=P.panel, fijo='';
    var html='';
    // mientras emite, el recluta va con él y no puede moverse: el rótulo lo dice y no hay «volver al ritmo» que dar
    mazo.classList.toggle('ses-bloqueado', !!vivo);
    if(vivo) fijo+='<span class="ses-al-sigo">Siguiendo a tu Comandante</span>';
    // 16-oct · el plan B: si no tiene la diapositiva del docente, lo dice (nunca se queda quieto en silencio) y le pone al día
    if(vivo&&SEG.perdido) html+='<div class="ses-al-perdido" role="status"><b>Tu Comandante está en «'+esc(SEG.perdido.rot||'otra diapositiva')+'»</b>'
      +'<p>Esa aún no te ha llegado.</p><button type="button" class="btn primary" id="ses-al-aldia">Ponerme al día</button></div>';
    if(p&&p.abierta&&p.id&&esMatrizVivo(p)){
      // 11-nov (3) · la matriz de la clase: talento, nivel y su actividad; se cambia cuantas veces haga falta mientras siga abierta
      var yaC=SEG.mia?cruceMzv(SEG.mia.texto):null, opc=function(l, vacio){ return '<option value="">'+vacio+'</option>'+l.map(function(x){ return '<option>'+esc(x)+'</option>'; }).join(''); };
      html+='<div class="ses-al-pq ses-al-mzv'+(yaC?'':' abierta')+'"><b>La matriz de la clase</b><p>Tema: '+esc(String(p.texto).slice(LC_MZV.prefijo.length))+'</p>'
        +(yaC?'<p class="ses-al-mia">Tu cruce: <b>'+esc(yaC.im)+' × '+esc(yaC.bl)+'</b> · «'+esc(yaC.idea)+'». Puedes cambiarlo.</p>':'')
        +'<div class="ses-al-mzv-s"><select id="ses-mzv-im" aria-label="Talento">'+opc(LC_MZV.inteligencias||[], 'Talento')+'</select>'
        +'<select id="ses-mzv-bl" aria-label="Nivel">'+opc((LC_MZV.bloom||[]).slice().reverse(), 'Nivel')+'</select></div>'
        +'<input id="ses-mzv-idea" type="text" maxlength="200" placeholder="Tu actividad, en una frase" aria-label="Tu actividad, en una frase">'
        +'<button type="button" class="btn primary" id="ses-mzv-enviar">'+(yaC?'Cambiar mi cruce':'Enviar a la matriz')+'</button>'
        +'<span class="ses-al-msg" id="ses-al-msg"></span></div>';
    }
    else if(p&&p.abierta&&p.id&&esPractica(p)){
      // 11-nov (2) · el tablero de la práctica: dos botones y su enlace; se cambia cuantas veces haga falta mientras siga abierto
      var yaE=SEG.mia?estadoPractica(SEG.mia.texto):null;
      html+='<div class="ses-al-pq ses-al-prac'+(SEG.mia?'':' abierta')+'"><b>Manos a la obra</b>'
        +(yaE?'<p class="ses-al-mia">'+(yaE.k==='enlace'?'Tu enlace ya está en la galería.':yaE.k==='atascado'?'Tu Comandante sabe que te has atascado: va para allá.':'Tu Comandante sabe que vas bien.')+'</p>':'<p>¿Cómo vas?</p>')
        +'<div class="ses-al-prac-b"><button type="button" class="btn" data-ses-prac="'+esc(LC_PRAC.voy)+'">'+esc(LC_PRAC.voy)+'</button>'
        +'<button type="button" class="btn" data-ses-prac="'+esc(LC_PRAC.atascado)+'">'+esc(LC_PRAC.atascado)+'</button></div>'
        +'<input id="ses-al-resp" type="url" inputmode="url" maxlength="280" placeholder="Pega aquí el enlace de lo que has creado" aria-label="El enlace de lo que has creado">'
        +'<button type="button" class="btn primary" id="ses-al-enviar">Enviar el enlace</button>'
        +'<span class="ses-al-msg" id="ses-al-msg"></span></div>';
    }
    else if(p&&p.abierta&&p.id){
      var pend=!SEG.mia;
      html+='<div class="ses-al-pq'+(pend?' abierta':'')+'"><b>Pregunta en directo</b><p>'+esc(p.texto)+'</p>'
        +(pend?'<textarea id="ses-al-resp" maxlength="280" rows="2" placeholder="Tu respuesta"></textarea><button type="button" class="btn primary" id="ses-al-enviar">Enviar</button>'
             :'<p class="ses-al-mia">Tu respuesta: «'+esc(SEG.mia.texto)+'»</p>')
        +'<span class="ses-al-msg" id="ses-al-msg"></span></div>';
    }
    var cr=s&&s.crono, crVivo=cr&&Number(cr.hasta)>Date.now();
    if(crVivo) fijo+='<div class="ses-al-crono"><b>Tiempo</b><span id="ses-al-reloj">…</span></div>';
    var vt=SEG.voto;
    if(vt) html+='<div class="ses-al-vt"><b>'+(vt.stargateModo==='diferido'?'Votación abierta':'Votación en directo')+'</b><p>'+esc(vt.title||vt.titulo||'')+'</p>'
      +(SEG.yaVote?'<p class="ses-al-mia">Tu voto ya está dentro.</p>'
        :'<div class="vt-ops vt-ops-al">'+(vt.options||[]).map(function(o){ return '<button type="button" class="btn" data-ses-voto="'+esc(o.id)+'" data-ses-vev="'+esc(vt.id)+'">'+esc(o.title)+'</button>'; }).join('')+'</div><p class="ses-err" id="ses-voto-msg"></p>')
      +'</div>';
    // (lo que se está escribiendo no se pisa al repintar)
    var ta=caja.querySelector('#ses-al-resp'), borrador=ta?ta.value:'';
    // (la matriz: lo elegido y lo escrito tampoco)
    var mzvAntes=['ses-mzv-im','ses-mzv-bl','ses-mzv-idea'].map(function(id){ var x=caja.querySelector('#'+id); return x?x.value:''; });
    if(P.fijo.getAttribute('data-html')!==fijo){ P.fijo.setAttribute('data-html', fijo); P.fijo.innerHTML=fijo; }
    if(crVivo){ relojAlumno(); if(!SEG.relojIv) SEG.relojIv=setInterval(relojAlumno, 500); }
    panelAlumno(P, vivo);
    if(!html) html='<p class="ses-al-nada">Cuando tu Comandante lance una pregunta o una votación, saldrá aquí sola.</p>';
    // (con el id: dos preguntas seguidas con el mismo texto son dos)
    if(p&&p.abierta) html+='<i hidden data-pq="'+esc(p.id)+'"></i>';
    if(caja.getAttribute('data-html')===html) return;
    caja.setAttribute('data-html', html); caja.innerHTML=html;
    var ta2=caja.querySelector('#ses-al-resp'); if(ta2&&borrador) ta2.value=borrador;
    ['ses-mzv-im','ses-mzv-bl','ses-mzv-idea'].forEach(function(id, i){ var x=caja.querySelector('#'+id); if(x&&mzvAntes[i]) x.value=mzvAntes[i]; });
    var ad=caja.querySelector('#ses-al-aldia'); if(ad) ad.onclick=function(){ ad.disabled=true; location.reload(); };
    var v=caja.querySelector('#ses-al-volver'); if(v) v.onclick=function(){ SEG.on=true; var s2=SEG.d.sesion; if(s2){ var i=indiceDe(s2.k,s2.n); if(i>=0) ir(i,false,true); } pintarSeguir(); };
    Array.prototype.forEach.call(caja.querySelectorAll('[data-ses-prac]'), function(b){ b.onclick=function(){
      var M=window.SG&&window.SG.MOTOR, txt=b.getAttribute('data-ses-prac'), msg=caja.querySelector('#ses-al-msg');
      b.disabled=true; if(msg) msg.textContent='Enviando…';
      M.responderPregunta(st.per, p.id, st.ficha, aliasMio(), txt).then(function(){ SEG.mia={texto:txt}; caja.removeAttribute('data-html'); pintarSeguir(); },
        function(e){ b.disabled=false; if(msg) msg.textContent='No se ha podido enviar: '+(e&&e.message||e); });
    }; });
    var mzE=caja.querySelector('#ses-mzv-enviar');
    if(mzE) mzE.onclick=function(){
      var M=window.SG&&window.SG.MOTOR, msg=caja.querySelector('#ses-al-msg'), v=function(id){ var x=caja.querySelector('#'+id); return x?String(x.value||'').trim():''; };
      var im=v('ses-mzv-im'), bl=v('ses-mzv-bl'), idea=v('ses-mzv-idea');
      if(!im||!bl||!idea){ msg.textContent=!im?'Elige un talento.':!bl?'Elige un nivel.':'Escribe tu actividad.'; return; }
      var txt=im+LC_MZV.por+bl+LC_MZV.separa+idea;
      mzE.disabled=true; msg.textContent='Enviando…';
      M.responderPregunta(st.per, p.id, st.ficha, aliasMio(), txt).then(function(){ SEG.mia={texto:txt};
          ['ses-mzv-im','ses-mzv-bl','ses-mzv-idea'].forEach(function(id){ var x=caja.querySelector('#'+id); if(x) x.value=''; });
          caja.removeAttribute('data-html'); pintarSeguir(); },
        function(e){ mzE.disabled=false; msg.textContent='No se ha podido enviar: '+(e&&e.message||e); });
    };
    var en=caja.querySelector('#ses-al-enviar');
    if(en) en.onclick=function(){
      var M=window.SG&&window.SG.MOTOR, txt=(caja.querySelector('#ses-al-resp').value||'').trim(), msg=caja.querySelector('#ses-al-msg');
      if(!txt){ msg.textContent='Escribe algo antes de enviar.'; return; }
      if(esPractica(p) && !/https?:\/\//i.test(txt)){ msg.textContent='Pega el enlace completo (empieza por https://).'; return; }
      en.disabled=true; msg.textContent='Enviando…';
      M.responderPregunta(st.per, p.id, st.ficha, aliasMio(), txt).then(function(){ SEG.mia={texto:txt}; pintarSeguir(); },
        function(e){ en.disabled=false; msg.textContent='No se ha podido enviar: '+(e&&e.message||e); });
    };
  }

  /** 30-nov · al cerrar la ventana que abrió la rueda del panel: de vuelta a la página de donde se vino (si es de esta web). */
  function volverDeConfigurar(){
    if(!CONFIGURAR) return; CONFIGURAR=false;
    // abierta por la rueda del panel en una pestaña aparte: se cierra y se vuelve al panel, que sigue ahí
    try{ if(window.opener&&!window.opener.closed){ window.close(); if(window.closed) return; } }catch(e){}
    try{ var u=new URL(location.href); u.searchParams.delete('configurar'); history.replaceState(history.state,'',u.pathname+u.search+u.hash); }catch(e){}
    var ref=''; try{ ref=document.referrer?new URL(document.referrer):''; }catch(e){ ref=''; }
    if(ref&&ref.origin===location.origin&&!/\/sesion\.html$/.test(ref.pathname)&&history.length>1) history.back();
  }
  function wire(){
    var mazo=root.querySelector('#mazo');
    wireYt(root);
    var a=root.querySelector('#ant'), g=root.querySelector('#sig');
    if(a) a.onclick=function(){ retroceder(); };
    if(g) g.onclick=function(){ avanzar(); };
    Array.prototype.forEach.call(root.querySelectorAll('.barra-pasos .p'),function(b){
      b.onclick=function(){ ir(Number(b.getAttribute('data-i'))); };
    });
    Array.prototype.forEach.call(root.querySelectorAll('.sem-tira .s'),function(b){
      b.onclick=function(){ irASesion(b.hasAttribute('data-act')?'a'+b.getAttribute('data-act'):b.hasAttribute('data-pres')?0:Number(b.getAttribute('data-sem')), 0); };
    });
    var cg=root.querySelector('#ses-cambiar');
    if(cg) cg.onclick=function(){ elegirGrupo(st.grupos); };
    var sb=root.querySelector('#ses-salir-b'), sbT=null;
    if(sb) sb.onclick=function(){
      if(!sb.classList.contains('seguro')){ sb.classList.add('seguro'); sb.textContent='⏻ ¿Salir?';
        clearTimeout(sbT); sbT=setTimeout(function(){ sb.classList.remove('seguro'); sb.textContent='⏻'; }, 3500); return; }
      salir();
    };
    var pr=root.querySelector('#proyectar');
    if(pr) pr.onclick=function(){ if(!enPantalla()) pantallaCompleta(); };
    var sn=root.querySelector('#ses-son'); if(sn) sn.onclick=function(){ alternarSon(); };
    var pc=root.querySelector('#ses-pantalla');
    if(pc) pc.onclick=function(){ pantallaCompleta(); };
    Array.prototype.forEach.call(root.querySelectorAll('[data-ses-ventana]'),function(b){ b.onclick=function(){ abrirEnVentana(); }; });
    var bCfg=document.getElementById('prep-cfg');
    if(bCfg) bCfg.onclick=function(){
      // 29-nov · con las diapositivas de verdad de la clase que se prepara (y su ojo); sin la pieza, las notas sueltas, como antes
      var vista=vistaRueda();
      window.SG.CFGSESION.abrir({ per:st.per, grupo:st.nombre||st.per, nombre:st.miNombre, off:apagadas(), orden:ordenGuardado(), verSesion:false, diapos:vista, notas:vista?null:notasRueda(),
        presentacion:presentacionCfg(),
        alCerrar:function(){ OJO.vista=null; if(NOTAS.rueda&&NOTAS.rueda===vista) NOTAS.rueda=null; volverDeConfigurar(); },
        // 10-oct · y al reordenar, igual
        alOrdenar:function(o){ var S=Object.assign({}, st.ordenDelGrupo||(st.d&&st.d.modOrdenSesion)||{});
          if(o.length) S[st.miNombre]=o; else delete S[st.miNombre];
          st.ordenDelGrupo=S; pintar(); },
        // al guardar, el mazo se rehace con lo que has elegido, sin recargar (y sin moverte si estabas a mitad)
        alGuardar:function(off){ var S=Object.assign({}, st.sesionesDelGrupo||(st.d&&st.d.sesiones)||{});
          if(off.length) S[st.miNombre]=off; else delete S[st.miNombre];
          st.sesionesDelGrupo=S; pintar(); } });
    };
    // 30-nov · llegada desde la rueda del panel: se abre sola, una vez, cuando la clase ya está montada (con su ojo)
    if(CONFIGURAR&&!CONFIGURAR_ABIERTA&&bCfg&&st.todas&&st.todas.length){ CONFIGURAR_ABIERTA=true;
      setTimeout(function(){ var b=document.getElementById('prep-cfg'); if(b) b.click(); },60); }
    Array.prototype.forEach.call(root.querySelectorAll('#ses-tramos .tr'),function(b){
      b.onclick=function(){ if(!b.disabled) irATramo(b.getAttribute('data-t')); };
    });
    Array.prototype.forEach.call(root.querySelectorAll('[data-copiar-ses]'),function(bt){
      bt.onclick=function(){
        var tr=bt.getAttribute('data-copiar-ses'), ruta='sesion.html?embed=1'+(tr==='pres'?'&pres=1':/^act\d$/.test(tr)?'&act='+tr.slice(3):tr?'&tramo='+tr:''), tit='STARGATE · '+bt.textContent.replace(/^<\/>\s*/,'');
        var M=window.SG&&window.SG.MOTOR, cod=M&&M.codigoGenially?M.codigoGenially(ruta,tit)
          :'<iframe src="'+location.origin+'/'+ruta+'" width="1200" height="675" style="border:0;width:100%;height:100%" allow="fullscreen; clipboard-write; autoplay; encrypted-media" allowfullscreen title="'+tit+'"></iframe>';
        var ant=bt.innerHTML;
        try{ navigator.clipboard.writeText(cod).then(function(){ bt.textContent='✓ Copiado'; setTimeout(function(){ bt.innerHTML=ant; },1800); }); }
        catch(e){ bt.textContent='No se ha podido copiar'; }
      };
    });
    var cp=root.querySelector('#copiarForo');
    if(cp) cp.onclick=function(){
      var pre=root.querySelector('.foro-det .foro-msg'); if(!pre) return;
      try{ navigator.clipboard.writeText(pre.textContent); cp.textContent='Copiado ✓';
           setTimeout(function(){ cp.textContent='Copiar el mensaje'; },1800); }
      catch(e){ cp.textContent='Selecciónalo y copia'; }
    };
    if(mazo) mazo.focus();
  }

  // 2-oct · el sonido se quita en otra ventana (la del proyector, la de la sesión): esta se entera
  window.addEventListener('storage', function(e){ if(e.key==='sgSonido') pintarSon(); });
  // teclado: ← → y espacio. Se escucha en el documento porque en pantalla completa el foco puede
  // estar en el iframe de YouTube y entonces el mazo ya no recibe las teclas.
  document.addEventListener('keydown',function(e){
    // (15-sep · con el selector de grupo o la puerta en pantalla no hay diapositivas que pasar: el mando
    // redibujaba el grupo de antes y el selector desaparecía)
    if(!st.slides.length || !root.querySelector('.lienzo')) return;
    if(PRES){   // (en la presentación, las teclas pasan al mando; F, la pantalla completa, se queda aquí)
      if((e.key==='f'||e.key==='F')&&!e.metaKey&&!e.ctrlKey&&!e.altKey){ e.preventDefault(); pantallaCompleta(); return; }
      if(/^(ArrowRight|ArrowLeft|PageDown|PageUp| |r|R)$/.test(e.key)&&!e.metaKey&&!e.ctrlKey&&!e.altKey){ e.preventDefault(); if(PZ.p) PZ.p.tecla(e.key, e.shiftKey); }
      return;
    }
    if(root.querySelector('.ses-ficha')){ if(/^(Escape|ArrowRight|ArrowLeft|PageDown|PageUp| )$/.test(e.key)){ e.preventDefault(); cerrarFicha(); } return; }
    if(/^(INPUT|SELECT|TEXTAREA)$/.test((e.target&&e.target.tagName)||'')) return;
    // la barra espaciadora sobre un botón lo pulsa (no pasa de diapositiva); las flechas y el mando, siempre
    // 2-oct · Intro o espacio sobre lo escondido (llegando con el tabulador) lo descubre, como pulsarlo
    var rv=e.target&&e.target.closest&&e.target.closest('.lienzo [data-revelable]');
    if(rv&&(e.key==='Enter'||e.key===' ')&&!rv.classList.contains('on')){ e.preventDefault(); fijarF(st.f+1); return; }
    if(e.key===' ' && e.target && e.target.closest && e.target.closest('button,a,[role=button]')) return;
    if((e.key==='r'||e.key==='R')&&!e.metaKey&&!e.ctrlKey&&!e.altKey){ e.preventDefault(); alternarRev(); return; }
    if((e.key==='m'||e.key==='M')&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!st.alumno){ e.preventDefault(); alternarSon(); return; }
    if((e.key==='f'||e.key==='F')&&!e.metaKey&&!e.ctrlKey&&!e.altKey){ e.preventDefault(); pantallaCompleta(); return; }
    if((e.key==='b'||e.key==='B')&&!e.metaKey&&!e.ctrlKey&&!e.altKey){ e.preventDefault(); barTecla(); return; }
    if(e.key==='Escape'&&document.body.classList.contains('proyectando')){ e.preventDefault(); pantallaCompleta(); return; }
    if(e.key==='ArrowRight'||e.key==='PageDown'||e.key===' '){ e.preventDefault(); avanzar(); }
    else if(e.key==='ArrowLeft'||e.key==='PageUp'){ e.preventDefault(); retroceder(); }
  });

  // ---------- arranque ----------
  function arrancar(d){
    if(d&&!d.error){
      st.tipo=(d.tipo||'REGULAR'); st.nombre=d.nombre||''; st.inicio=d.inicio||''; st.pausas=d.pausas||[];
      // 21-dic · en un PUA, las actividades con las semanas de su programación y los textos de sus retos (RETOS_TIPO)
      if(window.SG&&SG.actividadesDe) ACTS=SG.actividadesDe(st.tipo);
      if(window.SG&&SG.textosPorTipo) SG.textosPorTipo(st.tipo);
      // 🔴 El tablero entero, no solo el tipo y la fecha. Norberto: «toda esta info es ORO y anima a
      // vencer». Y es verdad: el ranking, quién ha completado algo y qué habéis dicho en el ticket
      // son de este grupo y de nadie más — proyectarlos es lo que convierte una tabla en una clase.
      st.d = d;
    }
    st.pres=q.get('pres')==='1';   // 26-sep · la presentación de la asignatura (sesión 1)
    st.act=Number(q.get('act'))||0;   // 26-sep · la sesión de una actividad
    var forzada=parseInt(q.get('sem')||'0',10);
    var hoy=window.SGCAL.semanaActual(st.inicio, st.pausas);
    st.semHoy=hoy&&hoy>0?hoy:1;
    st.sem=forzada||st.semHoy;
    if(I_URL!=null){ st.i=I_URL; I_URL=null; }   // 16-nov · el mando aparte, en la diapositiva en la que estaba
    if(st.alumno && st.sem>st.semHoy) st.sem=st.semHoy;   // 25-sep · el recluta, nunca más allá de la semana en curso
    if(sinCuentaSemana() && st.sem>st.semHoy) st.sem=st.semHoy;   // 17-nov · y quien abre el enlace sin cuenta: tampoco una semana que no ha llegado
    // 16-sep · el ticket de salida se pide YA, en paralelo: Apps Script tarda unos segundos en despertar, y así
    // cuando el docente llega a esa diapositiva las respuestas ya están (o ya se sabe que no van a llegar)
    precargarTickets();
    // 15-sep (noche) · las reflexiones del grupo, antes de pintar (como mucho 2,5 s): «Lo que dijisteis» sale o no sale
    // desde el principio y no mueve de sitio la diapositiva que se está viendo
    // 16-sep · y si llegan DESPUÉS de esos 2,5 s (red lenta), no se pierden: si el docente sigue en la portada, el mazo
    // se vuelve a montar con ellas. En cualquier otra diapositiva no se toca nada: no se mueve lo que se está viendo.
    var pintado=false;
    setTimeout(function(){ if(!pintado){ pintado=true; pintar(); } }, 2500);
    var llegan=function(){ if(!pintado){ pintado=true; pintar(); } else if(st.i===0) pintar(); };
    Promise.all([precargarReflexiones(), precargarVotaciones()]).then(llegan, llegan);
  }

  /**
   * ════════ EL MISMO ENLACE PARA TODOS TUS GRUPOS ════════
   *
   * Norberto lo preguntó y es la pregunta correcta: «¿estos embeds detectan al profe y muestran
   * automáticamente la info del docente que ha iniciado sesión? Sería lo mejor para que el mismo
   * embed nos sirva para todo». Sí — y ya lo hacían el aula y la llamada a filas; esta se había
   * quedado atrás pidiendo `?per=` en el enlace.
   *
   * 🔴 Y no es comodidad: un enlace con el grupo dentro obliga a montar el Genially OTRA VEZ por
   * cada grupo y por cada curso. Sin él, se pega UNA vez y no se vuelve a tocar: ni al crear un
   * grupo nuevo, ni el año que viene. Es la misma razón por la que `validar.html` tampoco lo lleva.
   *
   * Si lleva `?per=` se respeta (un referente puede querer proyectar un grupo que no es suyo).
   */
  /**
   * 14-sep · EL EMBED DE GENIALLY, PARA TODOS. Norberto: «el referente les va a dar los Geniallys
   * hechos… que en ese embed pida iniciar sesión al docente, detecte sus grupos, primero le pregunte
   * en qué grupo estamos y entonces lance la presentación que toca. El mismo embed para todos los
   * grupos y profesores». Antes, sin sesión, se quedaba en el calendario estándar SIN botón para
   * entrar (dentro de un Genially no hay otra forma de hacerlo), y con varios grupos cogía el primero.
   */
  function porLaCuenta(){
    var M = window.SG && window.SG.MOTOR;
    if (!M || !M.sesion || !M.misPERs) return sinGrupo();
    root.innerHTML=cargando('Buscando tus grupos…','');
    M.sesion().then(function(yo){
      if (!yo) return puertaSesion();
      st.yo = yo;
      return M.misPERs(yo.correo).then(function(ps){
        var vivos = (ps||[]).filter(function(x){ return x.estado === 'en marcha'; });
        var lista = vivos.length ? vivos : (ps||[]);
        if (!lista.length) return comoRecluta(yo);
        st.grupos = lista;
        if (lista.length === 1) { st.per = lista[0].id; return cargarYArrancar(); }
        elegirGrupo(lista);
      });
    }).catch(function(){ sinRed(porLaCuenta); });
  }
  /** Sin conexión (o el servidor no contesta): se dice, y un botón para volver a intentarlo. */
  function sinRed(otraVez){
    caja('<h2>No llega el tablero de tu grupo</h2>'
      +'<p class="sub">Parece que falla la conexión. Comprueba la wifi y vuelve a intentarlo.</p>'
      +'<button class="btn primary grande" id="ses-reintentar">↻ Reintentar</button>');
    document.getElementById('ses-reintentar').onclick=function(){ otraVez(); };
  }
  function caja(html){ root.innerHTML='<div class="ses-puerta"><img class="ses-cap" src="assets/img/capitan/saluda.png" alt="">'
    +'<div class="ses-puerta-txt"><div class="kicker">STARGATE · La sesión de la semana</div>'+html+'</div></div>'; }
  function puertaSesion(err){
    caja('<h2>Entra con tu cuenta de docente</h2>'
      +'<p class="sub">Te enseño la sesión de tu grupo, en la semana que toca.</p>'
      +'<button class="btn primary grande btn-google" id="ses-entrar">'+((window.SG && window.SG.LOGO_G) || '')+'<span>Iniciar sesión con Google</span></button>'
      +(err?'<p class="ses-err">'+esc(err)+'</p>':''));
    document.getElementById('ses-entrar').onclick=function(){
      window.SG.MOTOR.entrar().then(function(){ porLaCuenta(); })
        .catch(function(e){ puertaSesion('No he podido entrar: '+(e&&e.message||e)); });
    };
  }
  /**
   * 15-sep · SI QUIEN ENTRA ES UN ESTUDIANTE. Norberto: «¿qué ocurre si un estudiante intenta entrar
   * desde aquí? ¿podríamos hacer que le llevara directamente a su Nave del recluta?». Sí: la misma
   * pregunta que hace la portada. De un grupo → su Nave, aquí mismo (sin la cabecera si va dentro de
   * un Genially); de varios → elige; de ninguno → sus palabras: que esas credenciales no son de
   * ningún Comandante, y otra cuenta.
   */
  function comoRecluta(yo){
    var M=window.SG&&window.SG.MOTOR;
    if(!M||!M.misGruposDeAlumno) return sinGrupos(yo);
    root.innerHTML=cargando('Buscando tu Nave…','');
    return M.misGruposDeAlumno(yo.uid).then(function(gs){
      gs=gs||[];
      var nave=function(per){ return 'recluta.html?per='+encodeURIComponent(per)+(EMBED?'&embed=1':''); };
      // 🔴 17-sep · dentro de la presentación (o desde «En vivo»), el recluta VE la sesión, al ritmo de su Comandante
      if(EMBED||SEGUIR||DIFERIDO){
        var entrar=function(g){ st.alumno=true; st.ficha=g.ficha; st.profeMio=g.profe||''; st.per=g.per; st.i=0; st.sem=0; cargarYArrancar(); };
        var elDeLaNave=DIFERIDO&&st.per?gs.filter(function(g){ return g.per===st.per; })[0]:null;   // (el grupo del que viene)
        if(elDeLaNave) return entrar(elDeLaNave);
        if(gs.length===1) return entrar(gs[0]);
        if(gs.length>1){
          caja('<h2>¿En qué clase estás?</h2><p class="sub">Estás alistado en más de un grupo.</p><div class="ses-grupos">'
            +gs.map(function(g,i){ return '<button type="button" class="ses-grupo" data-al="'+i+'"><b>'+esc(g.nombreGrupo||g.per)+'</b><span>Ver la sesión</span></button>'; }).join('')+'</div>'+quienSoy(yo));
          cablearSalir();
          Array.prototype.forEach.call(root.querySelectorAll('[data-al]'),function(b){ b.onclick=function(){ entrar(gs[Number(b.getAttribute('data-al'))]); }; });
          return;
        }
      }
      if(gs.length===1){ location.replace(nave(gs[0].per)); return; }
      if(!gs.length) return sinGrupos(yo);
      caja('<h2>Tu Nave te espera</h2><p class="sub">Esta presentación es del profesorado. Estás alistado en más de un grupo: ¿a qué Nave vas?</p>'
        +'<div class="ses-grupos">'+gs.map(function(g){
          return '<a class="ses-grupo" href="'+esc(nave(g.per))+'"><b><img class=ico src=assets/img/iconos/p/cohete.png alt> '+esc(g.nombreGrupo||g.per)+'</b><span>Ir a mi Nave</span></a>'; }).join('')+'</div>'
        +quienSoy(yo));
      cablearSalir();
    }).catch(function(){ sinGrupos(yo); });
  }
  function sinGrupos(yo){
    caja('<h2 class="ses-h-larga">Lo siento, esas credenciales no coinciden con las de ningún comandante.</h2>'
      +'<p class="sub">Has entrado como <b>'+esc(yo.correo||'')+'</b>. ¿Quieres intentarlo con otra cuenta?</p>'
      +'<button class="btn primary grande" id="ses-otra">Entrar con otra cuenta</button>'
      +'<p class="small muted">¿Eres recluta y aún no te has alistado? Hazlo en stargate.mistercuarter.es con el código de tu clase.</p>'
      // 16-nov · el recluta que se alistó con otra cuenta (PER 16450, en plena clase): la línea fija y la ayuda para encontrarla
      +'<div class="sg-otra-cuenta" id="ses-otra-ayuda"><p class="gpo-linea"><b>¿Ya te habías alistado y no ves tu clase o tu personaje?</b> '
      +'Hay un 99 % de probabilidades de que estés en otra cuenta.</p></div>');
    document.getElementById('ses-otra').onclick=function(){ salir(); };
    if(window.SG&&window.SG.ayudaOtraCuenta) window.SG.ayudaOtraCuenta(document.getElementById('ses-otra-ayuda'),{ per:st.per||q.get('per')||'',
      correo:(yo&&yo.correo)||'', alEntrar:function(){ location.reload(); } });
  }
  /** Quién ha entrado, y el botón para salir (15-sep · Norberto: «aquí necesito también un botón para cerrar sesión de Google»). */
  function quienSoy(yo){
    return '<p class="ses-quien">Has entrado como <b>'+esc((yo&&yo.correo)||'')+'</b> '
      +'<button type="button" class="btn min" id="ses-salir">⏻ Cerrar sesión</button></p>';
  }
  function salir(){
    apagarDirecto();   // (30-sep · quien sale deja de emitir: si no, su clase se quedaba siguiendo una sesión parada)
    if(st.fuera){ try{ st.fuera(); }catch(e){} st.fuera=null; }
    var M=window.SG&&window.SG.MOTOR, fin=function(){ st.yo=null; st.grupos=null; st.slides=[]; if(!q.get('per')) st.per=''; puertaSesion(); };
    if(M&&M.salir) M.salir().then(fin, fin); else fin();
  }
  function cablearSalir(){ var b=document.getElementById('ses-salir'); if(b) b.onclick=function(){ b.disabled=true; salir(); }; }
  function elegirGrupo(lista){
    // lo que estuviera vivo en la diapositiva (la llamada pregunta cada 4 s), fuera antes de cambiar
    if(st.fuera){ try{ st.fuera(); }catch(e){} st.fuera=null; }
    caja('<h2>¿En qué grupo estamos?</h2>'
      +'<div class="ses-grupos">'+lista.map(function(g){
        return '<button type="button" class="ses-grupo" data-per="'+esc(g.id)+'"><b>'+esc(g.nombre||g.id)+'</b>'
          +'<span>'+(g.estado==='en marcha'?'Semana '+g.semana+' de '+g.total:esc(g.estado))+(g.stargate&&g.stargate.tipo==='PUA'?' · PUA':'')+'</span></button>';
      }).join('')+'</div>'+(st.yo?quienSoy(st.yo):''));
    cablearSalir();
    Array.prototype.forEach.call(root.querySelectorAll('.ses-grupo'),function(b){
      b.onclick=function(){ var nuevo=b.getAttribute('data-per'); if(nuevo!==st.per){ apagarDirecto(); DIRECTO.aMano=false; } st.per=nuevo; st.i=0; st.sem=0; cargarYArrancar(); };
    });
  }
  function sinGrupo(msg){
    st.aviso='<div class="card aviso-per"><h3>¿De qué grupo?</h3>'
      +'<p>'+(msg||'Ábrela desde <a href="consola.html">tu Nave</a>, o entra con tu cuenta y la deduzco sola.')
      +' Mientras tanto, este es el calendario estándar.</p></div>';
    arrancar(null);
  }
  /**
   * Cómo se llama quien proyecta EN ESTE GRUPO (el nombre que llevan en «profe» las fichas de su
   * escuadrón): con él, «han movido ficha», las misiones y el ticket de salida son de SU clase.
   */
  /**
   * 18-sep · TU SESIÓN A MEDIDA, LEÍDA DEL GRUPO AL MOMENTO. La puerta pública (el tablero) guarda 30 s de copia: quien
   * acaba de quitar una sección en «Mis enlaces» y abre la sesión la vería todavía entera. El docente sí puede leer su
   * grupo directamente, así que se lee aquí; y si llega cuando la sesión ya arrancó, se rehace el mazo mientras siga en
   * la portada (con una red lenta no se pierde; más adelante no se mueve nada de lo que se está viendo).
   */
  // (10-oct · tarde = el nombre llegó cuando la sesión ya se había pintado sin él, de serie: se repinta aunque no cambie nada
  // de lo leído, que «antes» ya se calcula con el nombre puesto)
  function configFresca(per, tarde){
    var M=window.SG&&window.SG.MOTOR; if(!M||!M.getDoc||st.alumno) return;
    M.getDoc(M.doc(M.db,'projects',per)).then(function(pd){
      if(per!==st.per) return;
      var antes=JSON.stringify([apagadas(), ordenGuardado()]), S=(((pd&&pd.exists()?pd.data():{})||{}).stargate||{});
      st.sesionesDelGrupo=S.sesiones||{};
      st.ordenDelGrupo=S.modOrdenSesion||{};   // 10-oct · y su orden (la rueda, arrastrando)
      if(st.slides && st.slides.length && st.i===0 && (tarde || JSON.stringify([apagadas(), ordenGuardado()])!==antes)) pintar();
    }).catch(function(){});
  }
  /**
   * 17-nov · CUÁNTAS REPETIDAS PIDE UN SOBRE EN ESTE GRUPO (la nivelación del álbum: 3, o 5 en los que nacen en la versión 3 del
   * motor), para las novedades del Mercado. Lo lee SG.repesDelGrupo (stargate.js) del grupo o de su tarjeta; si el motor aún no
   * ha llegado, lo vuelve a intentar unos segundos. Si cambia y la sesión sigue en la portada, se rehace el mazo.
   */
  function mirarRepes(per, intentos){
    if(!window.SG||!SG.repesDelGrupo) return;
    SG.repesDelGrupo(per).then(function(cambio){
      if(cambio===null){ if((intentos||0)<10) setTimeout(function(){ mirarRepes(per, (intentos||0)+1); }, 1000); return; }
      if(cambio&&per===st.per&&st.slides&&st.slides.length&&st.i===0) pintar();
    });
  }
  function miNombreDe(per, listo){
    mirarRepes(per);
    var g=(st.grupos||[]).filter(function(x){ return x.id===per; })[0];
    if(g){ st.miNombre=g.miNombre||''; if(st.miNombre) configFresca(per); return listo(); }
    var hecho=false, fin=function(){ if(!hecho){ hecho=true; listo(); } };
    setTimeout(fin, 4000);   // sin motor o sin cuenta, la sesión sale igual (con el grupo entero)
    var ir_=function(){
      var M=window.SG&&window.SG.MOTOR; if(!M||!M.sesion) return fin();
      M.sesion().then(function(yo){
        if(!yo) return fin();
        return M.misPERs(yo.correo).then(function(ps){
          var x=(ps||[]).filter(function(y){ return y.id===per; })[0];
          st.miNombre=(x&&x.miNombre)||'';
          if(x && !st.alumno) st.yo=st.yo||yo;   // es docente de este grupo: puede emitir en directo
          if(!st.grupos) st.grupos=(ps||[]).filter(function(y){ return y.estado==='en marcha'; });
          if(x && !st.alumno) configFresca(per, hecho && !!st.miNombre);   // (pasados los 4 s, la sesión ya salió sin su nombre)
          fin();
        });
      }).catch(fin);
    };
    if(window.SG&&window.SG.MOTOR) ir_(); else document.addEventListener('sg:motor', ir_);
  }
  /**
   * 🔴 14-sep · LOS DATOS, FRESCOS. `perData` contesta primero con la copia del navegador (hasta 12 h)
   * y luego con la de verdad, y aquí se arrancaba con la PRIMERA: el ranking, «han movido ficha» y la
   * llamada a filas salían con los datos de la mañana (el laboratorio lo pilló: Sara fichaba, el
   * contador decía «1» y su cara no salía porque se había alistado después). Ahora se espera a la
   * de verdad; la copia solo se usa si la red tarda más de 6 s.
   */
  function cargarYArrancar(){
    root.innerHTML=cargando('Preparando la sesión…','Semana en curso de '+esc(st.per));
    var yaArranco=false, copia=null, per=st.per;
    miNombreDe(per, function(){
      var espera=setTimeout(function(){ if(!yaArranco&&copia){ yaArranco=true; arrancar(copia); } }, 6000);
      // 19-oct · el docente, con lo que acaba de cambiar (abrir un capítulo antes, congelar una semana); el recluta, con lo
      // guardado: no cambia nada del calendario y así no relee el grupo cada vez que alguien abre la sesión
      window.SGCAL.perData(API, per, function(d,esCache){
        if(per!==st.per) return;
        if(esCache){ copia=d; return; }
        if(yaArranco){ if(d&&!d.error) st.d=d; return; }   // llegó tarde: sirve para lo que queda
        yaArranco=true; clearTimeout(espera);
        // 🔴 15-sep · si falla la red, la copia del navegador; y si no hay ninguna de las dos, se dice
        // (antes arrancaba con el error: la semana 1 del calendario estándar, sin datos y sin aviso)
        var bueno=d&&!d.error?d:copia;
        if(bueno) arrancar(bueno); else sinRed(cargarYArrancar);
      }, !st.alumno);
    });
  }
  /** Volver a pedir el tablero (alguien ficha y no está en la lista: se ha alistado después). */
  var refrescado=0;
  function refrescarTablero(){
    var F=window.SG&&window.SG.FUENTE;
    if(!F||!F.tablero||Date.now()-refrescado<15000) return Promise.resolve(false);
    refrescado=Date.now();
    // (fresco: el tablero público se guarda 30 s en el servidor, y quien acaba de alistarse no estaría)
    return F.tablero(st.per, true).then(function(d){ if(d&&!d.error){ st.d=d; return true; } return false; }).catch(function(){ return false; });
  }

  function comoAlumnoDe(per){
    var M=window.SG&&window.SG.MOTOR; if(!M||!M.sesion) return cargarYArrancar();
    M.sesion().then(function(yo){
      if(!yo) return cargarYArrancar();
      return M.misGruposDeAlumno(yo.uid).then(function(gs){
        var g=(gs||[]).filter(function(x){ return x.per===per; })[0];
        if(g){ st.alumno=true; st.ficha=g.ficha; st.profeMio=g.profe||'';
          // (30-sep · el recluta que llega por el enlace del chat ve la sesión limpia: sin la cabecera de «Solo profesorado»)
          if(SEGUIR) document.body.classList.add('embed'); }
        cargarYArrancar();
      });
    }).catch(function(){ cargarYArrancar(); });
  }
  if(!st.per){
    if (window.SG && window.SG.MOTOR) porLaCuenta();
    else document.addEventListener('sg:motor', porLaCuenta);
  } else if(SEGUIR || DIFERIDO){
    // 🔴 25-sep · y EN DIFERIDO, también como recluta. Norberto: «en la sesión sale el avatar viejo (en el mensaje de la semana
    // no)». La que abre la Nave lleva ?per= y entraba sin saber quién mira: sin su Comandante (el retrato por defecto y
    // «Vuestro docente» sin nombre), sin el panel de SU Comandante y sin el tope de la semana en curso
    if (window.SG && window.SG.MOTOR) comoAlumnoDe(st.per); else document.addEventListener('sg:motor', function(){ comoAlumnoDe(st.per); });
  } else cargarYArrancar();   // (el dato fresco no puede mover la diapositiva de sitio: se arranca una vez)
})();

// (26-sep · huella nueva: el CDN se quedó con la anterior bajo la huella de 7ade0c8)
