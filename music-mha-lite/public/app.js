import{BUILD_ID,BUILD_DATE}from"./build-info.mjs";
import{VERSION,driveLink,normalize,base,ext,fmt,palette,match,groups,order,related,lyrics,indexFiles,sha,cleanLabel,cleanTrack,cleanList,cleanCatalog,cleanSource,norm}from"./library.mjs";
import{account,acceptToken,clearToken,getToken,findRoot,findMaster,readMasterEnvelope,scanAccount,folderPlaylists,writeMaster,getDrive,driveMedia}from"./drive.mjs";
import{createArtworkCache,isArtwork}from"./artwork.mjs";
import{component,audioExtension,songStem,allocateStem,uniqueLinks,jsonBlob,zipStored,dirFile,freeStem}from"./downloads.mjs";
import{masterPlan,nextIndex,gains,PRELOAD_SECONDS,localDay,shuffleTail,inventorySignature,addedCollections}from"./coordination.mjs";
import{createSearchIndex}from"./search-index.mjs";
import{karaokeController}from"./karaoke-controller.mjs";
const $=id=>document.getElementById(id),main=$("main"),video=$("video");
let audio=$("audio"),standby=document.createElement("audio");standby.preload="auto";standby.hidden=true;document.body.append(standby);
const karaoke=karaokeController([audio,standby],message=>{toast(message);syncKaraoke()});
function karaokeVisible(){return !!current&&current.mediaType!=="video"&&!$("player").hidden&&!$("lyricPanel").hidden}
function syncKaraoke(){const b=$("karaoke");b.hidden=!karaokeVisible();if(b.hidden)karaoke.disable();b.setAttribute("aria-pressed",String(karaoke.enabled));b.classList.toggle("active",karaoke.enabled)}
$("karaoke").onclick=async()=>{try{await karaoke.toggle(karaokeVisible)}catch(e){toast(e.message)}syncKaraoke()};
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem("mha-"+k))??d}catch{return d}};
const prefs={wake:"playing",radio:true,shuffle:false,repeat:false,downloadMode:"offline",primary:false,claimPending:false,crossfade:"0",light:false,precache:false,precacheWifi:true,normalizeVolume:false,...read("prefs",{})};let sources=[],tracks=[],byId=new Map,lists=read("lists",[]).map(cleanList),fav=new Set(read("favorites",[])),cloudKey="",page="home",tab="all",group=null,q="",limit=80,current=null,queue=[],at=-1,run=0,playingVideo=false,urls=[],lyricData=null,lyricIdx=-1,wake=null,wakePending=false,installPrompt=null,scanning=null,lastPos=0,timer=null,sql=null,coverCache=new Map,observer=null;
const dbP=new Promise((ok,no)=>{let r=indexedDB.open("music-mha-lite",5);r.onupgradeneeded=()=>{for(let n of ["audio","lyrics","assets","catalog","sources","downloadSettings","downloadFiles","state","scanMeta","metadataFiles","palettes","historyCounts"])if(!r.result.objectStoreNames.contains(n))r.result.createObjectStore(n)};r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);r.onblocked=()=>no(Error("Almacenamiento ocupado. Cierra otras ventanas de Music Mha Lite."))});
async function db(store,mode,fn){let d=await dbP;return new Promise((ok,no)=>{let t=d.transaction(store,mode),r=fn(t.objectStore(store));t.oncomplete=()=>ok(r?.result);t.onerror=()=>no(t.error);t.onabort=()=>no(t.error)})}
const get=(s,k)=>db(s,"readonly",o=>o.get(k)),put=(s,k,v)=>db(s,"readwrite",o=>o.put(v,k)),all=s=>db(s,"readonly",o=>o.getAll()),del=(s,k)=>db(s,"readwrite",o=>o.delete(k));
let persistChain=Promise.resolve();
function persist(){let state=structuredClone({prefs,favorites:[...fav],lists,recent,plays});persistChain=persistChain.catch(()=>{}).then(()=>put("state","user",state)).catch(()=>toast("No se pudo guardar el estado. Verifica el espacio disponible."));}
async function restoreState(){let v=await get("state","user");if(v){Object.assign(prefs,v.prefs||{});lists=(v.lists||[]).map(cleanList);fav=new Set(v.favorites||[]);recent=v.recent||[];plays=v.plays||{}}else{persist();await persistChain;try{for(let k of ["mha-favorites","mha-lists","mha-drive-recent","mha-drive-plays"])localStorage.removeItem(k)}catch{}}let history=await get("state","history");if(history){recent=history.recent||recent;plays=history.plays||plays}const priorRecent=await get("state","historyRecent");if(Array.isArray(priorRecent))recent=priorRecent;const keys=await db("historyCounts","readonly",o=>o.getAllKeys()),counts=await all("historyCounts");for(let i=0;i<keys.length;i++)plays[keys[i]]=Math.max(Number(plays[keys[i]])||0,Number(counts[i])||0)}

function toast(t){$("toast").textContent=cleanLabel(t);clearTimeout(timer);timer=setTimeout(()=>$("toast").textContent="",4500)}
function el(tag,t,c){let e=document.createElement(tag);if(t!==undefined)e.textContent=t;if(c)e.className=c;return e}
function button(t,fn,c){let e=el("button",t,c);e.type="button";e.onclick=fn;return e}
function box(title,desc){let e=el("section",undefined,"box");e.append(el("h2",title));if(desc)e.append(el("p",desc,"muted"));return e}
function setStatus(s){$("scanStatus").textContent=cleanLabel(s)}
function showDialog(title,fn){$("dt").textContent=title;$("db").replaceChildren();fn($("db"));if(!$("dialog").open)$("dialog").showModal()}
function field(label,val,type="text"){let w=el("label",label,"field"),i=el("input");i.type=type;i.value=val||"";w.append(i);return[w,i]}
function dropdown(items,value,fn){let s=el("select");for(let[k,t]of items){let o=el("option",t);o.value=k;s.append(o)}s.value=value;s.onchange=()=>fn(s.value);return s}
let activeIds76=new Set,newest76=[],visibleTracks=[],searchIndex=null,groupCache=new Map;
const visible=()=>visibleTracks;
let catalogGeneration=0;
function indexedMatch(t,q){return match(t,q)}
function cachedGroups(ts,field){if(ts!==visibleTracks)return groups(ts,field);if(!groupCache.has(field))groupCache.set(field,groups(ts,field));return groupCache.get(field)}

let recent=read("drive-recent",[]),plays=read("drive-plays",{});if(!Array.isArray(recent))recent=[];if(!plays||typeof plays!=="object")plays={};
const sessionSeed=crypto.getRandomValues(new Uint32Array(1))[0];
const connected=()=>!prefs.localOnly&&navigator.onLine;
const browserFetch=window.fetch.bind(window);
window.fetch=(request,options)=>{const url=new URL(request.url||request,location.href);if(prefs.localOnly&&(url.origin!==location.origin||url.pathname.startsWith("/api/")))return Promise.reject(Error("Modo sin conexión"));return browserFetch(request,options)};
function sample(a,n,salt=0){let seed=sessionSeed^salt,out=[],used=new Set;while(out.length<Math.min(n,a.length)&&used.size<a.length){seed=(Math.imul(seed,1664525)+1013904223)>>>0;let i=Math.floor(seed/4294967296*a.length);while(used.has(i))i=(i+1)%a.length;used.add(i);out.push(a[i])}return out}
function localResults(ts){
 const ids=new Map(ts.map(t=>[t.id,t])),key=norm(q.trim());
 main.append(el("h2","Canciones"));showTracks(ts===visibleTracks&&searchIndex?searchIndex.query(q):ts.filter(t=>indexedMatch(t,q)));
 const ls=lists.filter(p=>norm(p.name).includes(key)).map(p=>({...p,tracks:p.ids.map(id=>ids.get(id)).filter(Boolean)})).filter(p=>p.tracks.length);
 for(const [title,items] of [["Listas",ls],["Artistas",cachedGroups(ts,"artist").filter(g=>norm(g.name).includes(key))],["Álbumes",cachedGroups(ts,"album").filter(g=>norm(g.name).includes(key))]])if(items.length){main.append(el("h2",title));groupGrid(items)}
}
const profile=()=>({recent,plays,favorites:[...fav],seed:sessionSeed});
function rememberTrack(t){recent=[t.id,...recent.filter(id=>id!==t.id)].slice(0,250);plays[t.id]=(Number(plays[t.id])||0)+1;void put("state","historyRecent",recent).catch(()=>{});void put("historyCounts",t.id,plays[t.id]).catch(()=>{})}
function syncQueue(){let ids=activeIds76;queue=queue.filter(t=>ids.has(t.id)).map(t=>byId.get(t.id));if(current&&ids.has(current.id))current=byId.get(current.id);if(current&&!ids.has(current.id)){clearPrepared();++run;audio.pause();video.pause();audio.removeAttribute("src");video.removeAttribute("src");audio.load();video.load();revoke();current=null;at=-1;$("player").hidden=true;$("mini").hidden=true;syncWake()}else if(current){at=queue.findIndex(x=>x.id===current.id);if(prepared&&!queue.some(t=>t.id===prepared.id))clearPrepared();extend();drawQueue()}}
const assetKey=(sid,f)=>sid+":"+f.id;
const artworkKey=(sid,f)=>assetKey(sid,f)+(f.modifiedTime?":"+f.modifiedTime:"");
let downloadDir=null,downloadJob=null,batchScanning=false,batchStop=false,sourceFilter="all";
async function fileFromFolder(key){try{let rec=await get("downloadFiles",key);return rec?.handle?await rec.handle.getFile():null}catch{return null}}
async function chooseDirectory(){if(typeof window.showDirectoryPicker!=="function"){toast("Este navegador no permite elegir carpeta. Usa Descargas del navegador (ZIP).");return false}try{let h=await window.showDirectoryPicker({id:"music-mha",mode:"readwrite"});await put("downloadSettings","folder",h);downloadDir=h;prefs.downloadMode="folder";persist();render();return true}catch(e){if(e.name!=="AbortError")toast("No se pudo seleccionar carpeta: "+e.message);return false}}
async function authorizeFolder(){if(!downloadDir)return false;try{if(await downloadDir.queryPermission({mode:"readwrite"})==="granted")return true;return await downloadDir.requestPermission({mode:"readwrite"})==="granted"}catch{return false}}
function downloadSettings(){let b=box("Descargas","Elige dónde guardar audio, portadas, letras y videos disponibles.");b.classList.add("settings-download");
 let choices=[["offline","Dentro de Music Mha · sin conexión"],["folder","Carpeta seleccionada del dispositivo"],["browser","Descargas del navegador · ZIP"]];
 let select=dropdown(choices,prefs.downloadMode||"offline",async v=>{if(v==="folder"){if(await chooseDirectory())return;select.value=prefs.downloadMode||"offline";return}prefs.downloadMode=v;persist();render()});
 b.append(select,el("small",prefs.downloadMode==="folder"?"Carpeta: "+(downloadDir?.name||"Sin seleccionar"):prefs.downloadMode==="browser"?"Los ZIP se guardan donde indique tu navegador.":"Almacenamiento de la aplicación; reproduce sin Internet."));
 if(typeof window.showDirectoryPicker==="function")b.append(button("Elegir o cambiar carpeta",chooseDirectory));else b.append(el("small","Este navegador no permite seleccionar una carpeta desde la PWA. Usa Descargas del navegador o almacenamiento interno.","muted"));
 b.append(button("Ver espacio de la aplicación",async()=>{try{let v=await navigator.storage.estimate();toast(Math.round(v.usage/1048576)+" MB usados · "+Math.round(v.quota/1048576)+" MB de cuota")}catch{toast("No disponible")}}),button("Solicitar almacenamiento persistente",async()=>{toast(await navigator.storage?.persist?.()?"Almacenamiento persistente concedido":"El navegador no concedió persistencia")}));
 return b}
