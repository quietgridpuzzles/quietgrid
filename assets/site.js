function qgPrint(ans){document.body.classList.toggle('with-answers',ans);document.querySelectorAll('details.solution').forEach(function(d){d.open=ans});window.print();}
function qgCheckSudoku(btn){var t=btn.closest('.puzzle').querySelector('table.sudoku'),sol=t.dataset.sol,cells=t.querySelectorAll('td'),bad=0,empty=0;
cells.forEach(function(td,i){var inp=td.querySelector('input');if(!inp)return;var v=inp.value.trim();inp.classList.remove('bad');if(!v){empty++;return}if(v!==sol[i]){bad++;inp.classList.add('bad')}});
var m=btn.parentNode.querySelector('.msg');m.textContent=bad?bad+' square'+(bad>1?'s are':' is')+' wrong (shown in red).':empty?'So far so good! '+empty+' squares to go.':'Solved! Well done.';save(t)}
function qgClear(btn){var t=btn.closest('.puzzle').querySelector('table.sudoku');t.querySelectorAll('input').forEach(function(i){i.value='';i.classList.remove('bad')});btn.parentNode.querySelector('.msg').textContent='';save(t)}
function key(t){return 'qg:'+location.pathname+':'+(t.id||'')}
function save(t){try{localStorage.setItem(key(t),Array.prototype.map.call(t.querySelectorAll('input'),function(i){return i.value||'.'}).join(''))}catch(e){}}
document.querySelectorAll('table.sudoku[data-sol]').forEach(function(t){var ins=t.querySelectorAll('input');try{var s=localStorage.getItem(key(t));if(s&&s.length===ins.length)ins.forEach(function(i,k){if(s[k]!=='.')i.value=s[k]})}catch(e){}
ins.forEach(function(i){i.addEventListener('input',function(){i.value=i.value.replace(/[^1-9]/g,'').slice(-1);i.classList.remove('bad');save(t)})})});
document.querySelectorAll('table.lgrid td.m').forEach(function(td){td.addEventListener('click',function(){if(td.classList.contains('x')){td.classList.remove('x');td.classList.add('o');td.textContent='●'}else if(td.classList.contains('o')){td.classList.remove('o');td.textContent=''}else{td.classList.add('x');td.textContent='✕'}})});

document.querySelectorAll('table.nono:not(.sol) td.g').forEach(function(td){td.addEventListener('click',function(){if(td.classList.contains('f')){td.classList.remove('f');td.textContent='•'}else if(td.textContent){td.textContent=''}else{td.classList.add('f')}})});
document.querySelectorAll('.crypto input').forEach(function(inp){inp.addEventListener('input',function(){var v=inp.value.replace(/[^a-z]/gi,'').slice(-1).toUpperCase();var box=inp.closest('.crypto');box.querySelectorAll('input[data-c="'+inp.dataset.c+'"]').forEach(function(o){o.value=v;o.classList.remove('bad')})})});
function qgCheckCrypto(btn){var box=btn.closest('.puzzle').querySelector('.crypto'),bad=0,empty=0;box.querySelectorAll('input').forEach(function(i){i.classList.remove('bad');if(!i.value){empty++;return}if(i.value!==i.dataset.p){bad++;i.classList.add('bad')}});btn.parentNode.querySelector('.msg').textContent=bad?'Some letters are wrong (shown in red).':empty?'So far so good!':'Solved! Well done.'}
function qgClearCrypto(btn){btn.closest('.puzzle').querySelectorAll('.crypto input').forEach(function(i){i.value='';i.classList.remove('bad')});btn.parentNode.querySelector('.msg').textContent=''}
document.querySelectorAll('table.kak input').forEach(function(i){i.addEventListener('input',function(){i.value=i.value.replace(/[^1-9]/g,'').slice(-1);i.classList.remove('bad')})});
function qgCheckKak(btn){var t=btn.closest('.puzzle').querySelector('table.kak'),bad=0,empty=0;t.querySelectorAll('input').forEach(function(i){i.classList.remove('bad');if(!i.value){empty++;return}if(i.value!==i.dataset.p){bad++;i.classList.add('bad')}});btn.parentNode.querySelector('.msg').textContent=bad?bad+' wrong (shown in red).':empty?'So far so good! '+empty+' to go.':'Solved! Well done.'}

