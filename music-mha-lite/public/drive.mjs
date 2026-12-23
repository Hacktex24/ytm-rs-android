import{validId,cleanCatalog,base,picFile,order}from"./library.mjs";
const API="https://www.googleapis.com/drive/v3",UPLOAD="https://www.googleapis.com/upload/drive/v3",FOLDER="application/vnd.google-apps.folder";
export const MASTER="master.json",SCHEMA="music-mha-lite-master/1",ROOT="Music Mha - Respaldo";
let access="",expires=0,renewing=null,generation=0;
const fail=(message,status)=>Object.assign(Error(message),{status});
export async function account(action,extra={},signal){let r;try{r=await fetch("/api/account",{method:"POST",credentials:"same-origin",cache:"no-store",headers:{"Content-Type":"application/json"},body:JSON.stringify({action,...extra}),signal})}catch(e){if(signal?.aborted)throw e;throw Error("No se pudo contactar con Music Mha Lite. Revisa la conexión.")}let data;try{data=await r.json()}catch{throw fail("Servicio de vinculación no disponible",r.status)}if(!r.ok)throw fail(data.message||"No se pudo conectar con Google Drive",r.status);return data}
export function acceptToken(data){if(data.status!=="authorized"&&data.ok!==true&&!data.access_token)throw Error("Google no devolvió una sesión válida");access="linked";expires=Date.now()+Math.max(0,(Number(data.expires_in)||3600)-90)*1000}
export function clearToken(){generation++;access="";expires=0;renewing=null}
export async function getToken(force=false){if(!force&&access&&Date.now()<expires)return access;if(renewing)return renewing;let g=generation;const p=(async()=>{const t=await account("token");if(g!==generation)throw Error("Sesión modificada");acceptToken(t);return access})();renewing=p;try{return await p}finally{if(renewing===p)renewing=null}}
const abortCheck=signal=>{if(signal?.aborted)throw new DOMException("Cancelado","AbortError")};
const delay=(ms,signal)=>new Promise((resolve,reject)=>{abortCheck(signal);let t=setTimeout(()=>{signal?.removeEventListener("abort",stop);resolve()},ms);function stop(){clearTimeout(t);reject(new DOMException("Cancelado","AbortError"))}signal?.addEventListener("abort",stop,{once:true})});
async function authFetch(url,{signal,method="GET",body,headers={},retry=true}={}){
 const u=new URL(url);let path;
 if(u.origin!=="https://www.googleapis.com")throw Error("Origen de Drive no válido");
 if(u.pathname==="/drive/v3/files"&&method==="GET"){path="/api/catalog?"+new URLSearchParams({action:"list",q:u.searchParams.get("q")||"",pageToken:u.searchParams.get("pageToken")||""})}
 else if(/^\/drive\/v3\/files\/[A-Za-z0-9_-]+$/.test(u.pathname)&&method==="GET"){path="/api/drive?"+new URLSearchParams({id:u.pathname.split("/").at(-1)})}
 else throw Error("Operación de Drive no permitida");
 for(let i=0;i<4;i++){
  abortCheck(signal);let r;
  try{r=await fetch(path,{method,body,headers,cache:"no-store",signal,credentials:"same-origin"})}
  catch(e){abortCheck(signal);if(!retry||i===3)throw Error("No se pudo conectar con el servidor de Music Mha Lite. Verifica internet e inténtalo otra vez.");await delay(500*(i+1),signal);continue}
  if(r.ok)return r;
  let data;try{data=await r.json()}catch{}
  if(retry&&i<3&&(r.status===429||r.status>=500)){await delay(700*(i+1),signal);continue}
  throw fail(data?.message||data?.error?.message||data?.error||"Google Drive: HTTP "+r.status,r.status)
 }throw Error("No se pudo conectar con Drive")
}
export async function listFiles(q,signal,request=authFetch){
 let page="",seen=new Set,out=[];
 do{abortCheck(signal);let p=new URLSearchParams({q:"trashed = false and ("+q+")",pageSize:"1000",fields:"nextPageToken,incompleteSearch,files(id,name,mimeType,parents,size,modifiedTime)",spaces:"drive"});
 if(page)p.set("pageToken",page);let j=await(await request(API+"/files?"+p,{signal})).json();
 if(j.incompleteSearch||!Array.isArray(j.files))throw Error("Drive devolvió una búsqueda incompleta; no se modificará el JSON maestro");
 out.push(...j.files);page=j.nextPageToken||"";if(page&&seen.has(page))throw Error("Paginación repetida");if(page)seen.add(page)
 }while(page);return out
}
const quote=s=>"'"+String(s).replace(/\\/g,"\\\\").replace(/'/g,"\\'")+"'";
export async function findRoot(signal,listing=listFiles){
 const q="'root' in parents and name = "+quote(ROOT)+" and mimeType = "+quote(FOLDER);
 const a=(await listing(q,signal)).filter(f=>f.name===ROOT&&f.mimeType===FOLDER);
 if(a.length!==1)throw Error(a.length?"Hay varias carpetas "+ROOT+" en Mi unidad. Deja una sola.":"No se encontró "+ROOT+" directamente en Mi unidad.");
 if(!validId(a[0].id))throw Error("Carpeta no válida");return a[0]
}
export async function findMaster(rootId,signal){let a=await listFiles(quote(rootId)+" in parents and name = "+quote(MASTER),signal);if(a.length>1)throw Error("Hay más de un master.json. Conserva solo el índice correcto antes de continuar.");if(a[0]&&a[0].mimeType===FOLDER)throw Error("master.json es una carpeta, no un archivo");return a[0]||null}
export function validateMaster(j,rootId,sourceId){
 if(j?.schema!==SCHEMA||j.rootId!==rootId||!Array.isArray(j.catalog?.tracks)||!Array.isArray(j.catalog?.lists)||!Array.isArray(j.catalog?.favorites))throw Error("master.json no tiene el formato de Music Mha Lite. No se sobrescribirá.");
 if(j.catalog.tracks.some(t=>t.sourceId!==sourceId||!validId(t.audio?.id)||t.id!==sourceId+":"+t.audio.id))throw Error("El índice pertenece a otra biblioteca o contiene referencias no válidas");
 const ids=new Set(j.catalog.tracks.map(t=>t.id));if(j.catalog.lists.some(p=>p.sourceId!==sourceId||!Array.isArray(p.ids)||p.ids.some(id=>!ids.has(id))))throw Error("El índice contiene listas no válidas");
 return cleanCatalog(j.catalog)
}
export async function readMasterEnvelope(f,rootId,sourceId,signal){if(!f)return null;let b=await getDrive(f,"",signal,384*1024*1024);let j=JSON.parse(await b.text());return{catalog:validateMaster(j,rootId,sourceId),owner:validId(j.primaryDeviceId)?j.primaryDeviceId:"",updatedAt:j.updatedAt||""}}
export async function readMaster(f,rootId,sourceId,signal){return (await readMasterEnvelope(f,rootId,sourceId,signal))?.catalog||null}
export async function scanAccount(root,progress=()=>{},signal,listing=listFiles){
 let pending=[{id:root.id,path:""}],seen=new Set([root.id]),files=[],folders=[],done=0,known=1;
 while(pending.length){abortCheck(signal);let batch=pending.splice(0,30),groups=[];
 for(let i=0;i<batch.length;i+=10)groups.push(batch.slice(i,i+10));
 let results=await Promise.all(groups.map(g=>listing(g.map(p=>quote(p.id)+" in parents").join(" or "),signal)));
 for(let i=0;i<groups.length;i++){let parents=new Map(groups[i].map(p=>[p.id,p]));for(let f of results[i]){
   if(!validId(f.id)||typeof f.name!=="string")continue;
   let p=(f.parents||[]).map(id=>parents.get(id)).find(Boolean);if(!p)continue;
   if(f.mimeType==="application/vnd.google-apps.shortcut")continue;
   if(!p.path&&(f.name===MASTER||f.name.startsWith(".mha-upload-")))continue;
   let path=(p.path?p.path+"/":"")+f.name.replace(/[\/\\]/g,"_");
   if(f.mimeType===FOLDER){if(seen.has(f.id))continue;seen.add(f.id);pending.push({id:f.id,path});folders.push({id:f.id,path,name:f.name});known++}
   else files.push({id:f.id,path,mime:f.mimeType||"",size:Number(f.size)||0,modifiedTime:f.modifiedTime||""});
   if(files.length+folders.length>1400000)throw Error("Biblioteca superior a 1 400 000 elementos; no se ha sobrescrito el índice")
 }done+=groups[i].length}
 progress("Drive: "+files.length+" archivos · "+done+"/"+known+" carpetas");
 }return{files,folders}
}
export function folderPlaylists(c,folders,files,sourceId){
 const first=folders.filter(f=>!f.path.includes("/")&&!f.name.startsWith(".")&&!["covers","lyrics","mha-covers","videos"].includes(f.name.toLowerCase()));
 let byTop=new Map;for(const t of c.tracks){let prefix=t.path.split("/")[0];if(!byTop.has(prefix))byTop.set(prefix,[]);byTop.get(prefix).push(t)}
 let lists=c.lists.slice();for(const f of first){let ts=(byTop.get(f.path)||[]).filter(t=>t.path.includes("/")).sort((a,b)=>a.path.localeCompare(b.path,"es",{numeric:true,sensitivity:"base"}));if(!ts.length)continue;
  let ids=ts.map(t=>t.id),cover=files.find(x=>x.path.startsWith(f.path+"/")&&x.path.split("/").length===2&&picFile(x)&&/^(portada|cover|folder|front|artwork)\./i.test(base(x.path)))||ts[0].cover;
  let existing=lists.find(p=>{if(p.name!==f.name||p.ids.length!==ids.length)return false;const set=new Set(p.ids);return ids.every(id=>set.has(id))});
  if(existing){if(cover&&!existing.cover)existing.cover=cover;continue}
  lists.push({id:sourceId+":folder:"+f.id,name:f.name,ids,sourceId,cover})
 }return cleanCatalog({...c,lists})
}
export async function writeMaster(rootId,sourceId,c,existing,signal,primaryDeviceId=""){
 const payload={schema:SCHEMA,rootId,...(validId(primaryDeviceId)?{primaryDeviceId}:{}),updatedAt:new Date().toISOString(),catalog:cleanCatalog({...c,tracks:c.tracks.map(t=>({...t,saved:false}))})};
 validateMaster(payload,rootId,sourceId);const json=JSON.stringify(payload);
 const bytes=new TextEncoder().encode(json);
 // Upload to Drive via short chunks through the same-origin server. A resumable
 // session is encrypted by the server and never exposes Google's OAuth token.
 const start=await account("uploadStart",{rootId,existingId:existing?.id||"",size:bytes.length},signal);
 if(!start.ticket)throw Error("No se pudo preparar la escritura del JSON");
 for(let offset=0;offset<bytes.length;offset+=1024*1024){
  abortCheck(signal);let end=Math.min(offset+1024*1024,bytes.length),chunk=bytes.subarray(offset,end);
  let r=await fetch("/api/catalog?"+new URLSearchParams({action:"upload",offset:String(offset),total:String(bytes.length)}),{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/octet-stream","X-Mha-Upload":start.ticket},body:chunk,signal,cache:"no-store"});
  let result;try{result=await r.json()}catch{}
  if(!r.ok||!result?.ok)throw fail(result?.message||"No se pudo guardar master.json",r.status);
  if(end===bytes.length&&!result.done)throw Error("Drive no confirmó el archivo completo");
  if(end<bytes.length&&result.next!==end)throw Error("Drive no confirmó el bloque del JSON");
 }return payload
}
export async function getDrive(f,_key,signal,maxBytes=128*1024*1024){if(!validId(f.id))throw Error("ID de Drive inválido");if(Number(f.size)>maxBytes)throw Error("Archivo superior al límite de descarga");let r=await authFetch(API+"/files/"+encodeURIComponent(f.id)+"?alt=media",{signal}),n=Number(r.headers.get("content-length"));if(n>maxBytes)throw Error("Archivo superior al límite de descarga");let b=await r.blob();if(b.size>maxBytes)throw Error("Archivo superior al límite de descarga");if(!b.size||Number(f.size)>0&&b.size!==Number(f.size))throw Error("Descarga incompleta o archivo modificado en Drive");if(/\.m4a$/i.test(f.path||"")&&(!b.type||b.type==="application/octet-stream"))return new Blob([b],{type:"audio/mp4"});return b}
export function driveMedia(f){if(!validId(f.id))throw Error("ID de Drive inválido");let p=new URLSearchParams({id:f.id,ext:(f.path||"").split(".").pop()?.toLowerCase()||""});return "/api/drive?"+p}