function jobStatus(msg,done,total){let p=$("downloadStatus");p.hidden=false;$("downloadMessage").textContent=msg;$("downloadProgress").max=Math.max(1,total||1);$("downloadProgress").value=done||0;$("cancelDownload").hidden=!downloadJob}
function browserSave(blob,name){let url=URL.createObjectURL(blob),a=el("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000)}

const artwork=createArtworkCache({read:k=>get("assets",k),write:(k,b)=>put("assets",k,b),download:f=>getDrive(f,cloudKey),limit:4});
async function asset(t,f){if(!f||t.source!=="drive")throw Error("Archivo no asociado a Drive");let key=assetKey(t.sourceId,f);if(isArtwork(f)){let versioned=artworkKey(t.sourceId,f);if(!connected()&&versioned!==key){let cached=await get("assets",versioned)||await get("assets",key);if(cached)return cached}return artwork(versioned,f)}let stored=await get("assets",key)||await fileFromFolder(key);return stored||getDrive(f,cloudKey)}
async function readSql(blob){if(!sql){let mod=await import("/vendor/sql-wasm.js");let init=mod.default||mod.initSqlJs||window.initSqlJs;if(typeof init!=="function")throw Error("No se pudo cargar SQLite");sql=await init({locateFile:()=>"/vendor/sql-wasm.wasm"})}let d=new sql.Database(new Uint8Array(await blob.arrayBuffer()));try{let rows=d.exec("SELECT data FROM library_snapshot WHERE id=1");let v=rows[0]?.values?.[0]?.[0];if(!v)throw Error("Respaldo SQLite vacío");return JSON.parse(typeof v==="string"?v:new TextDecoder().decode(v))}finally{d.close()}}
async function rebuild(){sources=(await all("sources")).map(cleanSource).filter(s=>s?.account===true&&s.rootName==="Music Mha - Respaldo"&&s.active!==false&&(prefs.primary===true||s.masterVerified===true));let catalogs=await Promise.all(sources.map(s=>get("catalog",s.id)));tracks=order(catalogs.flatMap(c=>(c?.tracks||[]).filter(t=>t.source==="drive").map(cleanTrack).filter(Boolean)));const keys=new Set((await Promise.all(["assets","downloadFiles"].map(k=>db(k,"readonly",o=>o.getAllKeys())))).flat());
for(const t of tracks){t.saved=keys.has(assetKey(t.sourceId,t.audio));t.localVideo=!!t.video&&keys.has(assetKey(t.sourceId,t.video));t.date76=Date.parse(t.audio.modifiedTime)||0}
byId=new Map(tracks.map(t=>[t.id,t]));visibleTracks=connected()?tracks:tracks.filter(t=>t.saved);activeIds76=new Set(visibleTracks.map(t=>t.id));newest76=[...visibleTracks].sort((x,y)=>y.date76-x.date76);searchIndex=null;groupCache.clear();syncQueue();render();
const generation=++catalogGeneration,snapshot=visibleTracks;
void createSearchIndex(snapshot).then(idx=>{if(generation===catalogGeneration){searchIndex=idx;if(q.trim())render()}}).catch(()=>{})
}
async function migrateClean(){if(await get("state","clean061")||read("clean-061",null)===1)return;let ss=await all("sources");for(let raw of ss){let s=cleanSource(raw);if(!s)continue;let c=await get("catalog",s.id);if(c)await put("catalog",s.id,cleanCatalog({...c,tracks:(c.tracks||[]).filter(t=>t.source==="drive")}));await put("sources",s.id,s)}lists=lists.map(cleanList);persist();for(let k of ["mha-tracks","mha-search-history","mha-recent-searches","mha-recommendations","mha-last-search"])try{localStorage.removeItem(k)}catch{};await put("state","clean061",true)}
async function saveCatalog(s,c){s=cleanSource(s);if(!s)throw Error("Fuente no válida");c=cleanCatalog(c);let old=await get("catalog",s.id),saved=new Map((old?.tracks||[]).filter(t=>t.saved).map(t=>[t.id,t]));for(let t of c.tracks)if(saved.has(t.id))t.saved=true;await put("catalog",s.id,c);await put("sources",s.id,s);for(let f of c.favorites||[])fav.add(f);lists=lists.filter(p=>p.sourceId!==s.id);lists.push(...(c.lists||[]));persist();await rebuild()}
function art(t){let d=el("span","♫","art");d.style.setProperty("--tile",palette(t.id).glow);if(!t.cover)return d;d._cover=t;observer?.observe(d);return d}
async function showCover(d,t){if(!t?.cover)return;let id=artworkKey(t.sourceId,t.cover);try{let u=coverCache.get(id);if(!u){let b=await asset(t,t.cover);if(!d.isConnected)return;u=coverCache.get(id);if(!u){u=URL.createObjectURL(b);if(coverCache.size>=180){let [k,v]=coverCache.entries().next().value;coverCache.delete(k);URL.revokeObjectURL(v)}coverCache.set(id,u)}}else{coverCache.delete(id);coverCache.set(id,u)}if(!d.isConnected)return;let img=el("img");img.alt="";img.decoding="async";img.onerror=()=>{if(img.isConnected){img.remove();d.textContent="♫"}};img.src=u;d.replaceChildren(img)}catch{}}
observer=new IntersectionObserver(entries=>{for(let e of entries)if(e.isIntersecting){observer.unobserve(e.target);showCover(e.target,e.target._cover)}},{rootMargin:"100px"});
function coverTile(t,label,sub,fn){let b=button("",fn,"tile");b.append(art(t),el("strong",label),el("small",sub||""));return b}
function row(t,ts){let d=el("div",undefined,"track"),info=button("",()=>play(t,ts),"info");info.append(el("b",t.title),el("small",[t.artist,t.album].filter(Boolean).join(" · ")));let artwork=art(t);artwork.onclick=()=>play(t,ts);artwork.style.cursor="pointer";let down=button(t.saved?"✓":"↓",()=>saveTrack(t),"track-download");down.setAttribute("aria-label","Descargar "+t.title);down.title="Descargar canción";let more=button("⋯",()=>menu(t));more.setAttribute("aria-label","Más opciones");d.append(artwork,info,down,button(fav.has(t.id)?"♥":"♡",()=>{toggleFav(t);render()}),more);return d}
function shelf(title,ts,clip=false){if(!ts.length)return;main.append(el("h2",title));let d=el("div",undefined,"shelf");for(let t of ts.slice(0,36))d.append(coverTile(t,t.title,t.artist,()=>play(t,ts,false,clip)));main.append(d)}
function groupGrid(gs){let d=el("div",undefined,"grid");if(gs[0]?.tracks&&gs[0].id===gs[0].name)d.classList.add("artist-grid");for(let g of gs.slice(0,limit)){let t=g.tracks[0]||{id:g.id};if(g.cover)t={...t,cover:g.cover,sourceId:g.sourceId||t.sourceId,source:"drive"};d.append(coverTile(t,g.name,g.tracks.length+" canciones",()=>{group=g;limit=80;render()}))}main.append(d);if(gs.length>limit)main.append(button("Ver más",()=>{limit+=80;render()}));if(!gs.length)main.append(el("p","No hay elementos.","empty"))}
function showTracks(ts){if(!ts.length){main.append(el("p","No hay canciones disponibles.","empty"));return}let d=el("div");for(let t of ts.slice(0,limit))d.append(row(t,ts));main.append(d);if(ts.length>limit)main.append(button("Ver más · "+Math.min(limit,ts.length)+"/"+ts.length,()=>{limit+=80;render()}))}
function go(p){page=p;group=null;q="";$("q").value="";limit=80;render();window.scrollTo(0,0)}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>go(b.dataset.page));
$("search").onsubmit=e=>{e.preventDefault();q=$("q").value;page="explore";group=null;limit=80;render()};$("q").oninput=e=>{q=e.target.value;group=null;limit=80;if(q.trim()&&page!=="library")page="explore";if(page==="explore"||page==="library"){clearTimeout(searchDelay);searchDelay=setTimeout(render,150)}};
let searchDelay;function render(){clearTimeout(searchDelay);document.body.classList.toggle("light-ui",!!prefs.light);if(observer)observer.disconnect();main.replaceChildren();document.body.dataset.page=page;document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("active",b.dataset.page===page));let ts=visible();if(!group&&page==="library"&&sourceFilter!=="all")ts=ts.filter(t=>t.sourceId===sourceFilter);if(group){let activeIds=new Set(ts.map(x=>x.id)),data=group.tracks.map(x=>byId.get(x.id)).filter(x=>x&&activeIds.has(x.id));main.append(button("‹ Volver",()=>{group=null;render()},"back-button"));let hero=el("section",undefined,"collection-hero"),first=data[0];if(first){let t=group.cover?{...first,cover:group.cover,sourceId:group.sourceId||first.sourceId}:first;hero.append(art(t))}let details=el("div");details.append(el("small","COLECCIÓN"),el("h1",group.name),el("p",data.length+" canciones · "+data.filter(t=>t.saved).length+" descargadas","muted"));hero.append(details);main.append(hero);let r=el("div",undefined,"row collection-actions");r.append(button("▶ Reproducir",()=>data[0]&&play(data[0],data),"primary"),button("↓ Descargar todo",()=>saveGroup(data,group.name,group)),button("＋ Lista",()=>newList(data)),button("Exportar JSON",()=>exportList(group.name,data,"json")),button("Exportar CSV",()=>exportList(group.name,data,"csv")));main.append(r);showTracks(data);return}
 if(page==="home"){if(!ts.length&&!connected()){main.append(box("Sin descargas","Guarda música dentro de Lite o en la carpeta seleccionada para escucharla sin conexión."));return}if(!ts.length){let b=box("Vincula tu música","Vincula tu cuenta con un PIN. Se leerá exclusivamente la carpeta Music Mha - Respaldo de tu Drive.");b.append(button("Vincular Drive",()=>go("settings"),"primary"));main.append(b)}else{let active={get:id=>activeIds76.has(id)?byId.get(id):undefined},last=current||recent.map(id=>active.get(id)).find(Boolean);let gs=lists.map(p=>({...p,tracks:p.ids.map(id=>active.get(id)).filter(Boolean)})).filter(p=>p.tracks.length);if(gs.length){main.append(el("h2","Tus listas"));groupGrid(sample(gs,12,7))}shelf("Para ti",sample(ts,24,1));main.append(el("h2","Artistas"));groupGrid(sample(cachedGroups(ts,"artist"),12,2));shelf("Escuchadas recientemente",recent.map(id=>active.get(id)).filter(Boolean));shelf("Favoritos",ts.filter(t=>fav.has(t.id)));main.append(el("h2","Álbumes"));groupGrid(sample(cachedGroups(ts,"album"),18,3))}}
 if((page==="library"||page==="explore")&&q.trim()&&!group){localResults(ts);return}
 if(page==="explore"&&!connected()){main.append(el("h1","Explorar sin conexión"));shelf("Redescubre tu música",sample(ts,32,5));shelf("Videoclips",sample(ts.filter(t=>t.localVideo||t.mediaType==="video"),20,6),true);for(const [title,key] of [["Artistas","artist"],["Álbumes","album"]]){main.append(el("h2",title));groupGrid(sample(cachedGroups(ts,key),18,title.length))}return}
 if(page==="explore"){main.append(el("h1",q?"Resultados en tu Drive":"Buscar en tu Drive"));let chips=el("div",undefined,"chips");for(let s of sources.filter(s=>s.active)){chips.append(button(s.name,()=>{group={name:s.name,tracks:ts.filter(t=>t.sourceId===s.id)};render()}))}main.append(chips);if(q)showTracks(q.trim()?ts.filter(t=>indexedMatch(t,q)):ts);else{main.append(el("h2","Artistas"));groupGrid(cachedGroups(ts,"artist"));main.append(el("h2","Álbumes"));groupGrid(cachedGroups(ts,"album"))}}
 if(page==="library"){main.append(el("h1","Biblioteca"),el("p",ts.length+" canciones · "+sources.filter(s=>s.active).length+" bibliotecas activas","muted library-count"));let r=el("div",undefined,"row");r.append(button(accountConnected||sources.length?(prefs.primary?"Actualizar JSON":"Leer JSON maestro"):"Vincular cuenta",()=>accountConnected||sources.length?syncAccount(true):pairDialog(),"primary"),button("＋ Nueva lista",()=>newList([])));main.append(r);if(sources.filter(s=>s.active).length>1){let f=dropdown([["all","Todas las bibliotecas"],...sources.filter(s=>s.active).map(s=>[s.id,s.name])],sourceFilter,v=>{sourceFilter=v;limit=80;render()});main.append(f)}let chips=el("div",undefined,"chips");for(let[k,t]of [["all","Canciones"],["lists","Listas"],["artist","Artistas"],["album","Álbumes"],["fav","Favoritos"],["offline","Descargas"]])chips.append(button(t,()=>{tab=k;limit=80;render()},tab===k?"active":""));main.append(chips);let a=q.trim()?ts.filter(t=>indexedMatch(t,q)):ts;if(tab==="all"||tab==="offline")a=a===visibleTracks?newest76:[...a].sort((x,y)=>y.date76-x.date76);if(tab==="album"||tab==="artist")groupGrid(cachedGroups(a,tab));else if(tab==="lists")groupGrid(lists.map(p=>({...p,tracks:p.ids.map(id=>byId.get(id)).filter(t=>t&&ts.includes(t))})).filter(p=>match({title:p.name},q)));else showTracks(a.filter(t=>tab==="fav"?fav.has(t.id):tab==="offline"?t.saved:true))}
 if(page==="settings"){main.append(el("h1","Ajustes"));let net=box("Conectividad","Usar solo las descargas de este dispositivo.");net.append(button(prefs.localOnly?"Modo sin conexión · Activado":"Modo sin conexión · Desactivado",async()=>{prefs.localOnly=!prefs.localOnly;persist();await persistChain;location.reload()},"primary"));main.append(net);let summary=box("Cuenta de Google Drive","Vinculación por PIN · carpeta Music Mha - Respaldo · índice master.json");summary.classList.add("source-summary");
 let src=sources[0];summary.append(el("p",accountConnected?"Cuenta vinculada":src?"Biblioteca local · reconecta si Google solicita autorización":"Sin cuenta vinculada","muted"));
 if(src)summary.append(el("p",tracks.length+" canciones · "+(src.status||"Índice disponible"),"muted"),el("small",src.updatedAt?"JSON: "+new Date(src.updatedAt).toLocaleString("es-MX"):""));
 let actions=el("div",undefined,"row");actions.append(button(accountConnected||src?"Volver a vincular":"Generar PIN",()=>pairDialog(),"primary"));
 if(src||accountConnected)actions.append(button(prefs.primary?"Actualizar JSON":"Leer JSON maestro",()=>syncAccount(true)),button("Desvincular",()=>unlinkAccount()));
 summary.append(actions,el("small",prefs.primary?"Solo este dispositivo puede generar el JSON maestro.":"Este dispositivo solo lee el JSON maestro; nunca escanea la biblioteca."));main.append(summary);
 let deviceBox=box("Tipo de dispositivo",prefs.primary?"Principal · genera y actualiza el JSON maestro.":"Secundario · utiliza el JSON generado por el teléfono principal.");
 deviceBox.append(button(prefs.primary?"Usar como secundario":"Hacer principal este dispositivo",async()=>{if(scanning){toast("Cancela la sincronización antes de cambiar de modo");return}if(!prefs.primary&&!confirm("¿Designar este teléfono como principal? Si ya existe otro, se sustituirá al publicar el JSON."))return;prefs.primary=!prefs.primary;prefs.claimPending=prefs.primary;persist();await rebuild();if(accountConnected)await syncAccount(true)},"primary"));main.append(deviceBox);
 main.append(downloadSettings());let resumeBox=box("Descargas interrumpidas","Continúa una descarga local pendiente sin repetir los archivos válidos.");resumeBox.append(button("Reanudar descarga",async()=>{let j=await get("state","downloadPending");if(!j?.ids?.length){toast("Sin descargas pendientes");return}if(j.mode!==prefs.downloadMode){toast("Selecciona primero el mismo modo de descarga");return}await downloadTracks(j.ids.map(id=>byId.get(id)).filter(Boolean),j.name,null)}));main.append(resumeBox);
 let perf=box("Rendimiento y portadas","La biblioteca se conserva en este dispositivo. La consulta automática se realiza una vez al día.");perf.append(button(prefs.light?"Interfaz ligera activada":"Activar interfaz ligera",()=>{prefs.light=!prefs.light;persist();render()}),button(prefs.precache?"Precarga de portadas activada":"Guardar portadas en segundo plano",()=>{prefs.precache=!prefs.precache;persist();render();void warmArtwork()}),button(prefs.precacheWifi?"Precarga solo Wi-Fi":"Permitir otras redes para portadas",()=>{prefs.precacheWifi=!prefs.precacheWifi;persist();render();void warmArtwork()}));main.append(perf);

 let d=box("Pantalla","Evita que se apague automáticamente sin cambiar el brillo.");d.append(dropdown([["off","Desactivada"],["playing","Durante la reproducción"],["always","Siempre con la aplicación abierta"],["lyrics","Solo al ver letras"]],prefs.wake,x=>{prefs.wake=x;persist();syncWake()}));if(!navigator.wakeLock)d.append(el("p","El navegador no admite bloqueo de pantalla.","muted"));main.append(d);
 let p=box("Reproducción continua","Las sugerencias se generan solo con canciones de tu biblioteca de Drive: artista, álbum, género, favoritos e historial de escucha.");p.append(button(prefs.radio?"Radio activada · Desactivar":"Radio desactivada · Activar",()=>{clearPrepared();prefs.radio=!prefs.radio;persist();if(prefs.radio)extend();render()}));p.append(button(prefs.normalizeVolume?"Normalización de volumen · Activada":"Normalización de volumen · Desactivada",async()=>{let next=!prefs.normalizeVolume;try{await karaoke.setNormalization(next);prefs.normalizeVolume=next;persist();render()}catch(e){toast(e.message)}}));main.append(p);let trans=box("Transición entre canciones","La siguiente canción se precarga durante los últimos 20 segundos. La mezcla es opcional.");trans.append(dropdown([["0","Sin traslape"],["3","3 segundos"],["5","5 segundos"],["8","8 segundos"],["10","10 segundos"]],String(prefs.crossfade),x=>{clearPrepared();prefs.crossfade=x;persist()}));main.append(trans);main.append(button("Instalar aplicación",install),el("small","Music MHA Lite "+VERSION+" · "+BUILD_ID.slice(0,10)+(BUILD_DATE?" · "+BUILD_DATE.slice(0,10):"")));}
}


