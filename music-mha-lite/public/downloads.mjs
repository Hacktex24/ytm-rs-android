// Download filenames and ZIP exports use the original audio format, never transcode.
export function component(s,fallback="Sin nombre"){let v=String(s||"").normalize("NFC").replace(/[\/\\:*?"<>|\u0000-\u001f\u007f]/g,"_").trim().replace(/[. ]+$/g,"");v=[...v].slice(0,100).join("");if(!v||v==="."||v==="..")v=fallback;if(/^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)/i.test(v))v="_"+v;return v}
export function audioExtension(file){let e=String(file?.path||"").split(".").pop().toLowerCase();return /^[a-z0-9]{1,8}$/.test(e)?e:"m4a"}
export function songStem(t){return [component(t.artist,"Sin artista"),component(t.album,"Sin álbum"),component(t.title,"Canción")].join("/")}
export function allocateStem(t,used){let b=songStem(t),v=b,n=2;while(used.has(v.toLowerCase()))v=b+" ("+n+++ ")";used.add(v.toLowerCase());return v}
export const jsonBlob=x=>new Blob([JSON.stringify(x,null,2)],{type:"application/json"});
export function uniqueLinks(rows,existing,parse){let ids=new Set(existing.map(s=>parse(s.link)?.id).filter(Boolean)),valid=[],issues=[];for(let [i,r] of rows.entries()){if(!r.link.trim())continue;let p=parse(r.link);if(!p||p.kind==="file"){issues.push("Enlace "+(i+1)+": no es una carpeta pública válida");continue}if(ids.has(p.id)){issues.push("Enlace "+(i+1)+": carpeta repetida");continue}ids.add(p.id);valid.push(r)}return{valid,issues}}
const crcTable=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n>>>0});
async function crc(blob){let n=0xffffffff;const reader=blob.stream().getReader();try{for(;;){let {value,done}=await reader.read();if(done)break;for(let b of value)n=crcTable[(n^b)&255]^(n>>>8)}}finally{reader.releaseLock()}return(n^0xffffffff)>>>0}
const utf8=new TextEncoder();
function buffer(n){let b=new Uint8Array(n);return [b,new DataView(b.buffer)]}
export async function zipStored(entries,signal){
 let parts=[],directory=[],offset=0,centralSize=0,n=0;
 for(let item of entries){if(signal?.aborted)throw Error("Cancelado");if(++n>65535)throw Error("Demasiados archivos para un ZIP");
  let name=utf8.encode(item.name),size=item.blob.size;if(size>0xffffffff||offset+size>0xffffffff||name.length>65535)throw Error("ZIP superior a 4 GB");
  const check=await crc(item.blob);if(signal?.aborted)throw Error("Cancelado");
  let [h,d]=buffer(30);d.setUint32(0,0x04034b50,true);d.setUint16(4,20,true);d.setUint16(6,0x800,true);d.setUint32(14,check,true);d.setUint32(18,size,true);d.setUint32(22,size,true);d.setUint16(26,name.length,true);parts.push(h,name,item.blob);
  let [c,v]=buffer(46);v.setUint32(0,0x02014b50,true);v.setUint16(4,20,true);v.setUint16(6,20,true);v.setUint16(8,0x800,true);v.setUint32(16,check,true);v.setUint32(20,size,true);v.setUint32(24,size,true);v.setUint16(28,name.length,true);v.setUint32(42,offset,true);directory.push(c,name);centralSize+=46+name.length;offset+=30+name.length+size
 }
 let [e,v]=buffer(22);v.setUint32(0,0x06054b50,true);v.setUint16(8,n,true);v.setUint16(10,n,true);v.setUint32(12,centralSize,true);v.setUint32(16,offset,true);return new Blob([...parts,...directory,e],{type:"application/zip"})
}
export async function dirFile(root,path,blob){let p=path.split("/"),d=root;for(let name of p.slice(0,-1))d=await d.getDirectoryHandle(name,{create:true});let f=await d.getFileHandle(p.at(-1),{create:true});let w=await f.createWritable();try{await w.write(blob);await w.close()}catch(e){try{await w.abort()}catch{}throw e}return f}
export async function freeStem(root,stem,ext,used){let s=stem,n=2;while(true){if(!used.has(s.toLowerCase())){let p=s.split("/"),d=root,exists=false;try{for(let x of p.slice(0,-1))d=await d.getDirectoryHandle(x);await d.getFileHandle(p.at(-1)+"."+ext);exists=true}catch(e){if(e.name!=="NotFoundError")throw e}if(!exists){used.add(s.toLowerCase());return s}}s=stem+" ("+n++ +")"}}
