/* WardTalk Phase 4: local, deterministic practice feedback. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WardFeedback=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
const threshold=.6;
const rules={
 thomas:[
  {label:'Pain tablet schedule',hint:'Explain that pain tablets should follow the prescription or written schedule.',groups:[/\b(pain (?:relief|tablets?|medicines?|medication)|painkillers?|analgesics?)\b/i,/\b(as (?:prescribed|directed)|prescription|schedule|label|regular intervals?|written instructions?|(?:every|each) \w+ hours?|timing)\b/i]},
  {label:'Warning signs',hint:'Mention both swelling and fever, and explain who to contact if these occur.',groups:[/\b(swell\w*|oedema|edema)\b/i,/\b(fever|high temperature)\b/i,/\b(contact|call|report|seek (?:help|advice|medical attention)|get (?:help|medical attention)|tell (?:your|the) (?:doctor|nurse|care team)|see (?:your|a) doctor)\b/i]},
  {label:'Physiotherapy follow-up',hint:'Explain the physiotherapy follow-up appointment and recovery exercises.',groups:[/\b(physio\w*|physical therap\w*)\b/i,/\b(follow[ -]?up|appointment|session|visit|attend|see (?:your|the))\b/i,/\b(exercis\w*|rehabilitation|movement|mobility)\b/i]}
 ],
 patel:[
  {label:'Purpose of blood pressure tablets',hint:'Explain that the tablets help lower or control blood pressure or reduce related health risks.',groups:[/\b(blood pressure|hypertension)\b/i,/\b(lower\w*|control\w*|reduc\w*|manag\w*|keep\w*|protect\w*|prevent\w*)\b/i]},
  {label:'How to take the tablets',hint:'Explain how to take the medication according to the prescription or written instructions.',groups:[/\b(take|taking|tablet\w*|medicine\w*|medication)\b/i,/\b(as (?:prescribed|directed)|prescription|schedule|label|same time|regularly|written instructions?)\b/i]},
  {label:'Side effects to report',hint:'Give an example from the care plan, such as dizziness or faintness, and explain who to contact.',groups:[/\b(dizz\w*|faint\w*|light[ -]?headed\w*|side effects? (?:such as|like))\b/i,/\b(contact|call|report|tell|seek (?:help|advice)|get help|speak to|talk to)\b/i]}
 ],
 evans:[
  {label:'Fasting rules',hint:'Explain when to stop eating or drinking according to the appointment instructions.',groups:[/\b(fast\w*|eat\w*|drink\w*|food|water|empty stomach)\b/i,/\b(stop|avoid|do not|don.t|nothing|no (?:food|drink)|fast\w*|empty stomach)\b/i,/\b(instructions?|appointment letter|care team|before|hours?|time)\b/i]},
  {label:'What happens during endoscopy',hint:'Explain that the team uses a camera or thin tube to look inside the digestive tract.',groups:[/\b(camera|thin tube|flexible tube|endoscope)\b/i,/\b(look\w*|examin\w*|check\w*|see|view\w*)\b/i,/\b(inside|stomach|digestive tract|food pipe|oesophagus|esophagus|upper gut)\b/i]},
  {label:'Aftercare and seeking help',hint:'Explain recovery instructions and who to contact if the patient feels unwell afterwards.',groups:[/\b(afterwards|aftercare|after (?:the|your) (?:procedure|endoscopy|test)|recovery|go(?:ing)? home|at home)\b/i,/\b(rest|escort|someone|driv\w*|recovery instructions?|aftercare instructions?)\b/i,/\b(contact|call|report|seek (?:help|advice)|get help|tell|speak to)\b/i]}
 ]
};
const jargon=[['analgesic','pain relief medicine',/\banalgesics?\b/gi],['oedema','swelling',/\b(?:oedema|edema)\b/gi],['hypertension','high blood pressure',/\bhypertension\b/gi],['hypotension','low blood pressure',/\bhypotension\b/gi],['syncope','fainting',/\bsyncope\b/gi],['ambulation','walking',/\bambulation\b/gi],['mobilisation','getting up and moving',/\bmobili[sz]ation\b/gi],['contraindication','a reason a treatment may not be suitable',/\bcontraindications?\b/gi],['dysphagia','difficulty swallowing',/\bdysphagia\b/gi],['nil by mouth','do not eat or drink, as instructed',/\b(?:nil by mouth|NPO)\b/gi],['sedation','medicine to help you relax or feel sleepy',/\bsedation\b/gi],['endoscopy','a test using a small camera to look inside',/\bendoscopy\b/gi],['physiotherapy','exercises and treatment to help you move',/\bphysiotherapy\b/gi],['adverse reaction','unwanted reaction to a medicine',/\badverse reactions?\b/gi],['pyrexia','fever',/\bpyrexia\b/gi],['erythema','redness',/\berythema\b/gi]];
const tokens=t=>String(t||'').match(/[\p{L}\p{N}]+(?:['’\-][\p{L}\p{N}]+)*/gu)||[];
function validProbability(p){return typeof p==='number'&&Number.isFinite(p)&&p>=0&&p<=1;}
function uncertain(t){return t.source==='spoken'&&Array.isArray(t.words)?t.words.filter(w=>validProbability(w.probability)&&w.probability<threshold&&tokens(w.word).length):[];}
// Map words in sequence to avoid highlighting every repeated instance of a word.
function wordRanges(t){let cursor=0,out=[];const text=String(t.text||'');for(const w of (Array.isArray(t.words)?t.words:[])){const raw=String(w.word||'').trim();if(!raw)continue;const idx=text.toLowerCase().indexOf(raw.toLowerCase(),cursor);if(idx<0)continue;cursor=idx+raw.length;if(validProbability(w.probability)&&w.probability<threshold&&tokens(raw).length)out.push({start:idx,end:cursor,kind:'unclear'});}return out;}
function jargonHits(text){return jargon.flatMap(([term,alternative,re])=>Array.from(String(text).matchAll(re),m=>({term,alternative,start:m.index,end:m.index+m[0].length,kind:'jargon'})));}
function ranges(t){if(t.role!=='nurse')return [];return [...jargonHits(t.text),...(t.source==='spoken'?wordRanges(t):[])];}
function safeText(t){let text=String(t.text||'');for(const r of wordRanges(t).reverse())text=text.slice(0,r.start)+' '.repeat(r.end-r.start)+text.slice(r.end);return text;}
// This is a conservative concept matcher, not a clinical or semantic evaluator.
// Questions and explicit refusals/unsafe negations are not counted as evidence.
function statements(text){return String(text).match(/[^.!?]+[.!?]?/g)?.map(s=>s.trim()).filter(s=>s&&!s.endsWith('?')&&!/\b(?:do not|don.t|should not|shouldn.t|must not|never|no need to|don.t need to|not necessary to|stop taking)\s+(?:take|contact|call|report|tell|attend|see|follow|seek|use|taking)\b/i.test(s)&&!/\b(?:ignore|skip)\s+(?:the|your|any)?\s*(?:fever|swelling|medication|tablets?|appointment|instructions)\b/i.test(s))||[];}
function assess(id,turns){
 if(!rules[id])throw new Error('Unknown scenario');
 const nurse=turns.map((t,i)=>({...t,turnNumber:i+1})).filter(t=>t.role==='nurse'&&tokens(t.text).length);
 const spoken=nurse.filter(t=>t.source==='spoken');
 const statementsByTurn=nurse.map(t=>({turnNumber:t.turnNumber,source:t.source,text:statements(t.source==='spoken'?safeText(t):t.text).join(' ')})).filter(t=>tokens(t.text).length);
 const evidenceTokens=statementsByTurn.reduce((a,t)=>a+tokens(t.text).length,0);
 const coverage=rules[id].map(rule=>{
   const matches=statementsByTurn.map(t=>({...t,hits:rule.groups.map(re=>re.test(t.text))}));
   // Require the relevant concepts in a single nurse turn for full coverage.
   const best=matches.sort((a,b)=>b.hits.filter(Boolean).length-a.hits.filter(Boolean).length)[0];
   const hits=best?.hits.filter(Boolean).length||0;
   const relevant=best&&(best.hits[0]||(id==='thomas'&&rule.label==='Warning signs'&&best.hits[1]));
   const status=hits===rule.groups.length?'Covered':hits>0&&relevant?'Partly covered':evidenceTokens<5?'Not assessed':'Missed';
   return {label:rule.label,status,hint:rule.hint,evidence:(status==='Covered'||status==='Partly covered')?{text:best.text,turnNumber:best.turnNumber,source:best.source}:null};
 });
 const terms=new Map();for(const t of nurse)for(const h of jargonHits(t.text)){const item=terms.get(h.term)||{term:h.term,alternative:h.alternative,count:0};item.count++;terms.set(h.term,item);}
 const unclear=spoken.flatMap(t=>uncertain(t).map(w=>({word:String(w.word).trim(),turnNumber:t.turnNumber})));
 const measured=spoken.filter(t=>typeof t.speechSeconds==='number'&&Number.isFinite(t.speechSeconds)&&t.speechSeconds>0);
 const seconds=measured.reduce((a,t)=>a+t.speechSeconds,0),wordCount=spoken.reduce((a,t)=>a+tokens(t.text).length,0);
 const wpm=measured.length===spoken.length&&seconds>=3?Math.round(wordCount*60/seconds):null;
 const fillers=spoken.length?spoken.reduce((a,t)=>a+(String(t.text).match(/\b(?:um+|uh+|erm+)\b/gi)||[]).length,0):null;
 return {coverage,jargon:[...terms.values()],unclear,hasProbabilities:spoken.some(t=>Array.isArray(t.words)&&t.words.some(w=>validProbability(w.probability))),probabilityTurns:spoken.filter(t=>Array.isArray(t.words)&&t.words.some(w=>validProbability(w.probability))).length,wpm,fillers,wordCount,seconds,spokenTurns:spoken.length,typedTurns:nurse.length-spoken.length};
}
return {assess,ranges,threshold};
});
