import fs from "node:fs";
const p="api/account.js",code=fs.readFileSync(p,"utf8");
// Preserve case-folded comparisons while updating the legacy fixed name.
let updated=code.replace(/(\.toLowerCase\(\)\s*[!=]{2,3}\s*["'])musicmhalite(["'])/g,"$1music mha - respaldo$2").replace(/(["'])musicmhalite(["']\s*[!=]{2,3}\s*[^;\n]{0,120}\.toLowerCase\(\))/g,"$1music mha - respaldo$2").replaceAll("musicmhalite","Music Mha - Respaldo");
if(updated!==code){fs.writeFileSync(p,updated,"utf8");const idx=updated.toLowerCase().indexOf("music mha - respaldo");console.log("Drive upload root authorization updated: "+updated.slice(Math.max(0,idx-65),idx+65).replace(/\n/g," "))}else console.log("Drive upload root authorization: no legacy folder literal");
