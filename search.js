
(function(){var i=document.getElementById('q'),r=document.getElementById('res'),d=null;
function go(){var q=i.value.trim().toLowerCase();if(q.length<2){r.innerHTML='';return}
if(!d){fetch('/search.json').then(function(x){return x.json()}).then(function(j){d=j;go()});return}
var w=q.split(/\s+/),o=[];for(var k=0;k<d.length&&o.length<40;k++){var t=d[k][1].toLowerCase(),ok=true;
for(var m=0;m<w.length;m++)if(t.indexOf(w[m])<0){ok=false;break}if(ok)o.push(d[k])}
r.innerHTML=o.map(function(x){return '<a href="/p/'+x[0]+'.html"><span>'+x[1].replace(/</g,'&lt;')+'</span><b>'+x[2]+' р.</b></a>'}).join('')||'<div style="padding:8px">Ничего не найдено. Позвоните — подберём: <a href="tel:+375293213333">+375 (29) 321-33-33</a></div>'}
i.addEventListener('input',go)})();