function qgCheckGrid(btn){var box=btn.closest('.puzzle'),bad=0,empty=0;box.querySelectorAll('.fut input, table.sky input, table.mini input').forEach(function(i){if(i.closest('details'))return;i.classList.remove('bad');if(!i.value){empty++;return}if(i.value!==i.dataset.p){bad++;i.classList.add('bad')}});btn.parentNode.querySelector('.msg').textContent=bad?bad+' wrong (shown in red).':empty?'So far so good! '+empty+' to go.':'Solved! Well done.'}
document.querySelectorAll('.fut input, table.sky input, table.mini input').forEach(function(i){i.addEventListener('input',function(){var n=+i.dataset.n;i.value=i.value.replace(new RegExp('[^1-'+n+']','g'),'').slice(-1);i.classList.remove('bad')})});
(function(){
 document.querySelectorAll('table.ws:not(.small)').forEach(function(t){
  var start=null,cells={};t.querySelectorAll('td').forEach(function(td){cells[td.dataset.x+','+td.dataset.y]=td});
  var list=t.nextElementSibling,msg=list&&list.nextElementSibling;
  function line(a,b){var dx=b.x-a.x,dy=b.y-a.y,n=Math.max(Math.abs(dx),Math.abs(dy));if(n===0)return [cells[a.x+','+a.y]];if(dx&&dy&&Math.abs(dx)!==Math.abs(dy))return null;var sx=Math.sign(dx),sy=Math.sign(dy),out=[];for(var i=0;i<=n;i++)out.push(cells[(a.x+sx*i)+','+(a.y+sy*i)]);return out}
  function pos(td){return {x:+td.dataset.x,y:+td.dataset.y}}
  function clear(){t.querySelectorAll('td.drag').forEach(function(c){c.classList.remove('drag')})}
  function show(b){clear();var l=start&&line(start,b);if(l)l.forEach(function(c){c.classList.add('drag')})}
  function finish(b){var l=line(start,b);clear();start=null;if(!l||l.length<2)return false;var w=l.map(function(c){return c.textContent}).join(''),r=w.split('').reverse().join('');var li=list.querySelector('li[data-w="'+w+'"]:not(.done)')||list.querySelector('li[data-w="'+r+'"]:not(.done)');
   if(li){li.classList.add('done');l.forEach(function(c){c.classList.add('found')});var left=list.querySelectorAll('li:not(.done)').length;if(msg)msg.textContent=left?left+' words to go.':'All words found! Well done.'}else if(msg){msg.textContent=w+' is not in the list.'}return true}
  function tdAt(e){var p=e.touches?e.touches[0]||e.changedTouches[0]:e;var el=document.elementFromPoint(p.clientX,p.clientY);return el&&el.closest&&el.closest('table.ws td')}
  var dragging=false,moved=false;
  t.addEventListener('pointerdown',function(e){var td=tdAt(e);if(!td)return;e.preventDefault();if(start&&!dragging){if(finish(pos(td)))return}start=pos(td);dragging=true;moved=false;show(start)});
  t.addEventListener('pointermove',function(e){if(!dragging)return;var td=tdAt(e);if(td){var p=pos(td);if(p.x!==start.x||p.y!==start.y)moved=true;show(p)}});
  window.addEventListener('pointerup',function(e){if(!dragging)return;dragging=false;var td=tdAt(e);if(moved&&td)finish(pos(td))});
  t.style.touchAction='none';
 });
})();
/* progress saving for kakuro, futoshiki, skyscrapers, cryptograms, word search */
(function(){
 function k(i,kind){return 'qg:'+location.pathname+':'+kind+':'+i}
 function get(x){try{return localStorage.getItem(x)}catch(e){return null}}
 function put(x,v){try{localStorage.setItem(x,v)}catch(e){}}
 var sel='table.kak, .fut, table.sky, .crypto';
 document.querySelectorAll(sel).forEach(function(box,i){
  if(box.closest('details'))return;
  var ins=box.querySelectorAll('input');if(!ins.length)return;
  var s=get(k(i,'g'));
  if(s&&s.length===ins.length)ins.forEach(function(inp,j){if(s[j]!=='.')inp.value=s[j]});
  box.addEventListener('input',function(){setTimeout(function(){put(k(i,'g'),Array.prototype.map.call(ins,function(x){return x.value||'.'}).join(''))},0)});
 });
 document.querySelectorAll('table.ws:not(.small)').forEach(function(t,i){
  var list=t.nextElementSibling;if(!list)return;
  var cells={};t.querySelectorAll('td').forEach(function(td){cells[td.dataset.x+','+td.dataset.y]=td});
  var s=get(k(i,'ws'));
  if(s){try{JSON.parse(s).forEach(function(f){var li=list.querySelector('li[data-w="'+f.w+'"]');if(li)li.classList.add('done');f.c.forEach(function(c){if(cells[c])cells[c].classList.add('found')})})}catch(e){}}
  new MutationObserver(function(){var out=[];list.querySelectorAll('li.done').forEach(function(li){out.push({w:li.dataset.w,c:[]})});
   var found=Array.prototype.filter.call(t.querySelectorAll('td.found'),function(){return true}).map(function(td){return td.dataset.x+','+td.dataset.y});
   if(out.length){out[0].c=found}put(k(i,'ws'),JSON.stringify(out))}).observe(list,{subtree:true,attributes:true,attributeFilter:['class']});
 });
})();
function qgCheckXw(btn){var box=btn.closest('.puzzle'),bad=0,empty=0;box.querySelectorAll('table.xw input').forEach(function(i){if(i.closest('details'))return;i.classList.remove('bad');if(!i.value){empty++;return}if(i.value.toUpperCase()!==i.dataset.a){bad++;i.classList.add('bad')}});btn.parentNode.querySelector('.msg').textContent=bad?bad+' wrong (shown in red).':empty?'So far so good! '+empty+' to go.':'Solved! Well done.'}
document.querySelectorAll('table.xw input').forEach(function(i){i.addEventListener('input',function(){i.value=i.value.replace(/[^a-zA-Z]/g,'').slice(-1).toUpperCase();i.classList.remove('bad')})});