let accountConnected=false,pairing=null,artWarming=false;
async function warmArtwork(){if(artWarming||!prefs.precache||!connected())return;
 const conn=navigator.connection;if(prefs.precacheWifi&&conn?.type!=="wifi")return;
 artWarming=true;try{let seen=new Set;for(let t of visible()){if(!prefs.precache||!connected()||document.hidden||current&&!media().paused||downloadJob||scanning)break;for(let f of [t.cover,t.albumCover,t.artistCover]){if(!f||seen.has(f.id))continue;seen.add(f.id);try{await artwork(artworkKey(t.sourceId,f),f)}catch{}}await new Promise(ok=>setTimeout(ok,60))}}finally{artWarming=false}}

async function masterDeviceId(){let id=await get("state","device");if(!id){try{id=localStorage.getItem("mha-master-device")}catch{};id=id||crypto.randomUUID();await put("state","device",id)}return id}
async function disableOldAccounts(except=""){
 for(let raw of await all("sources")){let s=cleanSource(raw);if(s?.account&&s.id!==except&&s.active!==false){s.active=false;await put("sources",s.id,s)}}
}
async function unlinkAccount(){
 if(!confirm("¿Desvincular la cuenta de este dispositivo? No se borrará nada de Drive ni los archivos descargados."))return;
 pairing?.abort();scanning?.abort();
 try{await account("logout")}catch(e){toast("No se pudo cerrar la sesión. Inténtalo de nuevo.");return}
 clearToken();accountConnected=false;prefs.primary=false;prefs.claimPending=false;persist();await disableOldAccounts();await rebuild();setStatus("Cuenta desvinculada");
}
function pairDialog(){
 if(scanning){toast("Cancela el escaneo antes de vincular otra cuenta");return}
 pairing?.abort();let ctrl=new AbortController;pairing=ctrl;let msg,code;
 showDialog("Vincular Google Drive",d=>{
  d.append(el("p","Genera un PIN. En otro navegador abre la página de vinculación, introduce el código y autoriza el acceso a Drive.","muted"));
  code=el("h1","Generando PIN…");code.style.textAlign="center";code.style.letterSpacing=".16em";d.append(code);
  let link=el("a","Abrir página de vinculación");link.href=location.origin+"/vincular.html";link.target="_blank";link.rel="noopener noreferrer";d.append(link,el("small","También puedes introducir el PIN en playdrive-sync.vercel.app/playdrive."));
  msg=el("p","Conectando…","form-status");d.append(msg,button("Cancelar",()=>{ctrl.abort();$("dialog").close()}))
 });
 (async()=>{
  try{let device=crypto.randomUUID();let pair=await account("start",{device_id:device},ctrl.signal);if(!/^\d{6}$/.test(pair.pin)||typeof pair.pair_token!=="string")throw Error("El servicio no generó un PIN válido");
   code.textContent=pair.pin;msg.textContent="Introduce el PIN en la página y autoriza Google. Válido durante 10 minutos.";let until=Date.now()+Math.min(600,Number(pair.expires_in)||600)*1000;
   while(Date.now()<until&&!ctrl.signal.aborted){
    await new Promise(r=>setTimeout(r,2500));if(ctrl.signal.aborted)return;
    let result=await account("status",{pin:pair.pin,device_id:device,pair_token:pair.pair_token},ctrl.signal);
    if(result.status==="authorized"){
     clearToken();acceptToken(result);accountConnected=true;await disableOldAccounts();await rebuild();$("dialog").close();toast("Cuenta vinculada");await syncAccount(false);return
    }
    if(result.status==="error"||result.status==="expired")throw Error(result.message||"El PIN expiró")
   }if(!ctrl.signal.aborted)throw Error("PIN expirado. Genera uno nuevo.");
  }catch(e){if(!ctrl.signal.aborted)msg.textContent=e.message||"No se pudo vincular";}
  finally{if(pairing===ctrl)pairing=null}
 })();
}
async function syncAccount(force=false){if(!connected()){toast("Modo sin conexión");return}
 if(scanning){if(force)toast("Ya hay un escaneo en curso");return}
 const local=sources[0];if(!force&&local?.masterVerified){let stamp=await get("scanMeta",local.id);if(stamp?.day===localDay()){accountConnected=true;setStatus("Biblioteca guardada · actualizada hoy");return}}
 let ctrl=new AbortController;scanning=ctrl;$("cancelScan").hidden=false;let elapsed=0,stage="Conectando con Google Drive…",heartbeat=setInterval(()=>{elapsed++;setStatus(stage+" · "+elapsed+" s")},1000),progress=s=>{stage=s;setStatus(stage+" · "+elapsed+" s")};let src;
 try{
  await getToken();accountConnected=true;progress("Buscando la carpeta Music Mha - Respaldo…");let root=await findRoot(ctrl.signal);let id="oauth-"+root.id;
  await disableOldAccounts(id);src=cleanSource({id,kind:"drive",account:true,rootId:root.id,rootName:"Music Mha - Respaldo",active:true,status:"Buscando master.json"});let previous=await get("sources",id);if(previous?.updatedAt)src.updatedAt=previous.updatedAt;if(previous?.masterVerified)src.masterVerified=true;
  await put("sources",id,src);if(!previous)await rebuild();
  let device=await masterDeviceId(),master=await findMaster(root.id,ctrl.signal),envelope=null;
  let stamp=await get("scanMeta",id),priorCatalog=previous?.masterVerified?await get("catalog",id):null,unchanged=!!(master&&stamp?.masterId===master.id&&stamp?.modified===master.modifiedTime&&master.modifiedTime&&priorCatalog);
  if(master){if(unchanged){envelope={catalog:priorCatalog,owner:stamp.owner,updatedAt:previous.updatedAt};progress("JSON sin cambios")}else{progress("Leyendo JSON maestro…");envelope=await readMasterEnvelope(master,root.id,id,ctrl.signal)}}
  let action=masterPlan({primary:prefs.primary===true,claim:prefs.claimPending===true,device,owner:envelope?.owner,hasMaster:!!envelope,force:force||prefs.primary===true});
  if(envelope?.owner&&envelope.owner!==device&&!prefs.claimPending&&prefs.primary){prefs.primary=false;persist()}
  if(envelope){src.masterVerified=true;src.updatedAt=envelope.updatedAt||master.modifiedTime;src.status=envelope.catalog.tracks.length+" canciones · JSON maestro";if(!unchanged)await saveCatalog(src,envelope.catalog);else await put("sources",id,src)}
  if(action==="wait"){src.status="Esperando el JSON del teléfono principal";await put("sources",src.id,src);await rebuild();setStatus(src.status);toast(src.status);return}
  if(action==="read"){await put("scanMeta",id,{...stamp,day:localDay(),masterId:master?.id,modified:master?.modifiedTime,owner:envelope?.owner});setStatus(src.status);return}
  progress("Teléfono principal · escaneando respaldo…");
  let r=await scanAccount(root,progress,ctrl.signal);
  progress("Relacionando audio, portada, letra, video y playlists…");
  let signature=await inventorySignature(r.files,r.folders,sha);
  if(stamp?.inventory===signature&&unchanged&&!prefs.claimPending){await put("scanMeta",id,{...stamp,day:localDay()});setStatus("Sin archivos nuevos · JSON conservado");return}
  let delta=unchanged&&!prefs.claimPending?addedCollections(stamp?.files,r.files,r.folders):null;
  const scanFiles=delta?delta.files:r.files,scanFolders=delta?delta.folders:r.folders;
  if(delta)progress("Indexando únicamente "+delta.folders.filter(f=>!f.path.includes("/")).length+" colecciones nuevas…");
  let c=await indexFiles(src,scanFiles,"mha",async f=>{if(ctrl.signal.aborted)throw new DOMException("Cancelado","AbortError");let k=id+":"+f.id+":"+f.modifiedTime+":"+f.size;let b=f.modifiedTime&&await get("metadataFiles",k);if(b)return b;b=await getDrive(f,"",ctrl.signal);if(f.modifiedTime)try{await put("metadataFiles",k,b)}catch{}return b},readSql,progress);
  c=folderPlaylists(c,scanFolders,scanFiles,src.id);
  if(delta&&priorCatalog)c=cleanCatalog({tracks:[...priorCatalog.tracks,...c.tracks],lists:[...priorCatalog.lists,...c.lists],favorites:[...new Set([...priorCatalog.favorites,...c.favorites])]});
  if(ctrl.signal.aborted)throw new DOMException("Cancelado","AbortError");
  let prior=await get("catalog",src.id);
  if(!c.tracks.length&&(envelope?.catalog.tracks.length||prior?.tracks?.length))throw Error("El escaneo resultó vacío; se conservó el catálogo anterior");
  // Publish the shared catalog before reporting a successful update.
  progress("Publicando JSON maestro…");let latest=await findMaster(root.id,ctrl.signal);
  if((master?.id||null)!==(latest?.id||null)||(master?.modifiedTime||"")!==(latest?.modifiedTime||""))throw Error("El JSON cambió en otro dispositivo. Intenta actualizar de nuevo.");
  let saved=await writeMaster(root.id,id,c,master,ctrl.signal,device);
  src.masterVerified=true;src.updatedAt=saved.updatedAt;src.status=c.tracks.length+" canciones · JSON maestro publicado";prefs.claimPending=false;persist();await saveCatalog(src,c);let published=await findMaster(root.id,ctrl.signal);await put("scanMeta",id,{day:localDay(),masterId:published?.id,modified:published?.modifiedTime,owner:device,inventory:signature,files:r.files.map(f=>[f.id,f.path,f.modifiedTime||"",f.size||0])});setStatus(src.status);toast(src.status);
 }catch(e){if(e.status===401){accountConnected=false;clearToken()}let message=ctrl.signal.aborted?"Escaneo cancelado · se conservó el catálogo anterior":(e.message||"Error de Drive");
  if(src){let old=await get("sources",src.id);if(old)await put("sources",src.id,{...old,status:message});await rebuild()}else render();setStatus(message);toast(message);
 }finally{clearInterval(heartbeat);scanning=null;$("cancelScan").hidden=true}
}
$("cancelScan").onclick=()=>{batchStop=true;scanning?.abort()};




