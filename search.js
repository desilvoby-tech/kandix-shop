/* Кнопка «Войти» между «Ремонт техники» и избранным. Адрес входа — LOGIN_URL. */
(function(){var LOGIN_URL="https://crm.kepler.by/";function add(){if(document.querySelector(".loginbtn"))return;var r=document.querySelector("a.repair");if(!r)return;var a=document.createElement("a");a.className="loginbtn";a.href=LOGIN_URL;a.setAttribute("aria-label","Войти");a.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/></svg><span>Войти</span>';r.insertAdjacentElement("afterend",a)}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",add);else add()})();
/* Исходник: tools/theme/search.js. Меню подставляет tools/upgrade.py */
(function(){'use strict';
/* цели Метрики (order, call, telegram): считаются только у тех, кто принял cookie */
var goal=function(n){try{if(window.__ymOn)window.ym(115299907,'reachGoal',n)}catch(e){}};
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href');if(h.indexOf('tel:')===0)goal('call');else if(h.indexOf('https://t.me/')===0)goal('telegram')});
var $=function(i){return document.getElementById(i)},TG='https://t.me/+375293213333',VB='viber://chat?number=%2B375293213333',MAIL='vtop100k@gmail.com';
var MENU=[["Запчасти для ноутбуков",[["Клавиатуры для ноутбуков","/c/klaviatury_noutbukov/"],["Матрицы для ноутбуков","/c/matritsy_noutbukov/"],["Кулеры для ноутбуков","/c/kulery_ventilyatory_noutbukov/"],["Петли для ноутбуков","/c/petli_noutbukov/"],["Шлейфы матриц для ноутбуков","/c/shleyfy_matrits_noutbukov/"]]],["Память и накопители",[["SSD, HDD и Optibay для ноутбуков","/c/privody_hdd_ssd_optibay_noutbukov/"],["Оперативная память для ноутбуков","/c/pamyat_noutbukov/"],["Флешки USB и карты MicroSD","/c/fleshki_microsd_1/"]]],["Запчасти для телефонов",[["Xiaomi","/c/xiaomi_moduli_zashchitnye_stekla_akkumulyatory/"],["Samsung","/c/samsung_moduli_akkumulyatory/"],["iPhone","/c/apple_iphone_moduli_zashchitnye_stekla_akkumulyatory/"],["Huawei и Honor","/c/huawei_moduli_akkumulyatory/"],["Realme, Vivo, Oppo, Tecno, Infinix, ZTE","/c/zte_moduli_akkumulyatory/"],["Nokia, Lenovo, LG, Sony","/c/nokia_akkumulyatory_dlya_telefonov/"],["Гидрогелевые плёнки для телефонов","/c/gidrogelevye_zashchitnye_plenki_dlya_telefonov/"]]],["Электронные компоненты",[["Разъёмы для ноутбуков, телефонов, планшетов","/c/razemy_noutbukov_telefonov_planshetov_naushnikov_usb/"],["Микросхемы","/c/mikroskhemy/"],["Чипы BGA","/c/chipy_bga/"],["LED-подсветка для телевизоров","/c/led_podsvetka_dlya_tv/"],["Запчасти для Sony PlayStation","/c/zapchasti_pristavok_sony_playstation/"]]],["Аксессуары и кабели",[["USB-кабели для телефонов и планшетов","/c/kabeli_shnury_usb_telefonov_planshetov/"],["Переходники","/c/perekhodniki/"],["Наушники, колонки, аудиоаксессуары","/c/besprovodnye_naushniki/"],["Полезные вещи","/c/poleznye_veshchi/"]]],["Инструменты и расходники",[["Инструмент для ремонта","/c/instrument/"],["Расходные материалы для пайки и ремонта","/c/raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1/"],["Оборудование для ремонта","/c/oborudovanie/"]]],["Питание и аккумуляторы",[["Аккумуляторы для ноутбуков","/c/akkumulyatory_noutbukov/"],["Блоки питания для ноутбуков","/c/bloki_pitaniya_noutbukov/"],["Универсальные аккумуляторы","/c/universalnye_akkumulyatory/"],["Шнуры для блоков питания ноутбуков","/c/shnury_blokov_pitaniya_noutbukov/"],["Зарядки для телефонов и планшетов","/c/bloki_pitaniya_zaryadki_telefonov_planshetov/"]]],["Запчасти для бытовой техники",[["Стиральные машины","/c/stiralnye_mashiny/"],["Холодильники","/c/kholodilniki/"],["Мясорубки","/c/myasorubki/"],["Пылесосы","/c/pylesosy/"],["Плиты и духовки","/c/plity_i_dukhovki/"],["Посудомоечные машины","/c/posudomoechnye_mashiny/"],["Бойлеры","/c/boylery/"],["Кофемашины и кофемолки","/c/kofemashiny/"],["Блендеры","/c/blendery/"],["Микроволновки","/c/mikrovolnovki/"],["Кухонные комбайны","/c/kukhonnye_kombayny/"],["Хлебопечки","/c/khlebopechki/"],["Мелкая кухонная техника","/c/melkaya_kukhonnaya_tekhnika/"]]]],INFO=[["/delivery.html","Доставка и оплата"],["/garantiya.html","Гарантия"],["/ustanovka.html","Установка"],["/o-magazine.html","О магазине"],["/contacts.html","Контакты"],["https://kandix.by/","Ремонт техники"]];
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var num=function(p){return parseFloat(String(p).replace(',','.'))||0},money=function(n){return n.toFixed(2).replace('.',',')+' р.'};
var HEART='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M12 20S4 15 4 9.2A4.2 4.2 0 0 1 12 7a4.2 4.2 0 0 1 8 2.2C20 15 12 20 12 20z"/></svg>';
var pic=function(id,f){return f?'/img/'+id+'/'+f:'/kandix-no-photo.png'};

/* корзина и избранное: хранятся в браузере покупателя */
function box(key){var mem=[];return{get:function(){try{var v=JSON.parse(localStorage.getItem(key)||'[]');return Array.isArray(v)?v:[]}catch(e){return mem}},
set:function(v){mem=v;try{localStorage.setItem(key,JSON.stringify(v))}catch(e){}badges()}}}
var cart=box('kx_cart'),fav=box('kx_fav');
function badge(id,n){var b=$(id);if(b){b.hidden=!n;b.textContent=n}}
function total(){return cart.get().reduce(function(s,x){return s+num(x.p)*x.q},0)}
function badges(){var n=cart.get().reduce(function(s,x){return s+x.q},0),t=$('cartsum');badge('cartn',n);badge('favn',fav.get().length);if(t){t.hidden=!n;t.textContent=money(total())}}
/* количество: 0 убирает товар */
function setQ(id,q){var c=cart.get();c=c.filter(function(x){if(x.id===id)x.q=Math.min(999,q);return x.q>0});cart.set(c);marks()}
function stepper(id,q,name){return'<span class="qty" data-qid="'+esc(id)+'"><button type="button" data-d="-1" aria-label="Меньше: '+esc(name||'')+'">−</button><input inputmode="numeric" aria-label="Количество: '+esc(name||'')+'" value="'+q+'"><button type="button" data-d="1" aria-label="Больше: '+esc(name||'')+'">+</button></span>'}
function marks(){var f=fav.get().map(function(x){return x.id});document.querySelectorAll('.fav').forEach(function(b){var on=f.indexOf(b.dataset.id)>=0;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
/* товар уже в корзине: вместо кнопки «В корзину» — количество */
var c={};cart.get().forEach(function(x){c[x.id]=x.q});document.querySelectorAll('.add[data-id]').forEach(function(b){var q=c[b.dataset.id]||0,n=b.nextElementSibling;n=n&&n.classList.contains('qty')?n:null;b.hidden=!!q;
if(q&&!n)b.insertAdjacentHTML('afterend',stepper(b.dataset.id,q,b.dataset.t));else if(n&&!q)n.remove();else if(n&&document.activeElement!==n.children[1])n.children[1].value=q})}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.add,.fav');if(!b||!b.dataset.id)return;e.preventDefault();
var d=b.dataset,x={id:d.id,t:d.t,p:d.p,a:d.a||''},l;
if(b.classList.contains('fav')){l=fav.get();var n=l.filter(function(i){return i.id!==x.id});if(n.length===l.length)n.push(x);fav.set(n);drawFav();marks()}
else{l=cart.get();var f=l.filter(function(i){return i.id===x.id})[0];if(f){f.q++;f.a=x.a}else{x.q=1;l.push(x)}cart.set(l);marks();toast(x);var n=b.nextElementSibling;if(n&&n.classList.contains('qty'))n.children[2].focus({preventScroll:true})}});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.qty button');if(!b)return;var id=b.parentNode.dataset.qid,x=cart.get().filter(function(i){return i.id===id})[0];if(x){setQ(id,x.q+ +b.dataset.d);document.dispatchEvent(new Event('kx-cart'))}});
document.addEventListener('change',function(e){var w=e.target.closest&&e.target.closest('.qty');if(!w)return;var q=parseInt(e.target.value,10);setQ(w.dataset.qid,q>0?q:1);e.target.value=Math.min(999,q>0?q:1);document.dispatchEvent(new Event('kx-cart'))});
/* окошко «Добавлено в корзину» */
var tm;function toast(x){var t=$('toast');if(!t){t=document.createElement('div');t.id='toast';t.setAttribute('role','status');document.body.append(t);t.addEventListener('click',function(e){if(e.target.closest('[data-x]'))t.hidden=true})}
var n=cart.get().reduce(function(s,i){return s+i.q},0);t.innerHTML='<button data-x aria-label="Закрыть">✕</button><b>Добавлено в корзину</b><div><img src="/img/'+esc(x.id)+'/1.jpg" alt=""><span>'+esc(x.t)+'<br><b>'+esc(x.p)+' р.</b></span></div><p>В корзине '+n+' шт. на '+money(total())+'</p><div class="buy"><a class="btn sm" href="/cart.html">Перейти в корзину</a><button class="btn alt sm" data-x>Продолжить</button></div>';
t.hidden=false;clearTimeout(tm);tm=setTimeout(function(){t.hidden=true},6000)}
window.addEventListener('storage',function(){badges();marks()});

/* меню каталога */
(function(){var b=$('catbtn');if(!b)return;var m;b.setAttribute('role','button');b.setAttribute('aria-expanded','false');
function show(v){if(!m){m=document.createElement('nav');m.id='cmenu';m.setAttribute('aria-label','Каталог');
var li=function(x){return'<a href="'+x[1]+'">'+esc(x[0])+'</a>'};
m.innerHTML='<p class="mc"><a href="tel:+375293213333">+375 (29) 321-33-33</a><span>г. Гомель, ул. Рогачёвская, 13<br>Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00</span></p><div>'+MENU.map(function(g){return'<section><strong>'+esc(g[0])+'</strong>'+g[1].map(li).join('')+'</section>'}).join('')+'<section><strong>Покупателям</strong>'+INFO.map(function(x){return li([x[1],x[0]])}).join('')+'</section></div>';
document.querySelector('.top').after(m)}m.hidden=!v;b.setAttribute('aria-expanded',v)}
b.addEventListener('click',function(e){e.preventDefault();show(!m||m.hidden)});b.addEventListener('keydown',function(e){if(e.key===' '){e.preventDefault();b.click()}});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m&&!m.hidden){show(false);b.focus()}});
document.addEventListener('click',function(e){if(m&&!m.hidden&&!m.contains(e.target)&&!b.contains(e.target))show(false)})})();

/* поиск: по словам, артикулу и привычным русским названиям */
(function(){var i=$('q'),r=$('res'),d,wait;if(!i)return;
var S=[['айфон','iphone'],['самсунг','samsung'],['галакси','galaxy'],['сяоми','xiaomi'],['ксяоми','xiaomi'],['ксиоми','xiaomi'],['редми','redmi'],['поко','poco'],['хуавей','huawei'],['хуавэй','huawei'],['хонор','honor'],['реалми','realme'],['техно','tecno'],['инфиникс','infinix'],['асус','asus'],['леново','lenovo'],['асер','acer'],['делл','dell'],['ноут','ноут'],['нот','note'],['про','pro'],['макс','max'],['плюс','plus|+'],
['дисплей','дисплей|модуль|тач'],['дисплеи','дисплей|модуль'],['экран','дисплей|модуль|матрица|тач'],['модуль','модуль|дисплей'],['тачскрин','тачскрин|сенсорное стекло|тач'],['сенсор','тачскрин|сенсорное стекло|тач'],['тач','тачскрин|сенсорное стекло|тач'],['камера','камера|камеры'],['динамик','динамик|звонок'],['разъем','разъем|гнездо|коннектор'],['гнездо','разъем|гнездо|коннектор'],['корпус','корпус|крышка'],['крышка','крышка|корпус'],['батаре','аккумулятор|батаре'],['акб','аккумулятор|акб'],['зарядк','блок питания|зарядн|сзу'],['стекло','стекл']];
var norm=function(s){return s.toLowerCase().replace(/ё/g,'е')};
function words(q){return norm(q).split(/\s+/).filter(Boolean).map(function(w){for(var k=0;k<S.length;k++)if(w===S[k][0]||(S[k][0].length>3&&w.indexOf(S[k][0])===0))return S[k][1].split('|').concat(w);return[w]})}
var full=0;function go(){var q=i.value.trim();if(q.length<2){r.innerHTML='';return}
if(!d){if(!wait){wait=1;fetch('/search.json').then(function(x){return x.json()}).then(function(j){d=j.map(function(x){x.n=norm(x[1]+' '+x[3]);return x});go()}).catch(function(){wait=0;r.innerHTML='<p>Поиск не загрузился. Проверьте интернет и попробуйте ещё раз.</p>'})}return}
var w=words(q),o=[];d.forEach(function(x){var s=norm(x[3])===norm(q)?100:0;
for(var m=0;m<w.length;m++){var b=0;w[m].forEach(function(v){var p=x.n.indexOf(v);if(p<0)return;var L=p&&/[a-zа-я0-9]/.test(x.n[p-1]),R=/[a-zа-я0-9]/.test(x.n[p+v.length]||'');
/* цифры ищем и как целое слово: «11» не должно находить «2011» выше iPhone 11 */
if(L||R){var re=new RegExp('(^|[^a-zа-я0-9])'+v.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'($|[^a-zа-я0-9])');if(re.test(x.n)){L=R=false}}
b=Math.max(b,!L&&!R?4:!L?2:1)});if(!b)return;s+=b}o.push([s,x])});
o.sort(function(a,b){return b[0]-a[0]||a[1][1].length-b[1][1].length});
r.innerHTML=(full&&o.length?'<p class="fnd">Найдено: '+o.length+'</p>':'')+o.slice(0,full?150:40).map(function(y){var x=y[1];return'<a href="/p/'+x[0]+'.html"><img loading="lazy" src="'+pic(x[0],x[4])+'" alt=""><span>'+esc(x[1])+'</span><b>'+x[2]+' р.</b></a>'}).join('')||
'<p>Ничего не нашли. Проверьте модель или <a style="display:inline;padding:0;border:0;color:var(--b)" href="'+TG+'?text='+encodeURIComponent('Здравствуйте! Ищу деталь: '+q)+'">напишите нам в Telegram</a>, подберём.</p>'}
var t;i.addEventListener('input',function(){clearTimeout(t);t=setTimeout(go,120)});i.addEventListener('focus',function(){if(i.value&&!r.innerHTML)go()});
i.addEventListener('keydown',function(e){if(e.key==='Escape'){r.innerHTML=''}if(e.key==='Enter'){e.preventDefault();full=1;go();full=0}});
document.addEventListener('click',function(e){if(!e.target.closest('.srch'))r.innerHTML=''})})();

/* фильтры категории: данные грузятся только когда понадобились */
(function(){var g=$('grid'),so=$('sort'),bt=$('fbtn'),fb=$('fbox'),mo=$('more'),cn=$('fcount'),pg=document.querySelector('.pages');if(!g||!so)return;
var D,P,first=g.innerHTML,shown=48,st={model:'',color:'',type:'',min:'',max:'',sort:'',stock:''},q=new URLSearchParams(location.search);
Object.keys(st).forEach(function(k){st[k]=q.get(k)||''});
function load(){return P||(P=fetch(g.dataset.src).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){D=j}).catch(function(){P=0;cn.textContent='Фильтры не загрузились, попробуйте ещё раз';throw 0}))}
function build(){if(fb.dataset.ok)return;fb.dataset.ok=1;var has=function(k,n){return D.i.some(function(x){return Array.isArray(x[k])?x[k].indexOf(n)>=0:x[k]===n})};
var sel=function(k,l,a){return a.length>1||st[k]?'<label>'+l+'<select data-k="'+k+'"><option value="">Все</option>'+a.map(function(v){return'<option>'+esc(v)+'</option>'}).join('')+'</select></label>':''};
fb.innerHTML=sel('model','Модель',D.m)+sel('type','Раздел',D.t)+sel('color','Цвет',D.c.filter(function(v,n){return has(4,n)}))+
'<label class="n">Цена от, р.<input type="number" min="0" inputmode="decimal" data-k="min"></label><label class="n">до, р.<input type="number" min="0" inputmode="decimal" data-k="max"></label>'+
(D.i.some(function(x){return!x[6]})?'<label><input type="checkbox" data-k="stock"> Только в наличии</label>':'')+'<button type="button" id="frst">Сбросить</button>';
fb.addEventListener('input',function(e){var k=e.target.dataset.k;if(!k)return;st[k]=e.target.type==='checkbox'?(e.target.checked?'1':''):e.target.value;shown=48;draw()});
$('frst').onclick=function(){Object.keys(st).forEach(function(k){st[k]=''});so.value='';sync();draw()};sync()}
function sync(){fb.querySelectorAll('[data-k]').forEach(function(e){if(e.type==='checkbox')e.checked=!!st[e.dataset.k];else e.value=st[e.dataset.k]});so.value=st.sort}
function card(x){var a=' data-id="'+x[0]+'" data-t="'+esc(x[1].slice(0,120))+'" data-p="'+x[2]+'" data-a="'+esc(x[7])+'"';
return'<div class="card"><a href="/p/'+x[0]+'.html">'+(['','<span class="bdg">Есть установка</span>','<span class="bdg hit">Хит</span>','<span class="bdg new">Новинка</span>'][x[9]]||'')+'<img class="ph-img" loading="lazy" src="'+pic(x[0],x[8])+'" alt="'+esc(x[1].slice(0,90))+'"><div class="t">'+esc(x[1])+'</div></a><div class="price">'+x[2]+' р.</div><div class="av '+(x[6]?'ok">В наличии':'wait">Под заказ')+'</div><div class="cb"><button class="add"'+a+'>В корзину</button><button class="fav" aria-label="В избранное"'+a+'>'+HEART+'</button></div></div>'}
function draw(){var on=Object.keys(st).some(function(k){return st[k]}),u=new URLSearchParams();Object.keys(st).forEach(function(k){if(st[k])u.set(k,st[k])});
history.replaceState(null,'',location.pathname+(on?'?'+u:''));if(pg)pg.hidden=on;
if(!on){g.innerHTML=first;mo.innerHTML='';cn.textContent='';marks();return}
var lc=st.model.toLowerCase(),m=D.m.findIndex(function(v){return v.toLowerCase()===lc}),c=D.c.indexOf(st.color),t=D.t.indexOf(st.type),lo=num(st.min),hi=num(st.max)||1e9;
var l=D.i.filter(function(x){var p=num(x[2]);return(!st.model||x[3].indexOf(m)>=0)&&(!st.color||x[4].indexOf(c)>=0)&&(!st.type||x[5]===t)&&p>=lo&&p<=hi&&(!st.stock||x[6])});
if(st.sort==='lb')l=l.filter(function(x){return x[9]===2}).concat(l.filter(function(x){return x[9]===3}),l.filter(function(x){return x[9]<2}));else if(st.sort)l.sort(function(a,b){return(num(a[2])-num(b[2]))*(st.sort==='pa'?1:-1)});
cn.textContent='Найдено: '+l.length+(st.model?' для '+st.model:'');
g.innerHTML=l.slice(0,shown).map(card).join('')||'<div class="empty"><b>По этим условиям ничего нет.</b><p>Сбросьте часть фильтров или <a href="'+TG+'">напишите нам</a>, подберём деталь.</p></div>';
mo.innerHTML=l.length>shown?'<button type="button">Показать ещё '+Math.min(48,l.length-shown)+'</button>':'';if(mo.firstChild)mo.firstChild.onclick=function(){shown+=48;draw()};marks()}
function open(v){fb.hidden=!v;bt.setAttribute('aria-expanded',v)}
bt.onclick=function(){if(!fb.hidden)return open(false);load().then(function(){build();open(true)}).catch(function(){})};
so.onchange=function(){st.sort=so.value;shown=48;load().then(function(){build();draw()}).catch(function(){})};
if(Object.keys(st).some(function(k){return st[k]}))load().then(function(){build();open(true);draw()}).catch(function(){})})();

