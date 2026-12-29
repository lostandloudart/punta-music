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
const today=local(new Date())
const coast=window.agenda.events.filter(e=>e.date.slice(0,10)>=today)
const capital=(window.montevideo?.events||[]).filter(e=>e.date.slice(0,10)>=today)
const include=$('#mvd')
let events=coast
try{include.checked=localStorage.getItem('pm-mvd')==='yes'}catch{}
include.disabled=!capital.length
$('#extra').textContent=capital.length?'+'+capital.length:'Sin fechas'
function region(){
 const enabled=include.checked&&capital.length>0
 events=enabled?[...coast,...capital].sort((a,b)=>a.date.localeCompare(b.date)):coast
 const chosen=day.value
 day.replaceChildren(new Option('Todas las fechas',''))
 for(const d of new Set(events.map(e=>e.date.slice(0,10))))day.add(new Option(d===today?'Hoy · '+date(d):date(d),d))
 if([...day.options].some(x=>x.value===chosen))day.value=chosen
 const option=zone.querySelector('option[value="Montevideo"]')
 if(enabled&&!option)zone.add(new Option('Montevideo','Montevideo'))
 if(!enabled&&option){
  if(zone.value==='Montevideo')zone.value=''
  option.remove()
 }
 updateVenues()
}
include.onchange=()=>{
 try{localStorage.setItem('pm-mvd',include.checked?'yes':'no')}catch{}
 region()
 render()
}
let kind='Todos'
const venue=$('#venue')
function updateVenues(){
 const selection=venue.value
 venue.replaceChildren(new Option('Todos los lugares',''))
 const places=[...new Set(events.filter(e=>!zone.value||e.zone===zone.value).map(e=>e.venue))].sort((a,b)=>a.localeCompare(b,'es'))
 for(const v of places)venue.add(new Option(v,v))
 if(places.includes(selection))venue.value=selection
}
region()
const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'')
function match(e){
 const text=clean([e.name,e.venue,e.zone,e.info,e.genre,e.detail,e.kind,e.destination,e.url.split('/').at(-1),e.zone==='Punta del Este'?'PDE':e.zone==='Montevideo'?'MVD':'',e.venue.includes('Atchugarry')?'MACA':''].join(' '))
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
 parent.classList.add('artwork')
 parent.style.setProperty('--tilt', (Number(e.date.slice(8,10))%3-1)*13+'deg')
 if(!e.image.startsWith('https://'))return
 const img=add(parent,'img')
 img.loading='lazy'
 img.alt=''
 img.onload=()=>parent.classList.remove('artwork')
 img.onerror=()=>{parent.classList.add('artwork');img.remove()}
 img.src=e.image
}
function eventURL(e){
 const u=new URL(location.href)
 u.hash='evento='+encodeURIComponent(idFor(e))
 return u.href
}
function downloadCalendar(e){
 const stamp=d=>new Date(d).toISOString().replace(/[-:]/g,'').slice(0,15)+'Z'
 const escape=s=>s.replaceAll('\\','\\\\').replaceAll(';','\\;').replaceAll(',','\\,').replace(/\r?\n/g,'\\n')
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Punta Music//Agenda//ES','BEGIN:VEVENT',
 'UID:'+encodeURIComponent(idFor(e))+'@punta-music','DTSTAMP:'+stamp(Date.now()),'DTSTART:'+stamp(e.date+':00-03:00')]
 if(e.end&&e.end>e.date)lines.push('DTEND:'+stamp(e.end+':00-03:00'))
 lines.push('SUMMARY:'+escape(e.name),'LOCATION:'+escape(e.destination||e.venue+', '+e.zone+', Uruguay'),'DESCRIPTION:'+escape([e.info,e.rate,e.ticket||e.url].filter(Boolean).join('\n')),'URL:'+eventURL(e),'END:VEVENT','END:VCALENDAR')
 const file=new Blob([lines.join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'})
 const link=document.createElement('a')
 link.href=URL.createObjectURL(file)
 link.download=clean(e.name).slice(0,50)+'.ics'
 link.click()
 setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
function show(e){
 const a=$('article')
 a.replaceChildren()
 saveButton(a,e)
 const grid=add(a,'div','','sheet')
 const visual=add(grid,'div','','visual')
 poster(visual,e)
 const signature=$('.brand').cloneNode(true)
 signature.classList.add('signed')
 visual.append(signature)
 const content=add(grid,'div','','copy')
 const dateLabel=labelDate(e.date.slice(0,10),{weekday:'long',day:'numeric',month:'long',year:'numeric'})
 add(content,'time',e.kind+(e.format?'  /  '+e.format:''))
 const name=add(content,'h3',e.name)
 name.id='eventName'
 modal.setAttribute('aria-labelledby',name.id)
 if(e.genre)add(content,'div',e.genre,'muted')
 const facts=add(content,'div','','facts')
 function fact(label,value,detail){
  const item=add(facts,'div')
  add(item,'small',label)
  add(item,'strong',value)
  if(detail)add(item,'div',detail,'muted')
 }
 const crosses=e.end&&e.end.slice(0,10)!==e.date.slice(0,10)
 const interval=e.end?' a '+e.end.slice(11)+(crosses?' del día siguiente':''):''
 fact('Fecha y hora',dateLabel,e.date.slice(11)+interval+' · Hora de Uruguay')
 fact('Lugar',e.venue+' · '+e.zone,e.destination&&!e.destination.startsWith(e.venue+', '+e.zone)?e.destination:'')
 fact('Entrada',e.price||'Consultar precio',e.rate)
 function external(parent,text,url,cls){
  const link=add(parent,'a',text+' ↗',cls)
  link.href=url
  link.target='_blank'
  link.rel='noopener noreferrer'
 }
 const actions=add(content,'div','','actions')
 const source=e.source||(/redtickets/.test(e.url)?'RedTickets':/ondapass/.test(e.url)?'Ondapass':/plandeleste/.test(e.url)?'Plan del Este':/agendadeleste/.test(e.url)?'Agenda del Este':e.provider||'Instagram')
 const isSeller=e.ticket||['RedTickets','Venti','Entraste','Tickantel'].includes(source)
 external(actions,isSeller&&e.price!=='Agotado'?'Ver entradas':'Ver anuncio',e.ticket||e.url,'primary')
 const destination=e.venue==='Open Park'?'-34.9143708,-54.8770504':e.destination||[e.venue,e.zone,'Maldonado, Uruguay'].join(', ')
 external(actions,'Cómo llegar','https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(destination),'route')
 const extras=add(content,'div','','extras')
 add(extras,'button','+ Calendario').onclick=()=>downloadCalendar(e)
 const share=add(extras,'button','Compartir ↗')
 share.onclick=async()=>{
  const url=eventURL(e)
  try{
   if(navigator.share)return await navigator.share({title:e.name,text:e.name+' · '+when(e),url})
   await navigator.clipboard.writeText(url)
   share.textContent='Enlace copiado'
  }catch(err){if(err.name!=='AbortError')prompt('Copiá el enlace de la ficha',url)}
 }
 if(e.info||e.detail){
  add(content,'h4',e.format?'Sobre el artista':'Sobre el evento')
  if(e.info)add(content,'p',e.info)
  if(e.format)add(content,'h4','Qué esperar del set')
  if(e.detail)add(content,'p',e.detail)
 }
 if(e.practical?.length){
  const tips=add(content,'div','','tips')
  add(tips,'h4','Antes de ir')
  const ul=add(tips,'ul')
  for(const item of e.practical)add(ul,'li',item)
 }
 if(e.stale)add(content,'p','Última consulta exitosa el '+e.stale+'. Confirmá los datos antes de salir.')
 const sources=add(content,'div','','sources')
 add(sources,'small','Fuentes y enlaces')
 external(sources,source,e.url)
 if(e.ticket)external(sources,e.provider,e.ticket)
 if(e.press)external(sources,e.press[0],e.press[1])
 if(e.instagram&&e.instagram!==e.url)external(sources,e.post?'Publicación de Instagram':'Instagram del organizador',e.instagram)
 const more=events.filter(other=>other.venue===e.venue&&other.zone===e.zone&&other.date>e.date).slice(0,3)
 if(more.length){
  add(content,'h4','Próximas fechas en '+e.venue)
  for(const next of more)add(content,'button',when(next)+' · '+next.name+' ↗','related').onclick=()=>show(next)
 }
 if(!modal.open)modal.showModal()
 else modal.querySelector('button').focus({preventScroll:true})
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
  add(cover,'strong',e.kind+(e.zone==='Montevideo'?' · MVD':''))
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
modal.onclose=()=>{if(location.hash.startsWith('#evento='))history.replaceState(null,'',location.pathname+location.search)}
modal.onclick=e=>{if(e.target===modal)modal.close()}
$('#signature').append($('.brand').cloneNode(true))
$('#updated').textContent='Hora de Uruguay · Última consulta '+new Date(window.agenda.updated).toLocaleString('es-UY',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Montevideo'})+'. Precios orientativos de las fuentes enlazadas en cada ficha. Confirmá horario, edad de ingreso y disponibilidad antes de salir.'
