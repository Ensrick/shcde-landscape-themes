/* Browser-independent, hash-bound review records. No official approval writes. */
(function(root){
  'use strict';
  const schema='byzantine-animal-review/v1';
  const verdicts=['unreviewed','approved','changes'];
  const animalOrder=['wolf','deer','stag','fawn','bear','boar'];
  const actionOrder=['Idle','StandIdle','Idle_2','LookAround','LookAround2','Idle_Headlow','Idle_2_Headlow','AlertIdle','Walk','Gallop','Run','Eating','Feeding','Sniffing','Attack','AttackHigh','AttackLow','SitDown','SittingIdle','SitRise','LieDown','LyingIdle','Rise','RestCycle','Death','ArrowDeath'];
  const names={Idle:'Standing idle',StandIdle:'Standing idle',Idle_2:'Look around',LookAround:'Look around',LookAround2:'Look around Â· alternate',Idle_Headlow:'Head lowered idle',Idle_2_Headlow:'Head lowered idle',AlertIdle:'Alert idle',Gallop:'Run',Eating:'Feeding',AttackHigh:'Attack Â· high',AttackLow:'Attack Â· low',SitDown:'Sit down',SittingIdle:'Sitting idle',SitRise:'Rise from sitting',LieDown:'Lie down',LyingIdle:'Lying idle',Rise:'Rise from lying',RestCycle:'Full rest cycle',ArrowDeath:'Arrow death'};
  const species=c=>c.animal==='boarattack'?'boar':c.animal;
  const key=c=>c.video+'#'+c.sha256;
  const title=c=>names[c.clip]||c.clip.replaceAll('_',' ');
  const blank=()=>({schema,reviews:{}});
  function record(state,clip){return state.reviews[key(clip)]||{verdict:'unreviewed',notes:''};}
  function update(state,clip,patch){
    const next={...record(state,clip),...patch,updatedAt:new Date().toISOString()};
    if(!verdicts.includes(next.verdict)||typeof next.notes!=='string')throw Error('Invalid review record.');
    state.reviews[key(clip)]=next;return next;
  }
  function select(clips,state,animal,search,filter){
    const q=search.toLowerCase().trim();
    return clips.filter(c=>species(c)===animal&&(!q||(title(c)+' '+c.clip+' '+species(c)).toLowerCase().includes(q))&&(filter==='all'||record(state,c).verdict===filter)).sort((a,b)=>{
      const ai=actionOrder.indexOf(a.clip),bi=actionOrder.indexOf(b.clip);
      return (ai<0?999:ai)-(bi<0?999:bi)||a.video.localeCompare(b.video);
    });
  }
  function exportData(state,clips,revision){return {schema,exportedAt:new Date().toISOString(),mediaRevision:revision||'Byzantine Animals Complete Review R2',scope:'Offline visual review only; no native export, installation or official approval mutation.',archivedReviews:Object.entries(state.reviews).filter(([k])=>!clips.some(c=>key(c)===k)).map(([identity,r])=>({identity,...r})),reviews:clips.map(c=>({animal:species(c),clip:c.clip,video:c.video,sha256:c.sha256,...record(state,c)}))};}
  function importData(data,clips){
    if(!data||data.schema!==schema||!Array.isArray(data.reviews))throw Error('Not an animal review export (v1).');
    const known=new Set(clips.map(key)),reviews={};let skipped=0;
    for(const r of data.reviews){
      if(!r||typeof r.video!=='string'||typeof r.sha256!=='string'||!known.has(r.video+'#'+r.sha256)){skipped++;continue;}
      if(!verdicts.includes(r.verdict)||typeof r.notes!=='string'||r.notes.length>100000)throw Error('Invalid verdict or notes in import. Nothing was imported.');
      reviews[r.video+'#'+r.sha256]={verdict:r.verdict,notes:r.notes,updatedAt:typeof r.updatedAt==='string'?r.updatedAt:new Date().toISOString()};
    }
    return {reviews,skipped,matched:Object.keys(reviews).length};
  }
  function validateStored(data,clips){
    if(!data||data.schema!==schema||!data.reviews||typeof data.reviews!=='object')return blank();
    const state=blank();
    const known=new Set(clips.map(key));
    for(const [k,r] of Object.entries(data.reviews)){if((known.has(k)||/^media\/[a-z0-9_.-]+\.mp4#[a-f0-9]{64}$/.test(k))&&r&&verdicts.includes(r.verdict)&&typeof r.notes==='string')state.reviews[k]={verdict:r.verdict,notes:r.notes,updatedAt:r.updatedAt};}
    return state;
  }
  const api={schema,verdicts,animalOrder,species,key,title,blank,record,update,select,exportData,importData,validateStored};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.ReviewCore=api;
})(typeof window!=='undefined'?window:globalThis);
