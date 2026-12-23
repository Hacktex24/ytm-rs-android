export function masterPlan({primary,claim,device,owner,hasMaster,force}){
 if(owner&&owner!==device&&!claim)return hasMaster?"read":"wait";
 if(!primary)return hasMaster?"read":"wait";
 return force||claim||!hasMaster?"scan":"read";
}
export function nextIndex(at,count,{shuffle=false,repeat=false}={},random=Math.random){
 if(count<=0)return -1;
 if(shuffle&&count>1)return (at+1+Math.floor(random()*(count-1)))%count;
 let i=at+1;if(i>=count)return repeat?0:-1;return i;
}
export function gains(progress){let p=Math.max(0,Math.min(1,progress));return [Math.cos(p*Math.PI/2),Math.sin(p*Math.PI/2)]}
export const PRELOAD_SECONDS=20;
export function localDay(d=new Date()){return [d.getFullYear(),d.getMonth()+1,d.getDate()].join("-")}
export function shuffleTail(q,at,random=Math.random){const head=q.slice(0,at+1),tail=q.slice(at+1);for(let i=tail.length-1;i>0;i--){let j=Math.floor(random()*(i+1));[tail[i],tail[j]]=[tail[j],tail[i]]}return head.concat(tail)}
export async function inventorySignature(files,folders,hash){return hash(JSON.stringify([...files,...folders].map(f=>[f.id,f.path,f.modifiedTime||"",f.size||0]).sort((a,b)=>a[0].localeCompare(b[0]))))}
// Incremental fast path is restricted to newly published independent Android
// collections; any edit/deletion to existing paths uses the complete indexer.
export function addedCollections(previous,files,folders){
 if(!Array.isArray(previous)||!previous.length)return null;
 const old=new Map(previous.map(x=>[x[0],x]));
 const seen=new Set,added=[];
 for(const f of files){let x=old.get(f.id);if(x){if(x[1]!==f.path||x[2]!==(f.modifiedTime||"")||x[3]!==(f.size||0))return null;seen.add(f.id)}else added.push(f)}
 if(seen.size!==old.size||!added.length)return null;
 const roots=new Set(added.map(f=>f.path.split("/")[0]));
 if([...roots].some(r=>! / · [a-f0-9]{10}$/i.test(r)||!added.some(f=>f.path===r+"/coleccion.json")||previous.some(f=>f[1].startsWith(r+"/"))))return null;
 return {files:added,folders:folders.filter(f=>roots.has(f.path.split("/")[0]))};
}
