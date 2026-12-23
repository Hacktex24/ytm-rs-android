// Prefer the source tied to the exact recording, not merely the first timed lyric.
const langCode=v=>{let s=String(v||"").toLowerCase().trim();let names={spanish:"es",español:"es",castellano:"es",english:"en",inglés:"en",portuguese:"pt",português:"pt",french:"fr",français:"fr",italian:"it",italiano:"it",german:"de",deutsch:"de",japanese:"ja",korean:"ko",chinese:"zh"};return names[s]||(/^[a-z]{2}(?:[-_][a-z0-9]+)*$/i.test(s)?s.slice(0,2):"")};
const words=s=>String(s||"").toLowerCase().normalize("NFKD").replace(/\p{M}/gu,"").match(/[\p{L}\p{N}]+/gu)||[];
const stop={
 es:new Set("el la los las de del que y en un una por para con se su al es lo me te le no mi tu yo como pero si bien esta este soy estoy hay mas eres muy cuando donde".split(" ")),
 en:new Set("the a an of to and in you he she it is are i my your his her we they on with for from that this not can will be was were have what when".split(" ")),
 pt:new Set("uma nao voce voces dos das pelo pela muito mais ele ela sao tambem tenho esta eu seu sua meu minha que com para".split(" ")),
 fr:new Set("le les des du une dans pour avec est suis nous vous ils elles pas mon ma mes ton tes tout cette quand".split(" ")),
 it:new Set("il gli della delle nello sono sei non una uno che per con io tu lui lei noi voi loro mio mia".split(" ")),
 de:new Set("der die das den dem des ein eine und ich du wir ihr sie ist sind nicht mit auf fur von zu".split(" "))
};
function languageOf(source,ws){let explicit=langCode(source.language);if(explicit)return explicit;let text=source.lines.map(l=>l.text||"").join(" ");if(/[\u3040-\u30ff]/u.test(text))return "ja";if(/[\uac00-\ud7af]/u.test(text))return "ko";if(/[\u4e00-\u9fff]/u.test(text))return "zh";let rank=Object.entries(stop).map(([code,set])=>[code,ws.filter(w=>set.has(w)).length]).sort((a,b)=>b[1]-a[1]);return rank[0][1]>=4&&rank[0][1]>=rank[1][1]*1.45?rank[0][0]:""}
function intendedLanguage(track){let meta=langCode(track?.language||track?.originalLanguage);if(meta)return meta;let title=String(track?.title||"");let m=title.match(/\b(spanish|español|english|inglés|portuguese|português|french|français|italian|italiano|german|deutsch|japanese|korean|chinese)\s+(?:version|versión|edit|edition)\b|\b(?:version|versión)\s+(?:en\s+)?(spanish|español|english|inglés|portuguese|português|french|français|italian|italiano|german|deutsch|japanese|korean|chinese)\b/i);return langCode(m?.[1]||m?.[2])}
const trigrams=ws=>{let m=new Map;for(let i=0;i+2<ws.length;i++){let k=ws.slice(i,i+3).join(" ");m.set(k,(m.get(k)||0)+1)}return m};
function similar(a,b){
 if(!a.length||!b.length)return false;
 if(Math.min(a.length,b.length)<10)return a.join(" ")===b.join(" ");
 let x=trigrams(a),y=trigrams(b),common=0;for(let [k,n] of x)common+=Math.min(n,y.get(k)||0);
 // Require agreement in both directions, so translations or extra bilingual lines cannot qualify.
 return common/Math.max(1,a.length-2)>=.78&&common/Math.max(1,b.length-2)>=.78&&Math.min(a.length,b.length)/Math.max(a.length,b.length)>=.90;
}
export function originalLyricSource(sources,track={}){
 const choices=(Array.isArray(sources)?sources:[]).filter(s=>Array.isArray(s?.lines)&&s.lines.some(l=>typeof l.text==="string"&&l.text.trim()&&!l.instrumental)).map((s,i)=>{
 let ws=words(s.lines.filter(l=>!l.instrumental).map(l=>l.text||"").join(" "));
 return{s,i,ws,lang:languageOf(s,ws),timed:s.lines.some(l=>Number(l.start)>0),original:/^(?:YoutubePlain|YoutubeSynced)$/i.test(String(s.provider||""))||s.original===true||s.isOriginal===true};
 });
 if(!choices.length)return null;
 const desired=intendedLanguage(track);
 // The exact recording's own original lyric is authoritative when present. A synchronized
 // copy can replace it only if the wording and language agree, not simply because it has timestamps.
 const originals=choices.filter(x=>x.original);
 let reference=originals.find(x=>desired&&x.lang===desired)||originals[0];
 if(reference){
  if(desired&&reference.lang&&reference.lang!==desired){let correct=choices.filter(x=>x.lang===desired);if(correct.length)reference=correct.find(x=>x.original)||correct[0]}
  if(reference.timed)return reference.s;
  let timed=choices.find(x=>x.timed&&(!reference.lang||!x.lang||x.lang===reference.lang)&&similar(x.ws,reference.ws));
  return (timed||reference).s;
 }
 let matching=desired?choices.filter(x=>x.lang===desired):[];
 if(matching.length)return (matching.find(x=>x.timed)||matching[0]).s;
 // Without an authoritative original or language hint, the stored alternatives cannot prove
 // the sung language. Prefer available timing, rather than inventing or translating lyrics.
 return (choices.find(x=>x.timed)||choices[0]).s;
}