function toggleFav(t){if(fav.has(t.id))fav.delete(t.id);else fav.add(t.id);persist();buttons()}
function exportList(name,ts,format){const esc=v=>'"'+String(v||"").replaceAll('"','""')+'"';let content=format==="json"?JSON.stringify({name,tracks:ts},null,2):"id,titulo,artista,album\r\n"+ts.map(t=>[t.id,t.title,t.artist,t.album].map(esc).join(",")).join("\r\n");let u=URL.createObjectURL(new Blob([content],{type:format==="json"?"application/json":"text/csv"})),a=document.createElement("a");a.href=u;a.download=component(name)+"."+format;a.click();setTimeout(()=>URL.revokeObjectURL(u),30000)}
function newList(ts){showDialog("Nueva lista",d=>{let[w,i]=field("Nombre","");d.append(w,button("Crear",()=>{if(!i.value.trim())return;lists.push({id:crypto.randomUUID(),name:cleanLabel(i.value.trim(),"Lista"),ids:ts.map(t=>t.id)});persist();$("dialog").close();render()},"primary"))})}
function addList(t){showDialog("Añadir a lista",d=>{for(let p of lists)d.append(button(p.name,()=>{if(!p.ids.includes(t.id))p.ids.push(t.id);persist();$("dialog").close();toast("Añadida a lista")}));d.append(button("Nueva lista",()=>newList([t])))})}
function menu(t){showDialog(t.title,d=>{d.append(button("Añadir a lista",()=>addList(t)),button("Descargar canción",()=>{$("dialog").close();saveTrack(t)}));if(t.video&&(connected()||t.localVideo))d.append(button("Reproducir video",()=>{$("dialog").close();play(t,[t],false,true)}));d.append(el("small",cleanLabel(t.path)))})}
async function fetchDownload(t,f,signal){
 if(signal.aborted)throw Error("Cancelado");
 let key=assetKey(t.sourceId,f),b=await get("assets",key)||await fileFromFolder(key);
 if(b?.size&&(!Number(f.size)||b.size===Number(f.size)))return b;
 await getToken();try{return await getDrive(f,cloudKey,signal,512*1024*1024)}catch(e){if(e.status!==401||signal.aborted)throw e;await getToken(true);return getDrive(f,cloudKey,signal,512*1024*1024)}
}
async function markSaved(t){
 let localVideo=!!t.video&&!!(await db("assets","readonly",o=>o.getKey(assetKey(t.sourceId,t.video)))||await db("downloadFiles","readonly",o=>o.getKey(assetKey(t.sourceId,t.video))));
 for(let x of [t,byId.get(t.id),current])if(x?.id===t.id)Object.assign(x,{saved:true,localVideo});buttons()
}
function saveTrack(t){return downloadTracks([t],t.title,null)}
function saveGroup(ts,name="Colección",g=null){return downloadTracks(ts,name,g)}
async function downloadTracks(input,name,collection){
 if(downloadJob){toast("Ya hay una descarga en curso");return}
 let ts=[...new Map(input.filter(t=>t?.audio).map(t=>[t.id,t])).values()];if(!ts.length)return;
 let mode=prefs.downloadMode||"offline",root=null;
 if(mode==="folder"){if(!downloadDir||!await authorizeFolder()){toast("Selecciona o autoriza la carpeta en Ajustes");return}root=downloadDir}
 if(downloadJob){toast("Ya hay una descarga en curso");return}
 let ctrl=new AbortController;downloadJob=ctrl;let signal=ctrl.signal,n=0,failed=0,missing=0,totalBytes=0,entries=[],used=new Set,ordered=[],failureNames=[];
 jobStatus("Preparando "+ts.length+" canciones…",0,ts.length);
 if(mode!=="browser")await put("state","downloadPending",{ids:ts.map(t=>t.id),name,mode}).catch(()=>{});
 const ZIP_LIMIT=512*1024*1024,pendingIds=new Set(ts.map(t=>t.id));
 try{
  for(let t of ts){
   if(signal.aborted)break;
   let audioExt=audioExtension(t.audio),stem=null,refs={},priorMissing=missing;
   jobStatus((n+failed+1)+"/"+ts.length+" · "+t.title,n+failed,ts.length);
   try{
    const audio=await fetchDownload(t,t.audio,signal);if(!audio?.size)throw Error("Audio vacío");
    if(signal.aborted)throw Error("Cancelado");
    if(mode==="folder"){
     const old=await get("downloadFiles",assetKey(t.sourceId,t.audio));let existing=old?.root===root.name&&old.stem&&await fileFromFolder(assetKey(t.sourceId,t.audio));stem=existing?old.stem:await freeStem(root,songStem(t),audioExt,used)
    }else stem=allocateStem(t,used);
    let part=[{f:t.audio,blob:audio,name:stem+"."+audioExt,kind:"audio"}];
    for(let [kind,f,suffix] of [["cover",t.cover,".portada."],["lyrics",t.lyrics,".letra."],["video",t.video,".video."]]){
     if(!f)continue;try{let blob=await fetchDownload(t,f,signal);if(blob.size)part.push({f,blob,name:stem+suffix+audioExtension(f),kind})}catch(e){if(signal.aborted)throw e;missing++}
    }
    if(signal.aborted)throw Error("Cancelado");
    const bytes=part.reduce((s,p)=>s+p.blob.size,0);
    if(mode==="browser"&&totalBytes+bytes>ZIP_LIMIT){throw Object.assign(Error("El ZIP alcanzó 512 MB. Descarga una colección más pequeña o usa una carpeta."),{zipFull:true})}
    for(let p of part){
     if(signal.aborted)throw Error("Cancelado");refs[p.kind]=p.name;
     if(mode==="offline"){await put("assets",isArtwork(p.f)?artworkKey(t.sourceId,p.f):assetKey(t.sourceId,p.f),p.blob)}
     else if(mode==="folder"){let h=await dirFile(root,p.name,p.blob);await put("downloadFiles",assetKey(t.sourceId,p.f),{handle:h,stem,root:root.name})}
     else entries.push({name:p.name,blob:p.blob});
    }
    let info={id:t.id,title:t.title,artist:t.artist,album:t.album,trackNo:t.trackNo,duration:t.duration,genre:t.genre,...refs};
    if(mode==="folder")await dirFile(root,stem+".info.json",jsonBlob(info));
    if(mode==="browser"){entries.push({name:stem+".info.json",blob:jsonBlob(info)});totalBytes+=bytes}
    if(mode!=="browser")await markSaved(t);
    ordered.push(info);n++;if(missing===priorMissing)pendingIds.delete(t.id);if(mode!=="browser"&&(n%20===0||n===ts.length))await put("state","downloadPending",{ids:[...pendingIds],name,mode}).catch(()=>{});
   }catch(e){if(signal.aborted)break;failed++;failureNames.push(t.title+": "+e.message);if(e.zipFull){failed+=ts.length-n-failed;break}}
   jobStatus(n+" guardadas · "+failed+" fallidas",n+failed,ts.length)
  }
  if(n&&mode!=="offline"){
   let title=component(name,"Colección"),prefix=mode==="folder"?"Colecciones/"+title+"/":"";
   let extra=[{name:"coleccion.json",blob:jsonBlob({schema:1,collection:{title},tracks:ordered,missingAssets:missing,failures:failureNames})},{name:"lista.m3u8",blob:new Blob(["#EXTM3U\n"+ordered.map(x=>(mode==="folder"?"../../":"")+x.audio).join("\n")+"\n"],{type:"text/plain;charset=utf-8"})}];
   if(collection?.cover&&ordered.length){try{let t=ts.find(x=>x.sourceId===collection.sourceId)||ts[0],cover=await fetchDownload({...t,sourceId:collection.sourceId||t.sourceId},collection.cover,signal);extra.push({name:"portada."+audioExtension(collection.cover),blob:cover})}catch{}}
   if(mode==="folder"){if(!signal.aborted&&collection)for(let e of extra)await dirFile(root,prefix+e.name,e.blob)}
   else if(!signal.aborted){jobStatus("Preparando archivo ZIP · "+n+" canciones",n,ts.length);let zip=await zipStored([...entries,...extra],signal);if(!signal.aborted)browserSave(zip,title+".zip")}
  }
  let status=signal.aborted?"Descarga cancelada":mode==="browser"?"ZIP enviado al navegador":mode==="folder"?"Archivos guardados en "+root.name:"Descarga sin conexión completada";
  if(!n&&!signal.aborted)status="No se descargaron canciones";if(mode!=="browser"){if(!pendingIds.size)await del("state","downloadPending").catch(()=>{});else await put("state","downloadPending",{ids:[...pendingIds],name,mode}).catch(()=>{})}
  if(failed)status+=" · "+failed+" fallidas";if(missing)status+=" · "+missing+" archivos auxiliares no disponibles";
  if(signal.aborted&&mode==="browser")status+=" · ZIP no generado";
  else status+=" · "+n+"/"+ts.length;
  toast(status);jobStatus(status,n,ts.length);if(failureNames.length)console.warn("Music Mha descargas",failureNames);
 }catch(e){toast("Error de descarga: "+e.message);jobStatus("Error: "+e.message,n,ts.length)}
 finally{downloadJob=null;$("cancelDownload").hidden=true;await rebuild()}
}
$("cancelDownload").onclick=()=>downloadJob?.abort();

