import{originalLyricSource}from"./original-lyrics.mjs";
export const VERSION="0.7.7";
// Only retain library fields used by this player.
export function cleanLabel(value,fallback=""){
 let s=typeof value==="string"?value:"";
 s=s.replace(/(?:https?:\/\/|\/\/|www\.)[^\s<>"']+/gi,"").replace(/\b(?:music\.)?youtube(?:-nocookie)?\.com(?:\/[^\s<>"']*)?|\byoutu\.be(?:\/[^\s<>"']*)?|\b(?:[a-z0-9.-]+\.)?(?:ytimg|googlevideo)\.com(?:\/[^\s<>"']*)?/gi,"").replace(/\b(?:you[\s_-]*tube(?:[\s_-]*music)?|yt[\s_-]*music|ytm(?:usic)?)\b/gi,"").replace(/\s+([,;|])/g,"$1").replace(/^[\s,;|·—_-]+|[\s,;|·—_-]+$/g,"").replace(/[ \t]{2,}/g," ").trim();
 return s||fallback
}
const ref=f=>f&&validId(f.id)?{id:f.id,path:normalize(f.path),rk:validId(f.rk)?f.rk:"",mime:String(f.mime||""),size:Number(f.size)||0,modifiedTime:typeof f.modifiedTime==="string"?f.modifiedTime:""}:null;
export function cleanTrack(t){
 let audio=ref(t.audio);if(!audio)return null;let inferred=infer({path:audio.path});if((!t.artist||t.artist==="Sin artista")&&inferred.artist!=="Sin artista"&&inferred.title!==stem(audio.path))t={...t,title:inferred.title,artist:inferred.artist,trackNo:t.trackNo||inferred.trackNo};
 return {id:t.id,sourceId:t.sourceId,source:"drive",path:cleanLabel(t.path),title:cleanLabel(t.title,"Canción"),artist:cleanLabel(t.artist,"Sin artista"),album:cleanLabel(t.album,"Sin álbum"),trackNo:Number(t.trackNo)||null,duration:Number(t.duration)||0,genre:cleanLabel(t.genre),audio,cover:ref(t.cover),artistCover:ref(t.artistCover),albumCover:ref(t.albumCover),lyrics:ref(t.lyrics),video:ref(t.video),mediaType:t.mediaType==="video"?"video":"audio",saved:!!t.saved}
}
export function cleanList(p){return{id:p.id,name:cleanLabel(p.name||p.title,"Lista"),ids:Array.isArray(p.ids)?p.ids.filter(x=>typeof x==="string"):[],cover:ref(p.cover),...(p.sourceId?{sourceId:p.sourceId}:{})}}
export function cleanCatalog(c){return{tracks:(c.tracks||[]).map(cleanTrack).filter(Boolean),lists:(c.lists||[]).map(cleanList),favorites:(c.favorites||[]).filter(x=>typeof x==="string"),foundBackup:!!c.foundBackup,warnings:(c.warnings||[]).map(x=>cleanLabel(x)).filter(Boolean)}}
export function cleanSource(s){if(s?.account===true&&s.kind==="drive"&&validId(s.rootId)&&s.id==="oauth-"+s.rootId)return{id:s.id,kind:"drive",account:true,rootId:s.rootId,name:"Music Mha - Respaldo",rootName:s.rootName==="Music Mha - Respaldo"?"Music Mha - Respaldo":"",masterVerified:s.masterVerified===true,mode:"mha",active:s.active!==false,status:cleanLabel(s.status,"Pendiente"),updatedAt:typeof s.updatedAt==="string"?s.updatedAt:""};let parsed=driveLink(s.link);if(s.kind!=="drive"||!parsed||parsed.kind==="file")return null;let url=new URL("https://drive.google.com/drive/folders/"+parsed.id);if(parsed.rk)url.searchParams.set("resourcekey",parsed.rk);return{id:s.id,kind:"drive",link:url.href,name:cleanLabel(s.name,"Google Drive"),mode:s.mode==="mha"?"mha":"tree",active:s.active!==false,status:cleanLabel(s.status,"Pendiente")}}
export const validId=s=>typeof s==="string"&&/^[A-Za-z0-9_-]{8,180}$/.test(s);
export function driveLink(s){try{let u=new URL(s.trim());if(u.protocol!=="https:"||u.hostname!=="drive.google.com"||u.username||u.password)return null;let f=u.pathname.match(/\/folders\/([A-Za-z0-9_-]+)/),v=u.pathname.match(/\/file\/d\/([A-Za-z0-9_-]+)/);let id=f?.[1]||v?.[1]||u.searchParams.get("id");if(!validId(id))return null;let rk=u.searchParams.get("resourcekey")||"";if(rk&&!validId(rk))return null;return{id,rk,kind:f?"folder":v?"file":"unknown"}}catch{return null}}
export const normalize=p=>String(p||"").replace(/\\/g,"/").split("/").filter(x=>x&&x!==".").join("/");
export const base=p=>normalize(p).split("/").at(-1)||"";
export const stem=p=>base(p).replace(/\.[^.]+$/,"");
export const parent=p=>normalize(p).split("/").slice(0,-1).join("/");
export const ext=p=>base(p).split(".").at(-1).toLowerCase();
export const audioFile=f=>/^(mp3|m4a|aac|opus|ogg|oga|flac|wav|weba|wma|alac)$/i.test(ext(f.path))||String(f.mime||"").startsWith("audio/");
export const videoFile=f=>/^(mp4|m4v|webm|mov|mkv)$/i.test(ext(f.path))||String(f.mime||"").startsWith("video/");
export const picFile=f=>/^(jpg|jpeg|png|webp|gif|avif)$/i.test(ext(f.path));
export const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
export const match=(t,q)=>{const hay=norm([t.title,t.artist,t.album,t.genre,t.path].join(" "));return norm(q).trim().split(/\s+/).every(word=>hay.includes(word))};
export const fmt=s=>{s=Number.isFinite(s)?Math.max(0,Math.floor(s)):0;return Math.floor(s/60)+":"+String(s%60).padStart(2,"0")};
export function palette(s){let h=0;for(let c of String(s))h=(Math.imul(h,31)+c.charCodeAt(0))|0;h=(h>>>0)%360;return{accent:"hsl("+h+" 70% 76%)",glow:"hsl("+h+" 45% 25%)"}}
const alphabetical=new Intl.Collator("es",{numeric:true});
export function order(ts){return [...ts].sort((a,b)=>alphabetical.compare(a.artist,b.artist)||alphabetical.compare(a.album,b.album)||(a.trackNo||9999)-(b.trackNo||9999)||alphabetical.compare(a.title,b.title))}
export function groups(ts,field){let g=new Map;for(let t of ts){let name=t[field]||"Sin "+(field==="artist"?"artista":"álbum"),id=field==="album"?t.artist+"|"+name:name;if(!g.has(id))g.set(id,{id,name,tracks:[]});g.get(id).tracks.push(t);let row=g.get(id),art=field==="album"?t.albumCover:t.artistCover;if(art&&!row.cover){row.cover=art;row.sourceId=t.sourceId}}return [...g.values()].sort((a,b)=>a.name.localeCompare(b.name,"es",{numeric:true}))}
export function related(t,ts,seen=[],profile={}){
 const used=new Set([...seen,t?.id]),recent=profile.recent||[],favs=new Set(profile.favorites||[]),plays=profile.plays||{},recentPos=new Map(recent.map((id,i)=>[id,i]));
 const affinity=new Map;for(let x of ts)if(recentPos.has(x.id)||favs.has(x.id)){let a=norm(x.artist),v=(favs.has(x.id)?2:0)+(recentPos.has(x.id)?Math.max(1,5-recentPos.get(x.id)/12):0);affinity.set(a,(affinity.get(a)||0)+v)}
 const artists=x=>norm(x?.artist).split(/[,;&]| feat\.? | featuring /).map(s=>s.trim()).filter(s=>s&&!s.startsWith("sin artista"));
 const target=new Set(artists(t)),album=norm(t?.album),genre=norm(t?.genre);
 if(ts.length>6000){const selected=new Map;for(const x of ts){if(selected.size>=1500)break;if(norm(x.artist)===norm(t?.artist)||favs.has(x.id)||recentPos.has(x.id))selected.set(x.id,x)}const step=Math.max(1,Math.floor(ts.length/4500)),offset=(Number(profile.seed)||0)%step;for(let i=offset;i<ts.length&&selected.size<6000;i+=step)selected.set(ts[i].id,ts[i]);ts=[...selected.values()]}
 const candidates=ts.filter(x=>x.source==="drive"&&!used.has(x.id)).map(x=>{let a=norm(x.artist),same=artists(x).some(y=>target.has(y)),score=(same?13:0)+(same&&album&&album===norm(x.album)?6:0)+(genre&&genre===norm(x.genre)?5:0)+Math.min(7,Math.log2(1+(affinity.get(a)||0))*2)+(favs.has(x.id)?2:0)+Math.min(3,Math.log2(1+(plays[x.id]||0)))- (recentPos.has(x.id)?8*Math.exp(-recentPos.get(x.id)/15):0);let h=0;for(const c of String(x.id)+String(profile.seed||""))h=(Math.imul(h,31)+c.charCodeAt(0))|0;return{x,score:score+(h>>>0)%1000/1000}});
 candidates.sort((a,b)=>b.score-a.score);const output=[],counts=new Map;while(candidates.length&&output.length<25){let best=0,score=-Infinity;for(let i=0;i<Math.min(candidates.length,80);i++){let c=candidates[i],v=c.score-3*(counts.get(norm(c.x.artist))||0);if(v>score){score=v;best=i}}let {x}=candidates.splice(best,1)[0],a=norm(x.artist);counts.set(a,(counts.get(a)||0)+1);output.push(x)}return output
}
export function lyrics(s,track={}){try{let j=JSON.parse(s),sources=j.sources||[];let src=originalLyricSource(sources,track);if(src)return{provider:"",language:cleanLabel(src.language),rows:src.lines.filter(x=>!x.instrumental&&x.text).map(x=>({time:Math.max(0,Number(x.start||0)/1000),text:cleanLabel(String(x.text))})).filter(x=>x.text),synced:src.lines.some(x=>x.start>0)};return{rows:[],synced:false,provider:""}}catch{}let rows=[],off=0;for(let line of String(s||"").split(/\r?\n/)){if(/^\[(?:ar|al|ti|by|re|ve|au|length):/i.test(line)||/^\s*(?:fuente|source|provider|provided by|lyrics by)\s*:/i.test(line))continue;let o=line.match(/^\[offset:([+-]?\d+)\]/);if(o)off=+o[1]/1000;let times=[...line.matchAll(/\[(\d+):(\d{2}(?:\.\d+)?)\]/g)];for(let m of times)rows.push({time:+m[1]*60+ +m[2],text:cleanLabel(line.replace(/\[\d+:\d{2}(?:\.\d+)?\]/g,""))})}return{rows:rows.length?rows.map(x=>({...x,time:Math.max(0,x.time+off)})).sort((a,b)=>a.time-b.time):String(s||"").split(/\r?\n/).filter(line=>!/^\s*(?:\[|(?:fuente|source|provider|provided by|lyrics by)\s*:)/i.test(line)).map(line=>cleanLabel(line)).filter(Boolean).map(text=>({time:0,text})),synced:rows.length>0,provider:""}}
export async function sha(s){let b=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s));return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join("")}
function infer(f){let parts=normalize(f.path).split("/"),p=parts.slice(0,-1),file=stem(f.path),m=file.match(/^(\d{1,7})[\s._-]+(.+)$/),title=m?m[2]:file,artist=p.length>=2?p.at(-2):"Sin artista",album=p.at(-1)||"Sin álbum";if(artist==="Sin artista"){let pair=title.match(/^(.+?)\s+-\s+(.+)$/);if(pair){artist=pair[1].trim();title=pair[2].trim()}}return{title,trackNo:m?+m[1]:null,artist,album}}
export async function indexFiles(source,files,mode,load,readSql,progress=()=>{}){
 const byPath=new Map,byParent=new Map,byBase=new Map;
 for(let raw of files){let f={...raw,path:normalize(raw.path)};if(!f.path||f.path.split("/").includes(".."))continue;byPath.set(f.path,f);let p=parent(f.path);if(!byParent.has(p))byParent.set(p,[]);byParent.get(p).push(f);let b=base(f.path);if(!byBase.has(b))byBase.set(b,[]);byBase.get(b).push(f)}
 const all=[...byPath.values()];
 const find=p=>{if(typeof p!=="string"||!p)return null;p=normalize(p);if(byPath.has(p))return byPath.get(p);let parts=p.split("/");for(let i=0;i<parts.length;i++){let suffix=parts.slice(i).join("/"),hits=(byBase.get(base(suffix))||[]).filter(f=>f.path===suffix||f.path.endsWith("/"+suffix));if(hits.length===1)return hits[0]}return null};
 const readJson=async f=>JSON.parse(await(await load(f)).text());
 const portable=all.filter(f=>base(f.path)===".music-mha-library.json"),sqlite=all.filter(f=>f.path.endsWith(".music-mha/biblioteca.sqlite"));
 let snapshots=[],warnings=[],collections=[];
 if(mode==="mha"){
  for(let f of portable){try{let j=await readJson(f);if(j.schema!==1||!j.index)throw Error("Formato JSON no reconocido");snapshots.push({data:j,root:parent(f.path)})}catch(e){warnings.push("No se pudo leer respaldo JSON: "+e.message)}}
  for(let f of sqlite){let r=parent(parent(f.path));if(snapshots.some(s=>s.root===r))continue;try{let j=await readSql(await load(f));if(j.schema!==1||!j.index)throw Error("Formato SQLite no reconocido");snapshots.push({data:j,root:r})}catch(e){warnings.push("No se pudo leer SQLite: "+e.message)}}
  for(let f of all.filter(x=>base(x.path)==="coleccion.json"))try{let j=await readJson(f);if(j.collection&&Array.isArray(j.tracks))collections.push({data:j,root:parent(f.path)})}catch{}
  if(!snapshots.length&&!collections.length)warnings.push("Sin respaldo JSON/SQLite; se reconocen carpetas y archivos auxiliares. Descomprime los ZIP antes de vincularlos.");
 }
 const aux=f=>f.path.split("/").some(p=>p===".music-mha"||p==="mha-covers");
 const used=new Set,tracks=[],aliases=new Map,byAudio=new Map,hashes=new Map;
 const join=(r,p)=>r?r+"/"+p:p;
 const scoped=(r,p)=>p?(byPath.get(normalize(join(r,p)))||find(p)):null;
 const hash=async k=>{if(!hashes.has(k))hashes.set(k,sha(k));return hashes.get(k)};
 async function art(r,keys){for(let k of [...new Set(keys.filter(Boolean))]){let h=await hash(k);for(let dir of [".music-mha/covers","mha-covers","covers"]){for(let e of ["png","jpg","webp"]){let f=scoped(r,dir+"/"+h+"."+e);if(f)return f}}}return null}
 async function collectionArt(r,ids,thumbs=[]){let keys=[];for(let id of ids.filter(Boolean))keys.push("collection:"+id,"mosaic-v2:"+id,"mosaic:"+id,id);keys.push(...thumbs.map(x=>x?.url).filter(x=>typeof x==="string"&&!x.startsWith("mha-")));return art(r,keys)}
 const pick=(siblings,names,accept)=>siblings.find(x=>accept(x)&&names.includes(stem(x.path).toLowerCase()));
 async function add(f,oid,e,r="",side=null){
  if(!f||used.has(f.path)||(!audioFile(f)&&!videoFile(f)))return;
  used.add(f.path);let fallback=infer(f),m=side?.track||e?.track||e?.song||{},artist=(m.artists||[]).map(x=>x?.name).filter(Boolean).join(", ")||fallback.artist,album=m.album?.name||fallback.album;
  let title=m.title||fallback.title,id=source.id+":"+f.id,siblings=byParent.get(parent(f.path))||[],st=stem(f.path).toLowerCase();
  let cover=pick(siblings,[st+".portada",st+".cover",st],picFile),lyric=pick(siblings,[st+".letra",st+".lyrics",st],x=>/^(lrc|txt|json)$/.test(ext(x.path))),vid=audioFile(f)?pick(siblings,[st+".video",st],videoFile):null;
  const generic=pick(siblings,["cover","folder","front","portada","album","artwork"],picFile);
  let albumCover=generic,artistCover=pick(byParent.get(parent(parent(f.path)))||[],["cover","folder","front","portada","artist","artista"],picFile);
  if(side){cover=scoped(r,side.cover)||cover;lyric=scoped(r,side.lyrics)||lyric;vid=scoped(r,side.video?.path)||vid}
  if(mode==="mha"&&oid){
   cover=await art(r,["track:"+oid,oid,...(m.thumbs||[]).map(x=>x?.url)])||cover;
   if(m.album?.id)albumCover=await collectionArt(r,[m.album.id])||albumCover;
   artistCover=await collectionArt(r,(m.artists||[]).map(x=>x?.id))||artistCover;
   const h=await hash(oid),clean=String(oid).replace(/[^A-Za-z0-9_-]/g,"");
   for(let k of [...new Set([oid,clean,h])].filter(x=>x&&!/[\/\\]/.test(x)))for(let dir of [".music-mha/lyrics","lyrics"]){if(!lyric)lyric=scoped(r,dir+"/"+k+".json")||scoped(r,dir+"/"+k+".lrc")||scoped(r,dir+"/"+k+".txt")}
   let pair=scoped(r,".music-mha/videos/pair-"+h+".json"),videoId=oid;
   if(pair)try{let v=await readJson(pair);if(typeof v.id==="string")videoId=v.id}catch{}
   for(let candidate of [videoId,...(e?.videos||[])]){let h=await hash(candidate),p=scoped(r,".music-mha/videos/"+h+".mp4")||scoped(r,".music-mha/videos/"+h+".webm");if(p){vid=p;break}}
  }
  cover=cover||albumCover||generic;
  if(vid)used.add(vid.path);
  let t={id,sourceId:source.id,source:source.kind,path:f.path,title,artist,album,trackNo:m.track_nr||fallback.trackNo,duration:m.duration||Math.round((e?.duration_ms||0)/1000),genre:m.genre||"",audio:ref(f),cover:ref(cover),artistCover:ref(artistCover),albumCover:ref(albumCover),lyrics:ref(lyric),video:ref(vid),mediaType:audioFile(f)?"audio":"video"};
  tracks.push(t);byAudio.set(f.path,id);if(oid)aliases.set(oid,id);for(let a of e?.videos||[])if(!aliases.has(a))aliases.set(a,id);if(e?.stands_for&&!aliases.has(e.stands_for))aliases.set(e.stands_for,id);
  if(tracks.length%100===0)progress("Indexadas "+tracks.length+" canciones");
 }
 // Explicit collection manifests take priority for named sidecars and metadata.
 for(let c of collections)for(let item of c.data.tracks){let f=scoped(c.root,item.audio);if(f)await add(f,item.track?.id,null,c.root,item)}
 for(let s of snapshots)for(let [id,e] of Object.entries(s.data.index)){if(typeof e?.path==="string"){let f=scoped(s.root,e.path);if(f&&!aux(f)){if(byAudio.has(f.path))aliases.set(id,byAudio.get(f.path));else await add(f,id,e,s.root)}}}
 for(let f of all.filter(x=>audioFile(x)&&!aux(x)))await add(f,null,null,parent(f.path));
 for(let f of all.filter(x=>videoFile(x)&&!aux(x)&&!used.has(x.path)))await add(f,null,null,parent(f.path));
 let lists=[],favorites=[],listKeys=new Set;
 for(let s of snapshots){
  for(let [i,p] of (s.data.library?.lists||[]).entries()){
   let key=String(p.id||i),ids=(p.tracks||[]).map(t=>aliases.get(typeof t==="string"?t:t.id)).filter(Boolean);
   if(listKeys.has(key)||!ids.length)continue;listKeys.add(key);
   let cover=await collectionArt(s.root,[key,p.source],p.thumbs||[]);
   lists.push({id:source.id+":list:"+key,name:p.title||p.name||"Lista",ids,sourceId:source.id,cover:ref(cover)});
  }
  favorites.push(...(s.data.library?.favorites||[]).map(t=>aliases.get(typeof t==="string"?t:t.id)).filter(Boolean));
 }
 for(let c of collections){
  const meta=c.data.collection,ids=c.data.tracks.map(x=>byAudio.get(scoped(c.root,x.audio)?.path)).filter(Boolean),cover=ref(scoped(c.root,meta.cover||"portada.png"));
  if(meta.type==="artista"||meta.type==="album"){for(let t of tracks)if(ids.includes(t.id)&&cover)t[meta.type==="artista"?"artistCover":"albumCover"]=cover;continue}
  let existing=lists.find(x=>x.name===meta.title&&x.ids.length===ids.length&&x.ids.every((id,i)=>id===ids[i]));if(existing){if(cover)existing.cover=cover;continue}
  if(ids.length)lists.push({id:source.id+":collection:"+String(meta.id||c.root),name:meta.title||"Colección",ids,cover,sourceId:source.id});
 }
 if(all.some(f=>ext(f.path)==="zip")&&!tracks.length)warnings.push("Hay archivos ZIP sin extraer. Extrae el respaldo en una carpeta de Drive para reproducirlo.");
 return cleanCatalog({tracks:order(tracks),lists,favorites:[...new Set(favorites)],foundBackup:!!(snapshots.length||collections.length),warnings});
}