/* фото товара */
(function(){var a=document.querySelector('.gal .main');if(!a)return;var im=a.querySelector('img'),z;
document.querySelectorAll('.thumbs button').forEach(function(b){b.onclick=function(){im.src=a.href=b.dataset.u}});
a.onclick=function(e){if(!window.HTMLDialogElement)return;e.preventDefault();if(!z){z=document.createElement('dialog');z.id='zoom';z.innerHTML='<img alt="">';z.onclick=function(){z.close()};document.body.append(z)}z.firstChild.src=a.href;z.firstChild.alt=im.alt;z.showModal()}})();
document.addEventListener('error',function(e){var i=e.target;if(i.tagName==='IMG'&&i.getAttribute('src')!=='/kandix-no-photo.png')i.src='/kandix-no-photo.png'},true);

/* страница избранного */
function drawFav(){var el=$('favs');if(!el)return;var l=fav.get();el.innerHTML=l.length?l.map(function(x){var a=' data-id="'+esc(x.id)+'" data-t="'+esc(x.t)+'" data-p="'+esc(x.p)+'" data-a="'+esc(x.a||'')+'"';
return'<div class="cart-row"><a class="t" href="/p/'+esc(x.id)+'.html">'+esc(x.t)+'</a><b>'+esc(x.p)+' р.</b><button class="btn sm add" style="width:auto;color:#fff;background:var(--b)"'+a+'>В корзину</button><button class="fav on" aria-label="Убрать из избранного"'+a+'>'+HEART+'</button></div>'}).join(''):
'<p>Здесь будут товары, которые вы отметите сердечком.</p><div class="buy"><a class="btn" href="/">Перейти в каталог</a></div>'}

