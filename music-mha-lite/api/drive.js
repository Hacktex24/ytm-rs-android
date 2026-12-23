import{Readable}from"node:stream";
import{pipeline}from"node:stream/promises";
import{google,noStore,valid,googleError,err}from"../lib/session.mjs";
const types={m4a:"audio/mp4",mp3:"audio/mpeg",aac:"audio/aac",flac:"audio/flac",opus:"audio/ogg",ogg:"audio/ogg",wav:"audio/wav",mp4:"video/mp4",webm:"video/webm",m4v:"video/mp4"};
export default async function handler(req,res){
 noStore(res);if(!["GET","HEAD"].includes(req.method))return res.status(405).end();
 const id=req.query?.id;if(!valid(id))return res.status(400).json({message:"ID no válido"});
 if(req.headers["sec-fetch-site"]==="cross-site")return res.status(403).end();
 const range=req.headers.range;if(range&&!/^bytes=(?:\d+-\d*|-\d+)$/.test(range))return res.status(416).end();
 const abort=new AbortController;res.on("close",()=>abort.abort());
 try{
 let r=await google(req,res,"https://www.googleapis.com/drive/v3/files/"+encodeURIComponent(id)+"?alt=media",{headers:range?{Range:range}:{},signal:abort.signal,method:req.method});
 if(r.status===416){let v=r.headers.get("content-range");if(v)res.setHeader("Content-Range",v);return res.status(416).end()}
 if(!r.ok)await googleError(r);
 let mime=r.headers.get("content-type")||"application/octet-stream";if(mime==="application/octet-stream"&&typeof req.query?.ext==="string")mime=types[req.query.ext]||mime;
 res.setHeader("Content-Type",mime);res.setHeader("Accept-Ranges","bytes");for(const name of ["content-range","content-length"]){let v=r.headers.get(name);if(v&&!r.headers.get("content-encoding"))res.setHeader(name,v)}
 res.status(r.status);if(req.method==="HEAD"||!r.body)return res.end();await pipeline(Readable.fromWeb(r.body),res)
 }catch(e){if(!res.headersSent&&!abort.signal.aborted)return err(res,e);if(!res.destroyed)res.end()}
}
