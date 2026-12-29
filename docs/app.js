const $=s=>document.querySelector(s), modal=$('dialog'), zone=$('#zone'), day=$('#day'), query=$('input')
let savedOnly=false, saved=new Set()
try{saved=new Set(JSON.parse(localStorage.getItem('pm-favs')||'[]'))}catch{}
function idFor(e){return e.url+'|'+e.date.slice(0,10)}
function updateSaves(){
 const total=events.filter(e=>saved.has(idFor(e))).length
 $('#total').textContent=total
 $('#saved').setAttribute('aria-pressed',savedOnly)
}
function saveButton(parent,e){
 const b=add(parent,'button','','save')
 const key=idFor(e)
 function paint(){
  const yes=saved.has(key)
  b.replaceChildren($('.heart').cloneNode(true))
  b.setAttribute('aria-pressed',yes)
  b.setAttribute('aria-label',(yes?'Quitar de guardados: ':'Guardar: ')+e.name)
 }
 paint()
 b.onclick=()=>{
  if(saved.has(key))saved.delete(key)
  else saved.add(key)
  try{localStorage.setItem('pm-favs',JSON.stringify([...saved]))}catch{}
  paint()
  render()
 }
}
function jump(){
 $('#agenda').scrollIntoView({block:'start'})
}
$('#saved').onclick=()=>{
 savedOnly=!savedOnly
 resetFilters()
 selectView('cards')
 jump()
}
$('#home').onclick=()=>{
 savedOnly=false
 selectView('cards')
 jump()
}
$('#tonight').onclick=()=>{
 savedOnly=false
 resetFilters()
 selectView('day',today)
 jump()
}
const local=d=>d.toLocaleDateString('sv-SE',{timeZone:'America/Montevideo'})
const date=d=>new Date(d+'T12:00:00-03:00').toLocaleDateString('es-UY',{weekday:'short',day:'numeric',month:'short',timeZone:'America/Montevideo'}).replaceAll('.','')
const today=local(new Date()), events=window.agenda.events.filter(e=>e.date.slice(0,10)>=today)
for(const d of new Set(events.map(e=>e.date.slice(0,10))))day.add(new Option(d===today?'Hoy · '+date(d):date(d),d))
let kind='Todos'
const venue=$('#venue')
function updateVenues(){
 const selection=venue.value
 venue.replaceChildren(new Option('Todos los lugares',''))
 const places=[...new Set(events.filter(e=>!zone.value||e.zone===zone.value).map(e=>e.venue))].sort((a,b)=>a.localeCompare(b,'es'))
 for(const v of places)venue.add(new Option(v,v))
 if(places.includes(selection))venue.value=selection
}
updateVenues()
const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'')
function match(e){
 const text=clean([e.name,e.venue,e.zone,e.info,e.kind,e.destination,e.url.split('/').at(-1),e.zone==='Punta del Este'?'PDE':'',e.venue.includes('Atchugarry')?'MACA':''].join(' '))
 return query.value.trim().split(/\s+/).every(word=>text.includes(clean(word)))
}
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
 saveButton(a,e)
 poster(a,e)
 add(a,'time',when(e)+' · '+e.kind)
 if(e.end)add(a,'div','Finaliza a las '+e.end.slice(11)+(e.end.slice(0,10)!==e.date.slice(0,10)?' del día siguiente':''),'address')
 add(a,'h3',e.name)
 add(a,'div',e.venue+' · '+e.zone)
 if(e.info)add(a,'p',e.info)
 else add(a,'p',e.kind==='En vivo'?'Presentación en vivo en '+e.venue+'.':'Fiesta en '+e.venue+'.')
 if(e.detail)add(a,'p',e.detail)
 if(e.press){
  const ref=add(a,'a','Más en '+e.press[0]+' ↗','press')
  ref.href=e.press[1]
  ref.target='_blank'
  ref.rel='noopener'
 }
 if(e.stale)add(a,'p','Última consulta exitosa el '+e.stale+'. Confirmá los datos antes de salir.')
 if(e.provider||e.source)add(a,'div','Horario de '+(e.source||e.provider)+' · Hora de Uruguay','address')
 add(a,'strong',e.price||'Consultar precio')
 if(e.rate)add(a,'div',e.rate)
 add(a,'br')
 const route=add(a,'a','Cómo llegar ↗','route')
 route.href='https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent((e.venue==="Open Park"?"-34.9143708,-54.8770504":null)||e.destination||[e.venue,e.zone,'Maldonado, Uruguay'].join(', '))
 route.target='_blank'
 route.rel='noopener'
 if(e.destination)add(a,'div',e.destination,'address')
 add(a,'br')
 if(e.instagram){
  const ig=add(a,'a',e.post?'Ver publicación en Instagram ↗':'Instagram del organizador ↗','instagram')
  ig.href=e.instagram
  ig.target='_blank'
  ig.rel='noopener'
  add(a,'br')
 }
 if(e.url!==e.instagram){
 const label=e.source?'Ver en '+e.source:e.provider&&!e.ticket?'Ver en '+e.provider:e.url.includes('plandeleste.com')?'Ver en Plan del Este':e.url.includes('agendadeleste.com')?'Ver en Agenda del Este':e.url.includes('redtickets.uy')?'Ver entradas en RedTickets':'Ver en Ondapass'
 const link=add(a,'a',label+' ↗')
 link.href=e.url
 link.target='_blank'
 link.rel='noopener'
 }
 if(e.ticket){
  add(a,'br')
  const ticket=add(a,'a','Entradas en '+e.provider+' ↗')
  ticket.href=e.ticket
  ticket.target='_blank'
  ticket.rel='noopener'
 }
 modal.showModal()
 modal.scrollTop=0
}
function when(e){return date(e.date.slice(0,10))+' · '+e.date.slice(11)+' h'}
function render(){
 updateSaves()
 const list=$('#list')
 list.replaceChildren()
 for(const tab of document.querySelectorAll('#tabs button')){
  tab.classList.toggle('active',tab.textContent===kind)
  tab.setAttribute('aria-pressed',tab.textContent===kind)
  tab.onclick=()=>{kind=tab.textContent;render()}
 }
 const all=events.filter(e=>(!savedOnly||saved.has(idFor(e)))&&(!venue.value||venue.value===e.venue)&&(!$('#free').checked||e.price==='Gratis')&&(!$("#ig").checked||e.instagram)&&(kind==='Todos'||kind===e.kind)&&(!zone.value||zone.value===e.zone)&&match(e))
 if(calendar(all))return
 const matches=all.filter(e=>e.date.startsWith(day.value))
 $('#count').textContent=matches.length
 if(!matches.length){
  add(list,'p',savedOnly&&!Number($('#total').textContent)?'Tocá el corazón de un evento para guardarlo en este dispositivo.':'No hay fechas para esta selección.')
  add(list,'button','Ver toda la cartelera').onclick=()=>{savedOnly=false;resetFilters()}
 }
 for(const e of matches){
  const container=add(list,'div','','event'),card=add(container,'button','','card'),cover=add(card,'div','','cover')
  saveButton(container,e)
  poster(cover,e)
  add(cover,'strong',e.kind)
  const flag=add(cover,'div','','flag')
  add(flag,'span',e.date.slice(8,10))
  add(flag,'div',labelDate(e.date.slice(0,10),{month:'short'}).replace('.',''))
  const body=add(card,'div','','details')
  add(body,'time',labelDate(e.date.slice(0,10),{weekday:'long'})+'  /  '+e.date.slice(11)+' h')
  add(body,'h3',e.name)
  add(body,'p',e.venue+' · '+e.zone)
  add(add(body,'aside',e.price||'Consultar precio'),'span','↗')
  card.onclick=()=>show(e)
 }
}
$('#ig').onchange=$('#free').onchange=query.oninput=venue.onchange=render
zone.onchange=()=>{updateVenues();render()}
$('#clear').onclick=()=>{focusDate=today;resetFilters()}
day.onchange=()=>{
 if(mode==='cards'){focusDate=day.value||today;render()}
 else selectView(day.value?'day':'cards',day.value||today)
}
$('dialog button').onclick=()=>modal.close()
modal.onclick=e=>{if(e.target===modal)modal.close()}
$('footer').textContent='Hora de Uruguay · Última consulta '+new Date(window.agenda.updated).toLocaleString('es-UY',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Montevideo'})+'. Precios orientativos de las fuentes enlazadas en cada ficha. Confirmá horario, edad de ingreso y disponibilidad antes de salir.'
