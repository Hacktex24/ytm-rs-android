import {norm} from "./library.mjs";
const words=s=>norm(s).match(/[\p{L}\p{N}]+/gu)||[];
function near(a,b){if(Math.abs(a.length-b.length)>1)return false;let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;if(a.length===b.length)return i===a.length||a.slice(i+1)===b.slice(i+1)||(a[i]===b[i+1]&&a[i+1]===b[i]&&a.slice(i+2)===b.slice(i+2));return a.length>b.length?a.slice(i+1)===b.slice(i):a.slice(i)===b.slice(i+1)}
export async function createSearchIndex(tracks,yieldTask=()=>new Promise(r=>setTimeout(r,0))){
 const postings=new Map;
 for(let i=0;i<tracks.length;i++){
  const t=tracks[i];
  for(const w of new Set(words([t.title,t.artist,t.album,t.genre,t.path].join(" ")))){
   let ids=postings.get(w);if(!ids)postings.set(w,ids=[]);ids.push(i)
  }
  if(i>0&&i%2048===0)await yieldTask()
 }
 const terms=[...postings.keys()].sort(),byLength=new Map;
 for(const w of terms){let list=byLength.get(w.length);if(!list)byLength.set(w.length,list=[]);list.push(w)}
 const lower=w=>{let a=0,b=terms.length;while(a<b){const m=(a+b)>>>1;if(terms[m]<w)a=m+1;else b=m}return a};
 function matches(token,fuzzy){
  let candidates=[];for(let i=lower(token);i<terms.length&&terms[i].startsWith(token);i++)candidates.push(terms[i]);
  if(!candidates.length&&fuzzy&&token.length>=4){for(let n=token.length-1;n<=token.length+1;n++)for(const w of byLength.get(n)||[])if(near(w,token))candidates.push(w)}
  const ids=new Set;for(const w of candidates)for(const i of postings.get(w))ids.add(i);return ids
 }
 const query=(q,fuzzy=false)=>{
  const tokens=words(q).slice(0,12);if(!tokens.length)return [];
  const sets=tokens.map(t=>matches(t,fuzzy)).sort((a,b)=>a.size-b.size);
  return [...sets[0]].filter(i=>sets.every(s=>s.has(i))).sort((a,b)=>a-b).map(i=>tracks[i])
 };
 return {query(q){let exact=query(q);return exact.length?exact:query(q,true)}}
}