function revoke(){for(let u of urls)URL.revokeObjectURL(u);urls=[]}
function blobUrl(b){let u=URL.createObjectURL(b);urls.push(u);return u}
async function localMedia(t,f){let key=assetKey(t.sourceId,f),b=await get("assets",key)||await fileFromFolder(key);return b?.size&&(!Number(f.size)||b.size===Number(f.size))?b:null}
function playbackMessage(e,m){if(e?.name==="NotAllowedError")return "El navegador bloqueó el inicio. Pulsa reproducir.";if(!connected())return "Sin internet: guarda la canción para escuchar sin conexión.";return "No se pudo reproducir: "+(e?.message||m.error?.message||"Drive no entregó audio compatible")}
let playAbort=null,prepared=null,fadeTimer=null,restorePosition=0,lastCheckpoint=0;
let storedQueue=null,storedCount=-1;function checkpoint(force=false){if(!current||(!force&&Date.now()-lastCheckpoint<5000))return;lastCheckpoint=Date.now();let pos=media().currentTime||restorePosition||0;let song=current.id,ref=queue;
void db("state","readwrite",o=>{if(storedQueue!==ref||storedCount!==ref.length){o.put(ref.map(t=>t.id),"queue076");storedQueue=ref;storedCount=ref.length}return o.put({id:song,position:pos},"playback")}).catch(()=>{storedQueue=null})}
async function restorePlayback(){let cp=await get("state","playback");if(!cp||!byId.has(cp.id))return;let t=byId.get(cp.id);restorePosition=Number(cp.position)||0;await play(t,(cp.ids||await get("state","queue076")||[cp.id]).map(id=>byId.get(id)).filter(Boolean),true,false,true)}
document.addEventListener("visibilitychange",()=>{if(document.hidden)checkpoint(true);else void warmArtwork()});

