// Persist artwork separately from transient object URLs, reusing the existing asset store.
export const isArtwork=f=>!!f&&(/^image\//i.test(f.mime||"")||/\.(?:png|jpe?g|webp|gif|avif|bmp)$/i.test(f.path||""));
const MAX=16*1024*1024;
async function validImage(b){
 if(!(b instanceof Blob)||b.size<12||b.size>MAX)return false;
 let h=new Uint8Array(await b.slice(0,16).arrayBuffer());
 const eq=(offset,s)=>[...s].every((c,i)=>h[offset+i]===c.charCodeAt(0));
 return (h[0]===137&&eq(1,"PNG")&&h[4]===13&&h[5]===10&&h[6]===26&&h[7]===10)||(h[0]===255&&h[1]===216&&h[2]===255)||eq(0,"GIF87a")||eq(0,"GIF89a")||(eq(0,"RIFF")&&eq(8,"WEBP"))||(eq(4,"ftyp")&&(eq(8,"avif")||eq(8,"avis")))||eq(0,"BM");
}
export function createArtworkCache({read,write,download,limit=4}){
 let running=0;const pending=new Map(),queue=[];
 function pump(){
  while(running<limit&&queue.length){
   let task=queue.shift();running++;
   Promise.resolve().then(task.work).then(task.resolve,task.reject).finally(()=>{running--;pump()});
  }
 }
 const remote=work=>new Promise((resolve,reject)=>{queue.push({work,resolve,reject});pump()});
 return function artwork(key,file){
  if(pending.has(key))return pending.get(key);
  let job=(async()=>{
   let local;try{local=await read(key)}catch{}
   if(await validImage(local))return local;
   return remote(async()=>{
    const blob=await download(file);
    if(!await validImage(blob))throw Error("Portada no válida o demasiado grande");
    // A storage-quota failure must not prevent displaying the cover.
    try{await write(key,blob)}catch{}
    return blob;
   });
  })();
  pending.set(key,job);
  job.then(()=>pending.delete(key),()=>pending.delete(key));
  return job;
 }
}