/* корзина и заказ */
(function(){var el=$('cart');if(!el)return;
var last=null,warn='';
function ship(){var r=document.querySelector('[name=o_way]:checked');return r?+r.dataset.p:0}
function way(){var r=document.querySelector('[name=o_way]:checked');return r?r.value:''}
function sums(){var c=cart.get(),n=c.reduce(function(a,x){return a+x.q},0),s=total(),d=ship();$('s_n').textContent=n+' шт.';$('s_sum').textContent=money(s);$('s_ship').textContent=d?money(d):/Европочта/.test(way())?'по тарифу Европочты':'бесплатно';$('s_all').textContent=money(s+d);
c.forEach(function(x){var e=el.querySelector('[data-row="'+x.id+'"] .rs');if(e)e.textContent=money(num(x.p)*x.q);var q=el.querySelector('[data-row="'+x.id+'"] .qty input');if(q)q.value=x.q});$('adr').hidden=!/Курьер|Европочта/.test(way());$('adrt').textContent=/Европочта/.test(way())?'Город и отделение Европочты':'Адрес доставки'}
function draw(){var c=cart.get();$('ordbox').hidden=$('sum').hidden=!c.length;
if(!c.length){el.innerHTML=(last?'<p class="undo">Товары удалены. <button type="button" data-undo>Вернуть</button></p>':'')+'<div class="hero"><h2>Корзина пуста</h2><p>Найдите деталь через поиск по модели или выберите раздел.</p><div class="buy"><a class="btn" href="/">Перейти в каталог</a><a class="btn alt" href="/izbrannoe.html">Избранное</a></div></div>';return}
el.innerHTML=(last?'<p class="undo">Удалено. <button type="button" data-undo>Вернуть</button></p>':'')+(warn?'<p class="undo">'+warn+'</p>':'')+'<div class="cl">'+c.map(function(x){return'<div class="ci" data-row="'+esc(x.id)+'"><a class="im" href="/p/'+esc(x.id)+'.html" tabindex="-1"><img src="/img/'+esc(x.id)+'/1.jpg" alt=""></a><div class="nm"><a href="/p/'+esc(x.id)+'.html">'+esc(x.t)+'</a>'+(x.a?'<small>Артикул: '+esc(x.a)+'</small>':'')+'</div><span class="pr">'+esc(x.p)+' р.</span>'+stepper(x.id,x.q,x.t)+'<b class="rs"></b><button class="del" type="button" data-del="'+esc(x.id)+'" aria-label="Удалить: '+esc(x.t)+'">✕</button></div>'}).join('')+'</div><button class="clr" type="button" data-clr>Очистить корзину</button>';sums()}
el.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.del!=null){last=cart.get();setQ(b.dataset.del,0);draw()}else if(b.dataset.clr!=null){last=cart.get();cart.set([]);draw()}else if(b.dataset.undo!=null){cart.set(last);last=null;draw()}});
document.addEventListener('kx-cart',function(){if(cart.get().length!==el.querySelectorAll('.ci').length)draw();else sums()});
$('ord').addEventListener('change',function(e){if(e.target.name==='o_way')sums()});
/* цены могли измениться с тех пор, как товар положили в корзину */
if(cart.get().length)fetch('/search.json').then(function(r){return r.json()}).then(function(j){var m={},ch=0,gone=[];j.forEach(function(x){m[x[0]]=x});var mvd=0,MV={"modul_dlya_samsung_galaxy_a33_5g_a336b_displey_s_tachskrinom_v_rame_or_sp_chernyy":"displey_dlya_samsung_a03_a035f_or_chernyy_81_139","modul_dlya_samsung_galaxy_a53_5g_a536b_modul_s_ramkoy_or_sp_chernyy":"displey_dlya_samsung_a03_core_a032f_or_chernyy_81_138","modul_dlya_samsung_galaxy_s20_fe_s20_fe_5g_g780f_g_displey_s_tachskrinom_v_rame_or_sp_sini":"displey_dlya_samsung_j7_2016_j710f_amoled_chernyy_81_140","modul_samsung_a125f_a12_chernyy_original_matritsa_tachskrin_v_sbore_v_rame":"displey_dlya_samsung_a52_a52s_a525f_a526b_a528b_original_v_rame_81_062","steklo_dlya_perekleyki_samsung_a15_4g_5g_a155f_a156b_v_sbore_s_oca_plenkoy_chernyy_or_mits":"steklo_dlya_perekleyki_samsung_a22s_a226b_oca_chernyy_60_387","steklo_dlya_perekleyki_samsung_a52_s20_fe_a525f_g780f_v_sbore_s_oca_plenkoy_chernyy_or_mit":"steklo_dlya_perekleyki_samsung_a23_a235f_oca_chernyy_60_391","steklo_kamery_dlya_samsung_galaxy_a03_a035f_komplekt_2_sht_chernyy":"steklo_kamery_dlya_samsung_a03_core_a032f_chernyy_14_139","steklo_kamery_dlya_samsung_galaxy_a50_a505f_chernyy":"steklo_kamery_dlya_samsung_s20_fe_g780f_chernyy_14_152"},c=cart.get().filter(function(x){if(MV[x.id]){x.id=MV[x.id];mvd=1}var n=m[x.id];if(!n){gone.push(x.t);return false}if(n[2]!==x.p){x.p=n[2];ch++}x.t=n[1];x.a=n[3];return true});
if(ch||gone.length){warn=(ch?'Цены обновились с прошлого раза. ':'')+(gone.length?'Нет в продаже: '+esc(gone.join('; ')):'');cart.set(c);draw()}else if(mvd){cart.set(c);draw()}}).catch(function(){});
/* приём заказов в CRM: кнопка появляется сама, когда сервер отвечает; иначе остаются мессенджеры */
var API='https://crm.kepler.by/api/public/shop-order',btn=$('o_send');
fetch(API).then(function(r){return r.ok?r.json():0}).then(function(j){if(j&&j.ok)btn.hidden=false}).catch(function(){});
function send(msg){btn.disabled=true;btn.textContent='Отправляем…';var v=function(i){return $(i).value.trim()};
fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:v('o_name'),phone:v('o_phone'),way:way()+(ship()?', доставка '+money(ship()):''),address:v('o_city'),note:(v('o_note')+'\n[Согласие на обработку данных: да]').trim(),website:$('o_web').value,items:cart.get().map(function(x){return{id:x.id,t:x.t,a:x.a,p:x.p,q:x.q}})})})
.then(function(r){return r.json()}).then(function(j){if(!j.ok)throw j;goal('order');last=null;cart.set([]);draw();el.innerHTML='<div class="hero"><h2>Заказ принят</h2><p>Номер заявки: <b>'+esc(j.n)+'</b>. Перезвоним, чтобы подтвердить наличие и получение.</p><div class="buy"><a class="btn" href="/">Вернуться в каталог</a></div></div>'})
.catch(function(j){msg.innerHTML=j&&j.reason==='phone'?'Проверьте номер телефона: нужен полный, например +375 29 123-45-67.':'Заказ не отправился. Отправьте его в Telegram или Viber кнопкой выше либо позвоните: <a href="tel:+375293213333">+375 (29) 321-33-33</a>.'}).then(function(){btn.disabled=false;btn.textContent='Отправить заказ'})}
$('ord').addEventListener('submit',function(e){e.preventDefault();var v=function(i){return $(i).value.trim()},how=(e.submitter&&e.submitter.value)||'tg';if(how==='crm'&&!btn.hidden)return send($('ordmsg'));if(how==='crm')how='tg';
var L=cart.get().map(function(x,n){return(n+1)+'. '+x.t+(x.a?' (арт. '+x.a+')':'')+' — '+x.q+' шт × '+x.p+' р.'});
var b='Заказ с shop.kandix.by\n\n'+L.join('\n')+'\n\nТовары: '+money(total())+(ship()?'\nДоставка: '+money(ship()):'')+'\nИтого: '+money(total()+ship())+'\n\nИмя: '+v('o_name')+'\nТелефон: '+v('o_phone')+'\nПолучение: '+way()+(v('o_city')?'\nАдрес: '+v('o_city'):'')+(v('o_note')?'\nКомментарий: '+v('o_note'):'');
var t=encodeURIComponent(b),long=t.length>6000,msg=$('ordmsg');
var go=function(){if(how==='tg')goal('telegram');location.href=how==='ml'?'mailto:'+MAIL+'?subject='+encodeURIComponent('Заказ запчастей — '+v('o_name'))+'&body='+t:how==='vb'?VB+(long?'':'&draft='+t):TG+(long?'':'?text='+t)};
var note=function(ok){msg.innerHTML=(ok?'Текст заказа скопирован. Если в чате пусто, вставьте его и нажмите «Отправить».':'Нажмите «Отправить» в открывшемся чате.')+' Не открылось? Позвоните: <a href="tel:+375293213333">+375 (29) 321-33-33</a>.'};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(b).then(function(){note(true);go()},function(){note(false);go()});else{note(false);go()}});
draw()})();
(function(){var f=$('ask');if(f)f.addEventListener('submit',function(e){e.preventDefault();goal('telegram');location.href=TG+'?text='+encodeURIComponent('Здравствуйте! Ищу деталь: '+$('a_d').value+'. Устройство: '+$('a_m').value)})})();
badges();drawFav();marks()})();
/* чат — тот же, что на kandix: окно с kepler.by; кнопка звонка появляется вместе с чатом */
(function(){var b=document.getElementById('chatbtn');if(!b)return;var f,O='https://kepler.by';
function show(on){f.hidden=!on;b.hidden=on}
b.addEventListener('click',function(){if(!f){f=document.createElement('iframe');f.id='chatframe';f.title='Чат с Kandix';f.src=O+'/chat-frame/';document.body.appendChild(f)}
else f.contentWindow.postMessage('kplc-open',O);show(true)});
addEventListener('message',function(e){if(f&&e.origin===O&&e.data==='kplc-close')show(false)})})();
/* Согласие на cookie и Яндекс Метрика: счётчик загружается только после «Принять» */
(function(){var K='ck_consent',ID=115299907,mem=null;
function get(){try{return localStorage.getItem(K)}catch(e){return mem}}
function put(v){mem=v;try{localStorage.setItem(K,v)}catch(e){}}
function load(){if(window.__ymOn)return;window.__ymOn=1;
window.ym=window.ym||function(){(window.ym.a=window.ym.a||[]).push(arguments)};window.ym.l=1*new Date();
var s=document.createElement('script');s.async=true;s.src='https://mc.yandex.ru/metrika/tag.js?id='+ID;document.head.appendChild(s);
window.ym(ID,'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true})}
var rs=document.getElementById('ckreset');if(rs)rs.addEventListener('click',function(){try{localStorage.removeItem(K)}catch(e){}location.reload()});
var c=get();if(c==='yes')return load();if(c==='no')return;
var d=document.createElement('section');d.className='ckc';d.setAttribute('aria-label','Согласие на cookie');
d.innerHTML='<p>Включим Яндекс Метрику с cookie и записью действий на сайте, если вы согласны. <a href="/politika.html">Подробнее</a></p><div><button type="button" data-v="no">Отклонить</button><button type="button" data-v="yes">Принять</button></div>';
d.addEventListener('click',function(e){var v=e.target.getAttribute('data-v');if(!v)return;put(v);d.remove();if(v==='yes')load()});
document.body.appendChild(d)})();