function resetDeck(m){m.pause();m.removeAttribute("src");m.load();try{m.volume=1}catch{}}
function clearPrepared(){let p=prepared;prepared=null;if(fadeTimer){clearInterval(fadeTimer);fadeTimer=null}if(p){p.ctrl.abort();resetDeck(p.deck);if(p.url)URL.revokeObjectURL(p.url)}try{audio.volume=1}catch{}}
function validPrepared(p){return p&&p===prepared&&p.ticket===run&&queue.some(t=>t.id===p.id)&&!playingVideo&&current?.mediaType!=="video"}
function planNext(){extend();let i=nextIndex(at,queue.length,{...prefs,shuffle:false});return i>=0?queue[i]:null}
function upcoming(){return validPrepared(prepared)?queue.find(t=>t.id===prepared.id):planNext()}
async function prepareNext(){
 if(prepared||!current||playingVideo||current.mediaType==="video")return;
 let t=planNext();if(!t||t.mediaType==="video"||!t.audio)return;
 let p={id:t.id,ticket:run,deck:standby,ctrl:new AbortController,url:"",ready:false,starting:false,fading:false};prepared=p;let signal=p.ctrl.signal;
 try{let b=await localMedia(t,t.audio);
  if(!validPrepared(p)||signal.aborted)return;
  if(!b&&connected()){await getToken();if(!validPrepared(p)||signal.aborted)return;}
  if(!validPrepared(p)||signal.aborted)return;
  if(!b&&!connected())throw Error("Sin conexión");
  if(b){p.url=URL.createObjectURL(b);p.deck.src=p.url}else p.deck.src=driveMedia(t.audio);
  p.deck.preload="auto";p.deck.load();p.ready=true;
 }catch{if(prepared===p)clearPrepared()}
}
function advanceWithPrepared(){
 let p=prepared;if(!validPrepared(p)||!p.ready||!p.deck.getAttribute("src")||p.deck.error)return null;
 prepared=null;if(fadeTimer){clearInterval(fadeTimer);fadeTimer=null}p.ctrl.abort();return p;
}
function updateTransition(){
 let m=media();if(m!==audio||m.paused||m.ended||m.seeking||!Number.isFinite(m.duration)||m.duration<=0)return;
 let left=m.duration-m.currentTime;
 if(left<=PRELOAD_SECONDS&&!prepared)void prepareNext();
 let p=prepared,seconds=Math.max(0,Math.min(10,Number(prefs.crossfade)||0));
 if(!seconds||!validPrepared(p)||!p.ready||p.starting||p.fading||p.fadeRejected||left<=0||left>seconds||p.deck.readyState<2)return;
 try{p.deck.volume=0;if(p.deck.volume!==0){p.fadeRejected=true;p.deck.volume=1;return}}catch{return}
 p.starting=true;let initial=Math.max(0.15,left);
 p.deck.play().then(()=>{if(!validPrepared(p)||m!==audio||m.paused||m.ended){if(p===prepared)clearPrepared();return}
  p.fading=true;p.starting=false;
  fadeTimer=setInterval(()=>{if(!validPrepared(p)||m!==audio||m.paused&&!m.ended){clearPrepared();return}
   let progress=1-Math.max(0,m.duration-m.currentTime)/initial;let [out,inc]=gains(progress);
   try{m.volume=out;p.deck.volume=inc}catch{clearPrepared()}},50);
 }).catch(()=>{if(p===prepared){p.starting=false;p.fadeRejected=true;try{p.deck.volume=1}catch{}}});
}
async function setColor(t){let c=palette(t.id);document.documentElement.style.setProperty("--accent",c.accent);document.documentElement.style.setProperty("--glow",c.glow);if(t.cover){let k=artworkKey(t.sourceId,t.cover),prior=await get("palettes",k).catch(()=>null);if(current?.id!==t.id)return;if(prior){document.documentElement.style.setProperty("--accent",prior.accent);document.documentElement.style.setProperty("--glow",prior.glow);return}asset(t,t.cover).then(b=>{if(current?.id!==t.id)return;let u=URL.createObjectURL(b),im=new Image;im.onload=()=>{try{if(current?.id!==t.id)return;let c=document.createElement("canvas");c.width=c.height=12;let x=c.getContext("2d");x.drawImage(im,0,0,12,12);let data=x.getImageData(0,0,12,12).data,a=[0,0,0],n=0;for(let i=0;i<data.length;i+=4){if(Math.max(...data.slice(i,i+3))-Math.min(...data.slice(i,i+3))<25)continue;for(let j=0;j<3;j++)a[j]+=data[i+j];n++}if(n){let colors={accent:"rgb("+a.map(x=>Math.round(140+x/n*.43)).join(",")+")",glow:"rgb("+a.map(x=>Math.round(15+x/n*.32)).join(",")+")"};document.documentElement.style.setProperty("--accent",colors.accent);document.documentElement.style.setProperty("--glow",colors.glow);void put("palettes",k,colors).catch(()=>{})}}finally{URL.revokeObjectURL(u)}};im.onerror=()=>URL.revokeObjectURL(u);im.src=u}).catch(()=>{})}}
const media=()=>current?.mediaType==="video"&&!playingVideo?video:audio;
let videoRecoveries=0,videoRecoveryTicket=-1,videoLastPosition=-1,videoLastProgress=0,videoLastSync=0,audioRecoveries=0,lastAudioPosition=0,lastAudioTrack="";
async function recoverVideo(ticket){
 if(videoRecoveryTicket===ticket||ticket!==run||!current||!playingVideo)return;
 if(videoRecoveries>=2){playingVideo=false;video.pause();video.hidden=true;$("cover").hidden=false;buttons();toast("Video no disponible; continúa el audio");return}
 videoRecoveries++;videoRecoveryTicket=ticket;
 try{const t=current,local=await localMedia(t,t.video);if(ticket!==run)return;if(!local&&!connected())throw Error("Video no descargado");
 video.preload="auto";video.src=local?blobUrl(local):driveMedia(t.video);video.load();
 await new Promise((resolve,reject)=>{if(video.readyState>=2)return resolve();let timer=setTimeout(()=>done(Error("Video sin respuesta")),local?8000:20000);function done(e){clearTimeout(timer);video.removeEventListener("loadeddata",ok);video.removeEventListener("error",bad);e?reject(e):resolve()}function ok(){done()}function bad(){done(Error("Video no disponible"))}video.addEventListener("loadeddata",ok,{once:true});video.addEventListener("error",bad,{once:true})});
 if(ticket!==run)return;video.currentTime=Math.min(video.duration||Infinity,media().currentTime||0);if(!media().paused)await video.play();videoLastProgress=performance.now();
 }catch(e){if(ticket===run){videoLastProgress=0;if(videoRecoveries>=2){playingVideo=false;video.hidden=true;$("cover").hidden=false;buttons();toast("Video no disponible; continúa el audio")}}}finally{if(videoRecoveryTicket===ticket)videoRecoveryTicket=-1}
}
async function recoverAudio(m){if(!current||m!==media()||m.ended||audioRecoveries>=2||!m.src)return;audioRecoveries++;let p=lastAudioPosition,t=current,wasVideo=playingVideo;restorePosition=p;toast("Reconectando la reproducción…");await play(t,queue,true,wasVideo)}

