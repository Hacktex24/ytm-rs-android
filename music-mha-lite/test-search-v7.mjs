import assert from "node:assert/strict";
import {createSearchIndex} from "./public/search-index.mjs";
const ts=[{id:"a",title:"Canción bonita",artist:"Álvaro",album:"Azul"},{id:"b",title:"Sol de verano",artist:"Otro",album:"Verano"}];
let idx=await createSearchIndex(ts,async()=>{});
assert.deepEqual(idx.query("cancion alva").map(t=>t.id),["a"]);
assert.deepEqual(idx.query("cancoin").map(t=>t.id),["a"]);
assert.deepEqual(idx.query("xyz"),[]);
console.log("Indexed search: accent, prefix and typo checks OK");
