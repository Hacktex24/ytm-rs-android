import{noStore,sameOrigin,google,googleError,unseal,err}from"../lib/session.mjs";
export const config={api:{bodyParser:false}};
export default async function handler(req,res){
 noStore(res);
 try{
 if(req.query?.action==="list"&&req.method==="GET"){
   if(req.headers["sec-fetch-site"]==="cross-site")return res.status(403).end();
   let {q,pageToken}=req.query;if(typeof q!=="string"||q.length>12000||!q.startsWith("trashed = false and (")||typeof pageToken!=="string"||pageToken.length>4000)return res.status(400).json({message:"Consulta no válida"});
   let p=new URLSearchParams({q,pageSize:"1000",fields:"nextPageToken,incompleteSearch,files(id,name,mimeType,parents,size,modifiedTime)",spaces:"drive"});if(pageToken)p.set("pageToken",pageToken);
   let r=await google(req,res,"https://www.googleapis.com/drive/v3/files?"+p,{signal:AbortSignal.timeout(25000)});if(!r.ok)await googleError(r);return res.json(await r.json())
 }
 if(req.query?.action==="upload"&&req.method==="POST"){
   if(!sameOrigin(req))return res.status(403).json({message:"Origen no permitido"});
   let t=unseal(req,req.headers["x-mha-upload"]),offset=Number(req.query.offset),total=Number(req.query.total);
   if(!Number.isInteger(offset)||offset<0||total!==t.size||offset>=total)return res.status(400).json({message:"Bloque no válido"});
   let parts=[],length=0;
   if(Buffer.isBuffer(req.body)){length=req.body.length;parts=[req.body]}else if(typeof req.body==="string"){let b=Buffer.from(req.body);length=b.length;parts=[b]}else{for await(let part of req){let b=Buffer.from(part);length+=b.length;if(length>1024*1024)return res.status(413).json({message:"Bloque demasiado grande"});parts.push(b)}}
   if(length!==Math.min(1024*1024,total-offset))return res.status(400).json({message:"Tamaño del bloque incorrecto"});
   let r=await google(req,res,t.location,{method:"PUT",headers:{"Content-Type":"application/json","Content-Length":String(length),"Content-Range":"bytes "+offset+"-"+(offset+length-1)+"/"+total},body:Buffer.concat(parts),signal:AbortSignal.timeout(40000)});
   if(r.status===308){let range=r.headers.get("range")||"",next=Number(range.match(/bytes=0-(\d+)/)?.[1]||-1)+1;await r.body?.cancel();return res.json({ok:true,done:false,next})}
   if(!r.ok)await googleError(r);await r.body?.cancel();return res.json({ok:true,done:true})
 }
 return res.status(405).json({message:"Operación no admitida"})
 }catch(e){return err(res,e)}
}