async function play(t,ts=[t],keep=false,wantVideo=false,restore=false){if(prefs.normalizeVolume&&!restore&&!karaoke.normalizing)void karaoke.setNormalization(true).catch(()=>{});let allowed=activeIds76,reuse=keep&&ts===queue;if(!allowed.has(t.id)){toast("Activa la fuente de Drive para reproducir");return}if(!reuse)ts=ts.filter(x=>allowed.has(x.id));if(!restore&&current?.id!==t.id){restorePosition=0;rememberTrack(t)}let handoff=keep&&!wantVideo&&prepared?.id===t.id?advanceWithPrepared():null;if(!handoff)clearPrepared();let ticket=++run;playAbort?.abort();playAbort=new AbortController;let signal=playAbort.signal;resetDeck(audio);resetDeck(video);revoke();if(handoff){let old=audio;audio=handoff.deck;standby=old;try{audio.volume=1}catch{}if(handoff.url)urls.push(handoff.url)}if(lastAudioTrack!==t.id){lastAudioTrack=t.id;audioRecoveries=0;lastAudioPosition=0}videoRecoveries=0;videoLastPosition=-1;videoLastProgress=performance.now();videoLastSync=0;current=t;if(!reuse)queue=[...new Map(ts.map(x=>[x.id,x])).values()];if(!keep&&prefs.radio&&!prefs.shuffle&&ts.length<=1){queue=[t,...related(t,visible(),[],profile())]}if(!queue.some(x=>x.id===t.id))queue.unshift(t);at=queue.findIndex(x=>x.id===t.id);if(!keep&&prefs.shuffle){queue=shuffleTail(queue,at);at=queue.findIndex(x=>x.id===t.id)}playingVideo=wantVideo&&!!t.video;video.hidden=!playingVideo&&t.mediaType!=="video";video.muted=playingVideo;$("cover").hidden=!video.hidden;$("lyricPanel").hidden=true;$("player").hidden=false;syncKaraoke();$("mini").hidden=false;$("title").textContent=$("minititle").textContent=t.title;$("artist").textContent=$("miniartist").textContent=t.artist;$("album").textContent=t.album||"";for(let id of ["cover","miniart"]){let a=art(t);$(id).replaceChildren(a);if(t.cover)showCover(a,t)}setColor(t);buttons();extend();drawQueue();syncWake();
 let m=media();mediaSession(t,m);loadLyrics(t,ticket);tick();if(restore){$("player").hidden=true;return}
 try{if(handoff){try{await m.play();if(ticket===run){mediaSession(t,m);tick()}return}catch(e){if(ticket!==run||signal.aborted)return;resetDeck(m);revoke();}}let cached=null;cached=await localMedia(t,t.audio).catch(e=>{if(!connected())throw e;return null});if(ticket!==run||signal.aborted)return;if(!cached&&!connected())throw Error("Archivo no guardado sin conexión");if(!cached)await getToken();if(ticket!==run||signal.aborted)return;m.src=cached?blobUrl(cached):driveMedia(t.audio);if(restorePosition>0){let pos=restorePosition;restorePosition=0;m.addEventListener("loadedmetadata",()=>{if(ticket===run&&Number.isFinite(m.duration))m.currentTime=Math.min(pos,m.duration)},{once:true})}let started=m.play();if(playingVideo){video.muted=true;void recoverVideo(ticket)}
 try{await started}catch(e){if(ticket!==run||signal.aborted)return;if(e.name==="NotAllowedError"||e.name==="AbortError")throw e;if(cached)throw e;toast("Reconectando el audio…");let b=await localMedia(t,t.audio)||await getDrive(t.audio,"",signal);if(ticket!==run||signal.aborted)return;m.src=blobUrl(b);await m.play()}if(ticket===run&&!signal.aborted){mediaSession(t,m);tick()}}
 catch(e){if(ticket===run&&!signal.aborted&&e.name!=="AbortError")toast(playbackMessage(e,m))}}
