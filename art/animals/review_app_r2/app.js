/* Offline classic script: works from file:// without fetch or a server. */
(function(){
  'use strict';
  const C=window.ReviewCore, data=window.ANIMAL_REVIEW_DATA, clips=data.clips;
  const $=id=>document.getElementById(id),player=$('player');
  const storageKey='byzantine-animal-review-v1';
  let storageOK=true,state=C.blank(),animal='deer',current=null,filtered=[],messageTimer;
  try{const saved=localStorage.getItem(storageKey);if(saved)state=C.validateStored(JSON.parse(saved),clips);}catch(e){storageOK=false;}
  function el(tag,classes,text){const node=document.createElement(tag);if(classes)node.className=classes;if(text!==undefined)node.textContent=text;return node;}
  function notify(message){$('notice').textContent=message;$('notice').hidden=false;clearTimeout(messageTimer);messageTimer=setTimeout(()=>{$('notice').hidden=true;},12000);}
  function persist(){try{localStorage.setItem(storageKey,JSON.stringify(state));storageOK=true;$('saveLabel').textContent='Saved locally';}catch(e){storageOK=false;$('saveLabel').textContent='Not saved â€” export notes';notify('Browser storage is unavailable. Your notes remain in this page for now; export before closing.');}}
  function statusText(v){return {unreviewed:'Not reviewed',approved:'Approved',changes:'Needs changes'}[v];}
  function paintProgress(){const done=clips.filter(c=>C.record(state,c).verdict!=='unreviewed').length;$('progressLabel').textContent=done+' / '+clips.length+' reviewed';}
  function paintTabs(){
    $('animalTabs').replaceChildren();
    for(const a of C.animalOrder){const items=clips.filter(c=>C.species(c)===a),done=items.filter(c=>C.record(state,c).verdict!=='unreviewed').length;const b=el('button','animal-tab');b.type='button';b.setAttribute('aria-pressed',String(animal===a));b.append(el('span','',a[0].toUpperCase()+a.slice(1)),el('small','',done+' / '+items.length));b.onclick=()=>{animal=a;current=null;refresh();};$('animalTabs').append(b);}
    paintProgress();
  }
  function paintList(){
    const scroll=$('clipList').scrollTop;
    $('clipList').replaceChildren();$('listCount').textContent=filtered.length+' clips';
    for(const c of filtered){const r=C.record(state,c),b=el('button','clip-button');b.type='button';b.setAttribute('aria-current',String(current===c));b.setAttribute('aria-label',C.title(c)+', '+statusText(r.verdict));
      const image=el('img','clip-thumb');image.src=c.poster;image.alt='';image.loading='lazy';
      const info=el('span','clip-info');info.append(el('span','clip-name',C.title(c)),el('span','clip-duration',(c.duration_ms/1000).toFixed(1)+' sec'+(c.animal==='boarattack'?' Â· prototype':'')));
      b.append(image,info,el('span','review-dot '+r.verdict));b.onclick=()=>show(c);$('clipList').append(b);
    }
    $('clipList').scrollTop=scroll;
  }
  function paintVerdict(){
    const r=C.record(state,current);$('verdictBadge').textContent=statusText(r.verdict);$('verdictBadge').className='badge '+r.verdict;
    for(const b of document.querySelectorAll('[data-verdict]'))b.setAttribute('aria-pressed',String(b.dataset.verdict===r.verdict));
    paintTabs();paintList();
  }
  function clock(t){if(!Number.isFinite(t))return '0:00.00';const m=Math.floor(t/60);return m+':'+(t%60).toFixed(2).padStart(5,'0');}
  function time(){ $('timeLabel').textContent=clock(player.currentTime)+' / '+clock(player.duration); }
  function show(c){
    const different=current!==c;current=c;$('viewer').hidden=false;$('empty').hidden=true;
    $('animalLabel').textContent=C.species(c).toUpperCase()+' / ANIMATION';$('clipTitle').textContent=C.title(c);
    if(different){player.pause();$('videoError').hidden=true;player.src=c.video;player.poster=c.poster;player.load();player.playbackRate=Number($('speed').value);player.loop=$('loop').checked;}
    $('notes').value=C.record(state,c).notes;
    $('saveLabel').textContent=storageOK?(C.record(state,c).updatedAt?'Saved locally':'No notes yet'):'Export to keep notes';
    $('clipFacts').textContent=c.decoded_frames+' review frames Â· '+(c.duration_ms/1000).toFixed(2)+' seconds'+(c.preview_only_corpse_hold_frames?' Â· includes final corpse hold':'');
    $('phasesLink').hidden=!c.sheet;if(c.sheet)$('phasesLink').href=c.sheet;
    const details=$('sourceDetails');details.replaceChildren();
    for(const [label,value] of [['Earlier source status',c.status],['Source',c.source],['Video SHA-256',c.sha256]]){const p=el('p');p.append(el('strong','',label+': '),el(label==='Video SHA-256'?'code':'span','',value));details.append(p);}
    if(c.animal==='boarattack')details.append(el('p','','Boar attack is a proposed composite prototype, not a final combat clip.'));
    const i=filtered.indexOf(c);$('positionLabel').textContent=(i+1)+' / '+filtered.length+' in '+animal;$('prevClip').disabled=i<=0;$('nextClip').disabled=i>=filtered.length-1;
    paintVerdict();time();
  }
  function refresh(){
    filtered=C.select(clips,state,animal,$('search').value,$('statusFilter').value);
    if(filtered.length)show(filtered.includes(current)?current:filtered[0]);
    else{player.pause();current=null;$('viewer').hidden=true;$('empty').hidden=false;paintTabs();paintList();}
  }
  function move(n){if(!current)return;const i=filtered.indexOf(current);const c=filtered[i+n];if(c)show(c);}
  function step(n){if(!current||player.readyState===0)return;player.pause();player.currentTime=Math.max(0,Math.min(Number.isFinite(player.duration)?Math.max(0,player.duration-.001):Infinity,player.currentTime+n/30));time();}
  function play(){if(!current)return;if(player.paused){player.play().catch(()=>notify('Playback could not start. Use the videoâ€™s Play control.'));}else player.pause();}
  function exportNotes(){const json=JSON.stringify(C.exportData(state,clips,data.mediaRevision),null,2),url=URL.createObjectURL(new Blob([json],{type:'application/json'}));const a=el('a');a.href=url;a.download='byzantine-animal-review-'+new Date().toISOString().slice(0,10)+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),10000);notify('Review export created. Share this JSON with the next chat or collaborator.');}
  $('search').addEventListener('input',refresh);$('statusFilter').addEventListener('change',refresh);
  $('notes').addEventListener('input',()=>{if(current){C.update(state,current,{notes:$('notes').value});persist();}});
  for(const b of document.querySelectorAll('[data-verdict]'))b.onclick=()=>{if(current){C.update(state,current,{verdict:b.dataset.verdict});persist();refresh();if(current)paintVerdict();}};
  $('previousFrame').onclick=()=>step(-1);$('nextFrame').onclick=()=>step(1);$('playButton').onclick=play;
  player.addEventListener('play',()=>{$('playButton').textContent='Pause';});player.addEventListener('pause',()=>{$('playButton').textContent='Play';});player.addEventListener('timeupdate',time);player.addEventListener('loadedmetadata',time);player.addEventListener('error',()=>{$('videoError').hidden=true;const src=player.getAttribute('src');if(src)$('videoError').hidden=false;});
  $('speed').onchange=()=>{player.playbackRate=Number($('speed').value);};$('loop').onchange=()=>{player.loop=$('loop').checked;};
  $('replayButton').onclick=()=>{player.currentTime=0;time();};$('prevClip').onclick=()=>move(-1);$('nextClip').onclick=()=>move(1);
  $('nextUnreviewed').onclick=()=>{if(!current)return;const candidates=C.select(clips,state,animal,'','all'),i=candidates.indexOf(current);const rest=[...candidates.slice(i+1),...candidates.slice(0,i)];const c=rest.find(x=>C.record(state,x).verdict==='unreviewed');if(c){$('search').value='';$('statusFilter').value='all';filtered=candidates;show(c);}else notify('All other '+animal+' clips are reviewed. Choose another animal above.');};
  $('resetFilters').onclick=()=>{$('search').value='';$('statusFilter').value='all';refresh();};
  $('exportButton').onclick=exportNotes;$('importButton').onclick=()=>$('importFile').click();
  $('importFile').onchange=async()=>{const file=$('importFile').files[0];if(!file)return;try{if(file.size>5*1024*1024)throw Error('Review file exceeds the 5 MB limit.');const imported=C.importData(JSON.parse(await file.text()),clips);let replaced=0;for(const [k,r] of Object.entries(imported.reviews)){const old=state.reviews[k];if(old&&(old.notes||old.verdict!=='unreviewed')&&(old.notes!==r.notes||old.verdict!==r.verdict))replaced++;}if(replaced&&!window.confirm('Import will replace '+replaced+' existing reviews. Continue?'))return;Object.assign(state.reviews,imported.reviews);persist();refresh();if(current)show(current);notify('Imported '+imported.matched+' matching reviews.'+(imported.skipped?' Skipped '+imported.skipped+' unknown or changed videos.':''));}catch(e){notify('Import failed: '+e.message);}$('importFile').value='';};
  document.addEventListener('keydown',e=>{if(e.target.closest('input,textarea,select,button,a')||e.ctrlKey||e.metaKey||e.altKey)return;if(e.code==='Space'){e.preventDefault();play();}else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();const n=e.key==='ArrowLeft'?-1:1;if(e.shiftKey)move(n);else step(n);}});
  refresh();if(!storageOK)notify('Browser storage is unavailable. Export your notes before closing this page.');
})();
