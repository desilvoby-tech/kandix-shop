
(function(){var i=document.getElementById('q'),r=document.getElementById('res'),d=null;
function go(){var q=i.value.trim().toLowerCase();if(q.length<2){r.innerHTML='';return}
if(!d){fetch('/search.json').then(function(x){return x.json()}).then(function(j){d=j;go()});return}
var w=q.split(/\s+/),o=[];for(var k=0;k<d.length&&o.length<40;k++){var t=d[k][1].toLowerCase(),ok=true;
for(var m=0;m<w.length;m++)if(t.indexOf(w[m])<0){ok=false;break}if(ok)o.push(d[k])}
r.innerHTML=o.map(function(x){return '<a href="/p/'+x[0]+'.html"><span>'+x[1].replace(/</g,'&lt;')+'</span><b>'+x[2]+' р.</b></a>'}).join('')||'<div style="padding:8px">Ничего не найдено. Позвоните — подберём: <a href="tel:+375293213333">+375 (29) 321-33-33</a></div>'}
i.addEventListener('input',go)})();
var KC={get:function(){try{return JSON.parse(localStorage.getItem('kx_cart')||'[]')}catch(e){return []}},
set:function(c){try{localStorage.setItem('kx_cart',JSON.stringify(c))}catch(e){}KC.badge()},
add:function(id,t,p){var c=KC.get(),f=c.filter(function(x){return x.id==id})[0];if(f)f.q++;else c.push({id:id,t:t,p:p,q:1});KC.set(c);KC.flash()},
badge:function(){var b=document.getElementById('cartbtn'),c=KC.get(),n=0,s=0;c.forEach(function(x){n+=x.q;s+=x.q*parseFloat(String(x.p).replace(',','.'))});
if(b){b.style.display=n?'block':'none';b.textContent='Корзина: '+n+' шт · '+s.toFixed(2).replace('.',',')+' р.'}},
flash:function(){var b=document.getElementById('cartbtn');if(b){b.style.transform='scale(1.08)';setTimeout(function(){b.style.transform=''},200)}}};
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.add');if(!a)return;e.preventDefault();
KC.add(a.getAttribute('data-id'),a.getAttribute('data-t'),a.getAttribute('data-p'));a.textContent='✓ В корзине'});
KC.badge();
(function(){var g=document.getElementById('grid'),so=document.getElementById('sort'),st=document.getElementById('stock');if(!g||!so)return;
var cards=[].slice.call(g.children);function ap(){var v=so.value,only=st&&st.checked,l=cards.slice();
if(v=='pa')l.sort(function(a,b){return a.dataset.p-b.dataset.p});if(v=='pd')l.sort(function(a,b){return b.dataset.p-a.dataset.p});
g.innerHTML='';l.forEach(function(c){if(!only||c.dataset.s=='1')g.appendChild(c)})}so.onchange=ap;if(st)st.onchange=ap})();

;(()=> {
 const selector='.card img.ph-img, .prod img[src^="/img/"]';
 function fallback(img){
  if(!(img instanceof HTMLImageElement) || !img.matches(selector) ||
     !img.complete || img.naturalWidth || img.getAttribute('src')==='/kandix-no-photo.png') return;
  img.alt='Нет фото'+(img.alt?' — '+img.alt:'');
  img.removeAttribute('srcset');
  img.style.objectFit='contain';
  img.src='/kandix-no-photo.png';
 }
 document.addEventListener('error',e=>fallback(e.target),true);
 document.querySelectorAll(selector).forEach(fallback);
})();