function mediaSession(t,m){try{if(navigator.audioSession)navigator.audioSession.type="playback";if(!navigator.mediaSession)return;let ms=navigator.mediaSession;ms.metadata=new MediaMetadata({title:t.title,artist:t.artist,album:t.album||""});for(let[k,fn]of [["play",()=>m.play()],["pause",()=>{clearPrepared();m.pause()}],["nexttrack",()=>step(1)],["previoustrack",()=>step(-1)],["seekto",d=>{if(Number.isFinite(d.seekTime)&&Number.isFinite(m.duration))m.currentTime=Math.min(m.duration,Math.max(0,d.seekTime))}],["seekbackward",d=>{m.currentTime=Math.max(0,m.currentTime-(d.seekOffset||10))}],["seekforward",d=>{if(Number.isFinite(m.duration))m.currentTime=Math.min(m.duration,m.currentTime+(d.seekOffset||10))}]])try{ms.setActionHandler(k,fn)}catch{}}catch{}}
function extend(){if(current&&prefs.radio&&!prefs.shuffle&&queue.length-at<6)queue.push(...related(current,visible(),queue.map(x=>x.id),profile()))}
function step(d){if(!current)return;extend();let t=d===1?upcoming():null;if(d!==1){let i=at+d;if(prefs.repeat)i=(i+queue.length)%queue.length;t=queue[i]}if(t)play(t,queue,true,playingVideo);else{clearPrepared();toast("Fin de la cola")}}
function drawQueue(){$("queue").replaceChildren();let ts=queue.slice(at+1,at+21);for(let t of ts){let item=row(t,queue),move=button("↑",()=>{let i=queue.findIndex(x=>x.id===t.id);if(i>at+1){clearPrepared();storedQueue=null;[queue[i-1],queue[i]]=[queue[i],queue[i-1]];drawQueue();checkpoint(true)}});move.title="Subir en la cola";item.append(move);item.classList.add("queue-row");$("queue").append(item)}$("upnext").textContent=ts[0]?"Siguiente: "+ts[0].title:"Fin de la cola"}
async function loadLyrics(t,ticket){lyricData=null;lyricIdx=-1;$("lyricPanel").replaceChildren(el("p","Cargando letras…"));try{let raw;if(t.lyrics){const key=assetKey(t.sourceId,t.lyrics);let saved=await get("assets",key)||await fileFromFolder(key);if(!saved){saved=await getDrive(t.lyrics,cloudKey);if(saved.size<=4*1024*1024){let check=await saved.text();if(check.trim()&&!/^\s*<(?:!doctype|html)/i.test(check)){try{await put("assets",key,saved)}catch{}}}}raw=await saved.text()}else raw=await get("lyrics",t.id);if(ticket!==run)return;lyricData=lyrics(raw||"",t);$("lyricPanel").replaceChildren();if(lyricData.language)$("lyricPanel").append(el("small","Idioma: "+lyricData.language));for(let l of lyricData.rows)$("lyricPanel").append(el("p",l.text,"line"));if(!lyricData.rows.length)$("lyricPanel").append(el("p","No hay letra guardada"));$("lyricPanel").append(button("Importar letra LRC/TXT",()=>$("lrc").click()))}catch{if(ticket===run)$("lyricPanel").replaceChildren(el("p","No se pudo leer la letra"))}}
$("lrc").onchange=async()=>{if(current&&$("lrc").files[0]){let t=current;await put("lyrics",t.id,await $("lrc").files[0].text());if(!t.lyrics)loadLyrics(t,run);toast("Letra guardada")}};
function buttons(){if(!current)return;$("fav").textContent=fav.has(current.id)?"♥":"♡";$("save").textContent=current.saved?"✓":"↓";$("vid").hidden=!current.video||(!connected()&&!current.localVideo);$("vid").textContent=playingVideo?"♫":"▣";$("play").textContent=$("miniplay").textContent=media().paused?"▶":"Ⅱ";$("shuffle").classList.toggle("active",prefs.shuffle);$("shuffle").setAttribute("aria-pressed",String(prefs.shuffle));$("repeat").classList.toggle("active",prefs.repeat)}
function toggle(){if(!current)return;let m=media();if(!m.paused){clearPrepared();playAbort?.abort();m.pause();return}if(m.error||!m.getAttribute("src")){play(current,queue,true,playingVideo);return}m.play().catch(e=>toast(playbackMessage(e,m)))}
async function syncWake(){let want=document.visibilityState==="visible"&&(prefs.wake==="always"||prefs.wake==="playing"&&current&&!media().paused||prefs.wake==="lyrics"&&!$("player").hidden&&!$("lyricPanel").hidden);if(!want){let w=wake;wake=null;if(w)try{await w.release()}catch{}return}if(wake&&!wake.released||wakePending||!navigator.wakeLock)return;wakePending=true;try{let w=await navigator.wakeLock.request("screen");if(document.visibilityState!=="visible"){await w.release();return}wake=w;w.addEventListener("release",()=>{if(wake===w)wake=null})}catch{}finally{wakePending=false}}
document.addEventListener("visibilitychange",syncWake);
function tick(){if(!current)return;updateTransition();let m=media(),d=m.duration,t=m.currentTime||0,ratio=Number.isFinite(d)&&d>0?t/d:0;$("elapsed").textContent=fmt(t);$("duration").textContent=fmt(d);$("progress").value=Math.round(ratio*1000);$("minibar").style.width=ratio*100+"%";if(t>0)lastAudioPosition=t;if(playingVideo&&videoRecoveryTicket!==run){const now=performance.now();if(video.error||(!m.paused&&now-videoLastProgress>10000))void recoverVideo(run);else if(video.src){if(Math.abs(video.currentTime-videoLastPosition)>.1||m.paused){videoLastPosition=video.currentTime;videoLastProgress=now}if(m.paused&&!video.paused)video.pause();if(!m.paused&&video.paused&&!video.ended&&video.readyState>=2)video.play().catch(()=>{});let drift=t-video.currentTime;if(Math.abs(drift)>1.8&&now-videoLastSync>5000&&Number.isFinite(video.duration)&&video.readyState>=2){video.currentTime=Math.min(video.duration,t);videoLastSync=now}else if(!m.paused&&video.readyState>=2)video.playbackRate=Math.abs(drift)<.25?1:drift>0?1.03:.97}}if(lyricData?.synced){let i=-1;for(let j=0;j<lyricData.rows.length;j++){if(lyricData.rows[j].time>t)break;i=j}if(i!==lyricIdx){lyricIdx=i;let a=[...$("lyricPanel").querySelectorAll(".line")];a.forEach((x,k)=>x.classList.toggle("active",k===i));if(i>=0&&!$("lyricPanel").hidden)a[i]?.scrollIntoView({block:"center",behavior:"smooth"})}}
 try{let ms=navigator.mediaSession;if(ms){ms.playbackState=m.paused?"paused":"playing";if(Date.now()-lastPos>750&&Number.isFinite(d)&&d>0){lastPos=Date.now();ms.setPositionState({duration:d,position:Math.min(d,t),playbackRate:m.playbackRate||1})}}}catch{}buttons();syncWake();checkpoint()}
for(let m of [audio,standby,video]){for(let e of ["play","pause","timeupdate","loadedmetadata","seeked","canplay"])m.addEventListener(e,()=>{if(current&&m===media()){if(e==="pause"&&!m.ended)clearPrepared();tick()}});m.addEventListener("seeking",()=>{if(current&&m===media())clearPrepared()});m.addEventListener("ended",()=>{if(current&&m===media())step(1)});m.addEventListener("error",()=>{if(current&&m===media()&&m.getAttribute("src")){buttons();if(lastAudioPosition>1&&!m.seeking)void recoverAudio(m)}else if(m===video&&playingVideo)void recoverVideo(run)})}
function wave(ms){if(!prefs.light&&!document.hidden&&!$("player").hidden){let c=$("wave"),w=Math.round(c.clientWidth*devicePixelRatio),h=Math.round(c.clientHeight*devicePixelRatio);if(w&&h){if(c.width!==w||c.height!==h){c.width=w;c.height=h}let x=c.getContext("2d"),r=Number($("progress").value)/1000;x.clearRect(0,0,w,h);x.lineWidth=3*devicePixelRatio;x.lineCap="round";x.strokeStyle="#ffffff35";x.beginPath();x.moveTo(3,h/2);x.lineTo(w-3,h/2);x.stroke();x.strokeStyle=getComputedStyle(document.documentElement).getPropertyValue("--accent");x.beginPath();for(let a=3;a<Math.max(4,w*r);a+=2){let y=h/2+Math.sin(a/(8*devicePixelRatio)+(media().paused?0:ms/180))*3*devicePixelRatio;if(a===3)x.moveTo(a,y);else x.lineTo(a,y)}x.stroke();x.beginPath();x.arc(Math.max(5,Math.min(w-5,w*r)),h/2,4*devicePixelRatio,0,Math.PI*2);x.fillStyle=x.strokeStyle;x.fill()}}requestAnimationFrame(wave)}requestAnimationFrame(wave);
$("collapse").onclick=()=>{$("player").hidden=true;syncKaraoke();syncWake()};$("expand").onclick=()=>{$("player").hidden=false;syncKaraoke();syncWake()};$("play").onclick=$("miniplay").onclick=toggle;$("next").onclick=$("mininext").onclick=()=>step(1);$("prev").onclick=()=>media().currentTime>3?media().currentTime=0:step(-1);$("progress").oninput=()=>{let m=media();if(Number.isFinite(m.duration))m.currentTime=Number($("progress").value)*m.duration/1000};$("fav").onclick=()=>current&&toggleFav(current);$("save").onclick=()=>current&&saveTrack(current);$("add").onclick=()=>current&&addList(current);$("shuffle").onclick=()=>{clearPrepared();prefs.shuffle=!prefs.shuffle;if(prefs.shuffle&&current){queue=shuffleTail(queue,at)}persist();buttons();drawQueue();checkpoint(true)};$("repeat").onclick=()=>{clearPrepared();prefs.repeat=!prefs.repeat;persist();buttons()};$("lyricToggle").onclick=()=>{$("lyricPanel").hidden=!$("lyricPanel").hidden;$("cover").hidden=!$("lyricPanel").hidden||!video.hidden;syncKaraoke();syncWake()};$("vid").onclick=async()=>{if(!current?.video)return;let p=media().currentTime;let t=current;await play(t,queue,true,!playingVideo);if(Number.isFinite(p))media().currentTime=p};
window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();installPrompt=e;$("install").hidden=false});async function install(){if(installPrompt){await installPrompt.prompt();installPrompt=null}else toast("Menú del navegador → Instalar aplicación")}$("install").onclick=install;
async function boot(){if("serviceWorker"in navigator){navigator.serviceWorker.addEventListener("controllerchange",()=>{try{if(!sessionStorage.getItem("mha-reload-077")){sessionStorage.setItem("mha-reload-077","1");location.reload()}}catch{}});navigator.serviceWorker.register("/sw.js").then(r=>r.update()).catch(()=>{})}
 await restoreState();if(!connected())$("q").placeholder="Buscar en tus descargas";await migrateClean();downloadDir=await get("downloadSettings","folder").catch(()=>null);await rebuild();accountConnected=!!sources.length;await restorePlayback();syncWake();if(connected()){void syncAccount(false).finally(()=>warmArtwork())}}window.addEventListener("offline",()=>{if(!prefs.localOnly)void rebuild()});window.addEventListener("online",()=>{if(!prefs.localOnly)void rebuild()});boot().catch(e=>toast("Error al abrir biblioteca: "+e.message));
