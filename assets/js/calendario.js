// STARGATE — calendario compartido (foro dinámico + Nave del Recluta)
// Semana en curso desde la fecha de la semana 1 del PER, vista PUA (fusión por tema)
// y semanas de desbloqueo (los umbrales se definen sobre las 15 semanas REGULAR).
window.SGCAL = (function(){
  /**
   * 🔴 29-sep · LA SEMANA DEL REPASO, EN LA ÚLTIMA SESIÓN DEL PUA. Norberto: «PUA, la última sesión». La vista de 8 semanas
   * agrupa por tema, y la semana sin tema (la 15: el reto de 90 minutos, su hito y su mensaje) se caía entera. Ahora se suma a
   * la del último tema, con su versión PUA (`pua` en el CRONO): sin el vídeo del examen y con «La batalla final».
   */
  /**
   * 🔴 21-dic · Y ENCIMA, LO DE LA PROGRAMACIÓN DEL PUA (`pua_sem` de la primera semana de cada tema, _site_data.py →
   * _PUA_SEMANAS): los retos de cada semana, el hito, las clases, las insignias y el mensaje del foro. Norberto: «ahí debe
   * salir exactamente lo que vamos a hacer». El espejo en Python es `_semanas_pua` de _build_site.py.
   */
  function semanasPua(SEM){return semanasPuaPorTema(SEM).map(function(o){
    var ps=null;SEM.forEach(function(s){if(!ps&&s.tema_n===o.tema_n&&s.pua_sem)ps=s.pua_sem;});
    return ps?Object.assign({},o,ps):o;});}
  function semanasPuaPorTema(SEM){var porTema={},ultimo=0;SEM.forEach(function(s){if(s.tema_n>ultimo)ultimo=s.tema_n;});
    SEM.forEach(function(s){var t=s.tema_n;if(!t){if(!ultimo)return;t=ultimo;s=Object.assign({},s,s.pua||{});}(porTema[t]=porTema[t]||[]).push(s);});
    return Object.keys(porTema).sort(function(a,b){return a-b;}).map(function(t,i){var l=porTema[t];return {sem:i+1,tema:l[0].tema.replace(' (cont.)',''),sub:l.map(function(s){return s.sub;}).join(' · '),capitulo:l[0].capitulo,tema_n:Number(t),videos:[].concat.apply([],l.map(function(s){return s.videos;})),lanza:[].concat.apply([],l.map(function(s){return s.lanza;})),insignias:[].concat.apply([],l.map(function(s){return s.insignias;})),foro:l.map(function(s){return s.foro;}).join('\n\n— · —\n\n'),hito:l.map(function(s){return s.hito;}).join(' · '),consejo:l.map(function(s){return s.consejo;}).filter(Boolean).join(' '),clases:l.map(function(s){return s.clases;}).filter(Boolean).join(' · ')};});}
  function vista(tipo,SEM){return tipo==='PUA'?semanasPua(SEM):SEM;}
  // 13-sep · con las semanas congeladas del referente; la cuenta vive en motor/semanas.js (una para todos)
  function semanaActual(inicio,pausas){if(!inicio)return null;return window.SGSEMANAS.semanaDelCurso(inicio,pausas);}
  function desdeEfectiva(desde,tipo,total){desde=Number(desde)||0;if(!desde)return 0;return tipo==='PUA'?Math.max(1,Math.round(desde*total/15)):desde;}
  // datos del PER con caché local (la lentitud es el arranque en frío de Apps Script):
  // pinta al instante con lo cacheado y corrige después con lo fresco. cb(data, esCache) puede llegar 2 veces.
  /**
   * 🔴 12-sep · ESTO NO PASABA POR EL INTERRUPTOR DE MOTOR. Iba SIEMPRE al Apps Script, así que en un
   * grupo del motor nuevo la respuesta era «no existe» — y la sesión proyectable y el foro dinámico
   * no daban error: se quedaban con sus valores por defecto y enseñaban la SEMANA 1 estando en la
   * 14. Un docente habría proyectado la clase equivocada sin enterarse, que es el peor tipo de fallo.
   *
   * La caché se guarda con el motor en la clave: si no, al cambiar de motor se leería la foto del
   * otro y volvería el mismo error por otra puerta.
   */
  /**
   * 🔴 19-oct · `fresco` (opcional): lo que acaba de cambiar el docente, al momento. Sin él, el servidor da el tablero de hace
   * como mucho 5 min (GamificaPro, COSTES_POR_CLASE §9, P1). El laboratorio (sección 23) lo cazó: Rita abría el Arsenal antes de
   * tiempo, proyectaba la sesión enseguida y «Lo nuevo» no lo presentaba, porque le llegaba el tablero de antes de abrirlo.
   */
  function perData(API,per,cb,fresco){
    var F = window.SG && window.SG.FUENTE;
    var nuevo = F && F.nombre === 'firestore';
    var K='sgPerCache_'+(nuevo?'fs_':'')+per, hit=false;
    try{var c=JSON.parse(localStorage.getItem(K)||'null');
        if(c&&c.d&&(Date.now()-c.t)<43200e3){hit=true;cb(c.d,true);}}catch(e){}
    var pedir = nuevo
      ? F.tablero(per, !!fresco)
      : fetch(API+'?per='+encodeURIComponent(per),{redirect:'follow'}).then(function(r){return r.json();});
    pedir.then(function(d){
      if(d&&!d.error){try{localStorage.setItem(K,JSON.stringify({t:Date.now(),d:d}));}catch(e){}}
      cb(d,false);
    }).catch(function(){if(!hit)cb(null,false);});}
  return {semanasPua:semanasPua,vista:vista,semanaActual:semanaActual,desdeEfectiva:desdeEfectiva,perData:perData};
})();
