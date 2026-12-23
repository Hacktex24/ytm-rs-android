import assert from "node:assert/strict";import fs from "node:fs/promises";
import {findRoot,scanAccount,ROOT,writeMaster,readMasterEnvelope} from "./public/drive.mjs";
import {VERSION,cleanSource} from "./public/library.mjs";
import{masterPlan,nextIndex,gains,PRELOAD_SECONDS}from "./public/coordination.mjs";
assert.equal(VERSION,"0.7.7");assert.equal(ROOT,"Music Mha - Respaldo");
const folder="application/vnd.google-apps.folder";let calls=[];
const root=await findRoot(undefined,async q=>{calls.push(q);return [{id:"rootFolder123",name:ROOT,mimeType:folder}]});
assert.equal(calls.length,1);assert.ok(calls[0].includes("'root' in parents"));assert.equal(root.id,"rootFolder123");
await assert.rejects(()=>findRoot(undefined,async()=>[]));
await assert.rejects(()=>findRoot(undefined,async()=>[{id:"rootFolder123",name:ROOT,mimeType:folder},{id:"rootFolder456",name:ROOT,mimeType:folder}]));
let res=await scanAccount(root,()=>{},undefined,async q=>q.includes("rootFolder123")?[{id:"subFolder123",name:"Album",mimeType:folder,parents:[root.id]},{id:"outside123",name:"trabajo",mimeType:folder,parents:["otherRoot123"]}]:[{id:"deepFolder123",name:"Disc",mimeType:folder,parents:["subFolder123"]},{id:"track12345",name:"track.mp3",mimeType:"audio/mpeg",parents:["subFolder123"]},{id:"outsideFile9",name:"outside.mp3",mimeType:"audio/mpeg",parents:["outside123"]}].filter(f=>q.includes(f.parents[0])));
assert.equal(res.files.length,1);assert.equal(res.files[0].path,"Album/track.mp3");assert.equal(res.folders.length,2);
assert.equal(cleanSource({id:"oauth-"+root.id,rootId:root.id,kind:"drive",account:true,rootName:ROOT}).rootName,ROOT);
assert.equal(cleanSource({id:"oauth-"+root.id,rootId:root.id,kind:"drive",account:true}).rootName,"");
assert.equal(masterPlan({primary:false,hasMaster:false,force:true}),"wait");
assert.equal(masterPlan({primary:false,hasMaster:true,force:true}),"read");
assert.equal(masterPlan({primary:true,hasMaster:false,device:"a"}),"scan");
assert.equal(masterPlan({primary:true,hasMaster:true,device:"a",owner:"a",force:true}),"scan");
assert.equal(masterPlan({primary:true,hasMaster:true,device:"a",owner:"b",force:true}),"read");
assert.equal(masterPlan({primary:true,hasMaster:true,device:"a",owner:"b",claim:true}),"scan");
assert.equal(masterPlan({primary:true,hasMaster:true,device:"a",owner:"a"}),"read");
assert.equal(nextIndex(1,3,{}),2);assert.equal(nextIndex(2,3,{}),-1);assert.equal(nextIndex(2,3,{repeat:true}),0);
assert.notEqual(nextIndex(1,3,{shuffle:true},()=>0.7),1);
assert.equal(PRELOAD_SECONDS,20);assert.deepEqual(gains(0),[1,0]);assert.ok(gains(1)[0]<1e-10&&gains(1)[1]===1);assert.ok(Math.abs(gains(0.5)[0]-gains(0.5)[1])<1e-10);
assert.equal(cleanSource({id:"oauth-"+root.id,rootId:root.id,kind:"drive",account:true,rootName:ROOT,masterVerified:true}).masterVerified,true);
console.log("Master role and transition tests passed");
const realFetch=globalThis.fetch;let uploaded=null;const owner="device-primary-123";
try{
 globalThis.fetch=async(url,opts={})=>{
  if(String(url).startsWith("/api/account"))return new Response(JSON.stringify({ticket:"test-ticket"}),{status:200});
  if(String(url).startsWith("/api/catalog")){uploaded=JSON.parse(new TextDecoder().decode(opts.body));return new Response(JSON.stringify({ok:true,done:true}),{status:200})}
  if(String(url).startsWith("/api/drive"))return new Response(JSON.stringify(uploaded),{status:200});
  throw Error("Unexpected network");
 };
 let payload=await writeMaster(root.id,"oauth-"+root.id,{tracks:[],lists:[],favorites:[]},null,undefined,owner);
 assert.equal(payload.primaryDeviceId,owner);assert.equal(uploaded.primaryDeviceId,owner);
 let envelope=await readMasterEnvelope({id:"masterFile123"},root.id,"oauth-"+root.id);
 assert.equal(envelope.owner,owner);assert.equal(envelope.catalog.tracks.length,0);
}finally{globalThis.fetch=realFetch}
console.log("Master publication and reader contract passed");
const legacy=await fs.readFile(new URL("./tests-071.mjs",import.meta.url),"utf8");
const patched=legacy.replace('assert.equal(VERSION,"0.7.1")','assert.equal(VERSION,"0.7.7")');
assert.notEqual(legacy,patched);
const tmp=new URL("./.tests-legacy-runtime.mjs",import.meta.url);await fs.writeFile(tmp,patched);
try{await import(tmp.href)}finally{await fs.unlink(tmp)};