;(()=>{
 const main=document.querySelector('main');
 if(!main||!/^\/(p|c)\//.test(location.pathname)||document.getElementById('k-sections'))return;
 const groups=[["Запчасти для ноутбуков",[["Клавиатуры ноутбуков","/c/klaviatury_noutbukov/"],["Матрицы ноутбуков","/c/matritsy_noutbukov/"],["Кулеры (вентиляторы) ноутбуков","/c/kulery_ventilyatory_noutbukov/"],["Петли ноутбуков","/c/petli_noutbukov/"],["Шлейфы матриц ноутбуков","/c/shleyfy_matrits_noutbukov/"]]],["Память и накопители",[["SSD HDD Optibay ноутбуков","/c/privody_hdd_ssd_optibay_noutbukov/"],["Память ноутбуков","/c/pamyat_noutbukov/"],["Флешки USB, MicroSD","/c/fleshki_microsd_1/"]]],["Запчасти для телефонов",[["Xiaomi (дисплеи, аккумуляторы, защитные стекла, чехлы, запчасти)","/c/xiaomi_moduli_zashchitnye_stekla_akkumulyatory/"],["Samsung (дисплеи, аккумуляторы, защитные стекла, чехлы, запчасти)","/c/samsung_moduli_akkumulyatory/"],["Apple iPhone (дисплеи, аккумуляторы, защитные стекла, чехлы, запчасти)","/c/apple_iphone_moduli_zashchitnye_stekla_akkumulyatory/"],["Huawei (дисплеи, аккумуляторы, защитные стекла, чехлы, запчасти)","/c/huawei_moduli_akkumulyatory/"],["Realme, Vivo, Oppo, Tecno, Infinix, ZTE, Meizu (модули, аккумуляторы, защитные стекла, запчасти)","/c/zte_moduli_akkumulyatory/"],["Nokia, Lenovo, LG, Sony, Alcatel (аккумуляторы, запчасти)","/c/nokia_akkumulyatory_dlya_telefonov/"],["Гидрогелевые защитные пленки для телефонов","/c/gidrogelevye_zashchitnye_plenki_dlya_telefonov/"]]],["Электронные компоненты",[["Разъемы ноутбуков, телефонов, планшетов, наушников, USB","/c/razemy_noutbukov_telefonov_planshetov_naushnikov_usb/"],["Микросхемы","/c/mikroskhemy/"],["Чипы BGA","/c/chipy_bga/"],["LED подсветка для ТВ","/c/led_podsvetka_dlya_tv/"],["Запчасти для игровых приставок Sony PlayStation","/c/zapchasti_pristavok_sony_playstation/"]]],["Аксессуары и кабели",[["Кабели - шнуры USB телефонов - планшетов","/c/kabeli_shnury_usb_telefonov_planshetov/"],["Переходники","/c/perekhodniki/"],["Наушники, колонки, аудио аксессуары","/c/besprovodnye_naushniki/"],["Полезные вещи","/c/poleznye_veshchi/"]]],["Инструменты и расходники",[["Инструмент","/c/instrument/"],["Расходные материалы для пайки и ремонта техники","/c/raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1/"],["Оборудование","/c/oborudovanie/"]]],["Питание и аккумуляторы",[["Аккумуляторные батареи для ноутбуков","/c/akkumulyatory_noutbukov/"],["Блоки питания ноутбуков","/c/bloki_pitaniya_noutbukov/"],["Универсальные аккумуляторы","/c/universalnye_akkumulyatory/"],["Шнуры блоков питания ноутбуков","/c/shnury_blokov_pitaniya_noutbukov/"],["Блоки питания (зарядки) телефонов - планшетов","/c/bloki_pitaniya_zaryadki_telefonov_planshetov/"]]]];
 const current=document.querySelector('main .crumbs a[href^="/c/"]');
 const path=location.pathname.startsWith('/c/')?location.pathname:current?.getAttribute('href')||'';
 const nav=document.createElement('nav');
 nav.id='k-sections';
 nav.setAttribute('aria-label','Разделы каталога');
 const box=document.createElement('details'),title=document.createElement('summary'),grid=document.createElement('div');
 title.textContent='Все категории';
 box.append(title,grid);
 for(const [name,items] of groups){
  const section=document.createElement('section'),heading=document.createElement('strong');
  heading.textContent=name;
  section.append(heading);
  for(const [label,url] of items){
   const link=document.createElement('a');
   link.href=url;
   link.textContent=label;
   if(path.startsWith(url)){
    link.setAttribute('aria-current','location');
    title.textContent='Все категории · '+name;
   }
   section.append(link);
  }
  grid.append(section);
 }
 nav.append(box);
 main.prepend(nav);
 nav.addEventListener('keydown',e=>{if(e.key==='Escape'){box.open=false;title.focus()}});
})();
