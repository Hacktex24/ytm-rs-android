import{broker,token,sessionCookies,cookie,REFRESH,ACCESS,noStore,sameOrigin,google,googleError,valid,seal,err}from"../lib/session.mjs";
const device=v=>typeof v==="string"&&/^[A-Za-z0-9_-]{16,128}$/.test(v);
export default async function handler(req,res){
 noStore(res);if(req.method!=="POST")return res.status(405).json({message:"Método no admitido"});if(!sameOrigin(req))return res.status(403).json({message:"Origen no permitido"});
 try{
 let body=typeof req.body==="string"?JSON.parse(req.body):req.body||{};
 if(body.action==="start"){if(!device(body.device_id))return res.status(400).json({message:"Dispositivo no válido"});let t=await broker("/pair/start",{method:"POST",body:JSON.stringify({device_id:body.device_id,device_name:"Music Mha Lite"})});return res.json({pin:t.pin,pair_token:t.pair_token,expires_in:t.expires_in})}
 if(body.action==="status"){
  if(!/^\d{6}$/.test(body.pin||"")||!device(body.device_id)||!device(body.pair_token))return res.status(400).json({message:"Vinculación no válida"});
  let q=new URLSearchParams({pin:body.pin,device_id:body.device_id,pair_token:body.pair_token}),t=await broker("/pair/status?"+q);
  if(t.status!=="authorized")return res.json({status:t.status,message:t.message});
  if(typeof t.refresh_token!=="string"||!t.refresh_token||typeof t.access_token!=="string"||!t.access_token)throw Object.assign(Error("Google no devolvió una sesión renovable"),{status:502});
  sessionCookies(res,t,t.refresh_token);return res.json({status:"authorized",expires_in:t.expires_in})
 }
 if(body.action==="token"){let t=await token(req,res);return res.json({ok:true,expires_in:t.expires_in})}
 if(body.action==="logout"){res.setHeader("Set-Cookie",[cookie(REFRESH,"",0),cookie(ACCESS,"",0)]);return res.json({ok:true})}
 if(body.action==="uploadStart"){
   let {rootId,existingId,size}=body;if(!valid(rootId)||(existingId&&!valid(existingId))||!Number.isInteger(size)||size<1||size>384*1024*1024)return res.status(400).json({message:"Índice no válido o superior a 384 MB"});
   let read=async id=>{let r=await google(req,res,"https://www.googleapis.com/drive/v3/files/"+id+"?fields=id,name,mimeType,parents,trashed");if(!r.ok)await googleError(r);return r.json()};
   let root=await read(rootId);if(root.trashed||root.name!=="musicmhalite"||root.mimeType!=="application/vnd.google-apps.folder")return res.status(400).json({message:"Carpeta musicmhalite no válida"});
   if(existingId){let f=await read(existingId);if(f.trashed||f.name!=="master.json"||!f.parents?.includes(rootId))return res.status(400).json({message:"master.json no pertenece a esta biblioteca"})}
   let url="https://www.googleapis.com/upload/drive/v3/files"+(existingId?"/"+existingId:"")+"?uploadType=resumable&fields=id";
   let meta=existingId?{}:{name:"master.json",mimeType:"application/json",parents:[rootId]};
   let r=await google(req,res,url,{method:existingId?"PATCH":"POST",headers:{"Content-Type":"application/json; charset=UTF-8","X-Upload-Content-Type":"application/json","X-Upload-Content-Length":String(size)},body:JSON.stringify(meta)});
   if(!r.ok)await googleError(r);let location=r.headers.get("location");if(!location||new URL(location).origin!=="https://www.googleapis.com")throw Error("Drive no devolvió una sesión de escritura");await r.body?.cancel();
   return res.json({ticket:seal(req,{location,size,exp:Date.now()+3600000})})
 }
 return res.status(400).json({message:"Acción no válida"})
 }catch(e){return err(res,e)}
}
