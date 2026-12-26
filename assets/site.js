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
(function(){
 // Murder mystery sudoku: place people on the floor plan, check, hint. Progress is kept in localStorage only.
 var NS='http://www.w3.org/2000/svg';
 document.querySelectorAll('.mplay[data-sol]').forEach(function(box){
  var sec=box.closest('.puzzle'),svg=sec.querySelector('.mgrid svg.mplan');if(!svg)return;
  var n=+box.dataset.n,s=+box.dataset.s,m=+box.dataset.m,sol,M;
  try{sol=JSON.parse(atob(box.dataset.sol));M=JSON.parse(box.dataset.msg)}catch(e){return}
  var block={};(box.dataset.block||'').split(',').forEach(function(x){if(x!=='')block[x]=1});
  var key='qg:'+location.pathname+':m:'+sec.id,place={},sel=null,layer=document.createElementNS(NS,'g');svg.appendChild(layer);
  var msg=box.querySelector('.msg'),more=box.querySelector('.more'),chips=box.querySelectorAll('.chip');
  try{place=JSON.parse(localStorage.getItem(key))||{}}catch(e){place={}}
  function save(){try{localStorage.setItem(key,JSON.stringify(place))}catch(e){}}
  function f(t,a,b){return t.replace(/\{0\}/g,a).replace(/\{1\}/g,b)}
  function draw(bad){layer.textContent='';Object.keys(place).forEach(function(p){var r=place[p][0],c=place[p][1],x=m+c*s,y=m+r*s;
    var g=document.createElementNS(NS,'g');g.setAttribute('class','pp'+(bad&&bad[p]?' bad':'')+(p===sel?' sel':''));
    var ci=document.createElementNS(NS,'circle');ci.setAttribute('cx',x+s/2);ci.setAttribute('cy',y+s/2+4);ci.setAttribute('r',s/2-6);
    var t=document.createElementNS(NS,'text');t.setAttribute('x',x+s/2);t.setAttribute('y',y+s/2+8);t.setAttribute('class','pn');t.textContent=p;
    if(p.length>6){t.setAttribute('textLength',s-14);t.setAttribute('lengthAdjust','spacingAndGlyphs')}
    g.appendChild(ci);g.appendChild(t);layer.appendChild(g)});
   chips.forEach(function(ch){ch.classList.toggle('on',ch.dataset.p===sel);ch.classList.toggle('placed',!!place[ch.dataset.p])})}
  function who(r,c){for(var p in place)if(place[p][0]===r&&place[p][1]===c)return p;return null}
  chips.forEach(function(ch){ch.addEventListener('click',function(){sel=sel===ch.dataset.p?null:ch.dataset.p;draw()})});
  svg.style.cursor='pointer';svg.style.touchAction='manipulation';
  svg.addEventListener('click',function(e){var pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;var q=pt.matrixTransform(svg.getScreenCTM().inverse());
   var c=Math.floor((q.x-m)/s),r=Math.floor((q.y-m)/s);if(r<0||c<0||r>=n||c>=n)return;var here=who(r,c);
   if(here&&(!sel||here===sel)){delete place[here];sel=here;msg.textContent=''}
   else if(sel){if(block[r*n+c]){msg.textContent=M.block;return}if(here)delete place[here];place[sel]=[r,c];
    var nx=null;chips.forEach(function(ch){if(!nx&&!place[ch.dataset.p])nx=ch.dataset.p});sel=nx;msg.textContent=''}
   else if(here){sel=here}
   save();draw()});
  box.addEventListener('click',function(e){var a=e.target.dataset&&e.target.dataset.act;if(!a)return;
   if(a==='clear'){place={};sel=null;save();draw();msg.textContent='';more.hidden=true;return}
   if(a==='hint'){var ps=Object.keys(sol.p),w=null;for(var i=0;i<chips.length;i++){var p=chips[i].dataset.p,ok=place[p]&&place[p][0]===sol.p[p][0]&&place[p][1]===sol.p[p][1];if(!ok&&p!==sol.v&&p!==sol.k){w=p;break}}
    if(!w){for(var j=0;j<ps.length;j++){var p2=ps[j];if(!(place[p2]&&place[p2][0]===sol.p[p2][0]&&place[p2][1]===sol.p[p2][1])){w=p2;break}}}
    if(!w)return;var h=who(sol.p[w][0],sol.p[w][1]);if(h)delete place[h];place[w]=sol.p[w];save();draw();msg.textContent=f(M.hinted,w,sol.p[w][0]+1).replace('{2}',sol.p[w][1]+1);return}
   if(a==='check'){var bad={},nb=0,left=0;Object.keys(sol.p).forEach(function(p){if(!place[p]){left++;return}if(place[p][0]!==sol.p[p][0]||place[p][1]!==sol.p[p][1]){bad[p]=1;nb++}});
    draw(bad);if(nb){msg.textContent=f(M.wrong,nb);more.hidden=true}else if(left){msg.textContent=f(M.good,left);more.hidden=true}else{msg.textContent=f(M.done,sol.k,sol.v);more.hidden=!more.innerHTML}}});
  box.hidden=false;draw()});
})();
function qgLogicT(btn){return btn.closest('.puzzle').querySelector('table.lgrid[data-key]')}
function qgCheckLogic(btn){var t=qgLogicT(btn),msg=btn.parentNode.querySelector('.msg');if(!t)return;var k=atob(t.dataset.key),bad=0,miss=0;
 t.querySelectorAll('td.m').forEach(function(td,i){td.classList.remove('bad');var o=td.classList.contains('o'),x=td.classList.contains('x');
  if((o&&k[i]!=='1')||(x&&k[i]!=='0')){bad++;td.classList.add('bad')}else if(k[i]==='1'&&!o)miss++});
 msg.textContent=bad?bad+' mark'+(bad>1?'s are':' is')+' wrong (shown in red).':miss?'No mistakes so far. Keep going!':'Solved! Every match is right.'}
function qgClearLogic(btn){var t=qgLogicT(btn);if(!t)return;t.querySelectorAll('td.m').forEach(function(td){td.classList.remove('x','o','bad');td.textContent=''});btn.parentNode.querySelector('.msg').textContent=''}
document.querySelectorAll('p.lcheck').forEach(function(p){if(p.closest('.puzzle').querySelector('table.lgrid[data-key]'))p.hidden=false});
