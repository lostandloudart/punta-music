const $=s=>document.querySelector(s), modal=$('dialog'), zone=$('#zone'), day=$('#day'), query=$('input')
for(let r=65;r<170;r+=5){
 const c=document.createElementNS('http://www.w3.org/2000/svg','circle')
 for(const [k,v] of Object.entries({cx:250,cy:179,r,fill:'none',stroke:'#ff865b','stroke-width':r%25?1:2})) c.setAttribute(k,v)
 $('#grooves').append(c)
}
const local=d=>d.toLocaleDateString('sv-SE',{timeZone:'America/Montevideo'})
const date=d=>new Date(d+'T12:00:00-03:00').toLocaleDateString('es-UY',{weekday:'short',day:'numeric',month:'short',timeZone:'America/Montevideo'}).replaceAll('.','')
const today=local(new Date()), events=window.agenda.events.filter(e=>e.date.slice(0,10)>=today)
for(const d of new Set(events.map(e=>e.date.slice(0,10))))day.add(new Option(d===today?'Hoy · '+date(d):date(d),d))
let kind='Todos'
const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
function add(parent,tag,value,cls){
 const el=document.createElement(tag)
 el.textContent=value||''
 if(cls)el.className=cls
 parent.append(el)
 return el
}
function poster(parent,e){
 if(!e.image.startsWith('https://'))return
 const img=add(parent,'img')
 img.loading='lazy'
 img.alt=''
 img.onerror=()=>img.remove()
 img.src=e.image
}
function show(e){
 const a=$('article')
 a.replaceChildren()
 poster(a,e)
 add(a,'time',when(e)+' · '+e.kind)
 add(a,'h3',e.name)
 add(a,'div',e.venue+' · '+e.zone)
 add(a,'p',e.info)
 add(a,'strong',e.price||'Consultar precio')
 if(e.rate)add(a,'div',e.rate)
 add(a,'br')
 if(e.instagram){
  const ig=add(a,'a',e.post?'Ver publicación en Instagram ↗':'Instagram del organizador ↗','instagram')
  ig.href=e.instagram
  ig.target='_blank'
  ig.rel='noopener'
  add(a,'br')
 }
 if(e.url===e.instagram)return
 const label=e.url.includes('plandeleste.com')?'Ver en Plan del Este':e.url.includes('agendadeleste.com')?'Ver en Agenda del Este':e.url.includes('redtickets.uy')?'Ver entradas en RedTickets':'Ver entradas en Ondapass'
 const link=add(a,'a',label+' ↗')
 link.href=e.url
 link.target='_blank'
 link.rel='noopener'
 modal.showModal()
 modal.scrollTop=0
}
function when(e){return date(e.date.slice(0,10))+' · '+e.date.slice(11)+' h'}
function render(){
 const list=$('#list')
 list.replaceChildren()
 for(const tab of document.querySelectorAll('#tabs button')){
  tab.classList.toggle('active',tab.textContent===kind)
  tab.setAttribute('aria-pressed',tab.textContent===kind)
  tab.onclick=()=>{kind=tab.textContent;render()}
 }
 const all=events.filter(e=>(!$("#ig").checked||e.instagram)&&(kind==='Todos'||kind===e.kind)&&(!zone.value||zone.value===e.zone)&&clean([e.name,e.venue,e.zone,e.info].join(' ')).includes(clean(query.value.trim())))
 if(calendar(all))return
 const matches=all.filter(e=>e.date.startsWith(day.value))
 $('#count').textContent=matches.length
 if(!matches.length){
  add(list,'p','No hay fechas para esta selección.')
  add(list,'button','Ver toda la agenda').onclick=()=>{kind='Todos';$('#ig').checked=false;zone.value=day.value=query.value='';render()}
 }
 for(const e of matches){
  const card=add(list,'button','','card'),cover=add(card,'div','','cover')
  poster(cover,e)
  add(cover,'strong',e.kind)
  const body=add(card,'div','','details')
  add(body,'time',when(e))
  add(body,'h3',e.name)
  add(body,'p',e.venue+' · '+e.zone)
  add(add(body,'aside',e.price||'Consultar precio'),'span','↗')
  card.onclick=()=>show(e)
 }
}
$('#ig').onchange=query.oninput=zone.onchange=render
day.onchange=()=>day.value?selectView('day',day.value):selectView('cards')
$('dialog button').onclick=()=>modal.close()
modal.onclick=e=>{if(e.target===modal)modal.close()}
$('footer').textContent='Hora de Uruguay · Última consulta '+new Date(window.agenda.updated).toLocaleString('es-UY',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Montevideo'})+'. Precios orientativos de Ondapass, RedTickets y Plan del Este. Confirmá horario, edad de ingreso y disponibilidad antes de salir.'
