let mode='cards', focusDate=today
const asDay=d=>new Date(d+'T12:00:00Z')
function shift(d,n){
 const x=asDay(d)
 x.setUTCDate(x.getUTCDate()+n)
 return x.toISOString().slice(0,10)
}
function monthStart(d,n=0){
 const x=asDay(d)
 x.setUTCMonth(x.getUTCMonth()+n,1)
 return x.toISOString().slice(0,10)
}
const labelDate=(d,opts)=>asDay(d).toLocaleDateString('es-UY',{timeZone:'UTC',...opts})
function selectView(next,d=focusDate){
 mode=next
 focusDate=d
 day.value=''
 render()
}
function move(n){
 if(mode==='month')return monthStart(focusDate,n)
 return shift(focusDate,n*(mode==='week'?7:1))
}
function within(d){
 if(mode==='month')return d.slice(0,7)===focusDate.slice(0,7)
 if(mode==='week')return d>=focusDate&&d<=shift(focusDate,6)
 return d===focusDate
}
function calendar(all){
 const cards=mode==='cards'
 $('#views').hidden=false
 $('#heading').textContent=savedOnly?'Guardados':cards?'Cartelera':'Agenda'
 $('#home').classList.toggle('chosen',cards&&!savedOnly)
 $('#switch').classList.toggle('chosen',!cards&&!savedOnly)
 $('#switch').onclick=()=>{
  savedOnly=false
  selectView('week')
  jump()
 }
 const cal=$('#calendar')
 cal.replaceChildren()
 for(const btn of document.querySelectorAll('#views button')){
  const selected=btn.dataset.view===mode
  btn.classList.toggle('active',selected)
  btn.setAttribute('aria-pressed',selected)
  btn.onclick=()=>selectView(btn.dataset.view)
 }
 day.options[0].textContent=mode==='cards'?'Todas las fechas':'Ir a fecha…'
 if(mode==='day'&&[...day.options].some(o=>o.value===focusDate))day.value=focusDate
 if(mode==='cards')return false
 const visible=all.filter(e=>within(e.date.slice(0,10)))
 $('#count').textContent=visible.length
 const bar=add(cal,'div','','period')
 const title=mode==='month'?labelDate(focusDate,{month:'long',year:'numeric'}):
 mode==='week'?date(focusDate)+' – '+date(shift(focusDate,6)):labelDate(focusDate,{weekday:'long',day:'numeric',month:'long'})
 const heading=add(bar,'strong',title)
 heading.setAttribute('aria-live','polite')
 const controls=add(bar,'div')
 const prev=add(controls,'button','‹')
 prev.setAttribute('aria-label','Anterior')
 prev.disabled=mode==='month'?monthStart(focusDate)<=monthStart(today):focusDate<=today
 prev.onclick=()=>selectView(mode,move(-1)<today?today:move(-1))
 add(controls,'button','Hoy').onclick=()=>selectView('day',today)
 const next=add(controls,'button','›')
 next.setAttribute('aria-label','Siguiente')
 next.onclick=()=>selectView(mode,move(1))
 const group=d=>all.filter(e=>e.date.startsWith(d))
 function dateButton(parent,d,caption,cls){
  const button=add(parent,'button',caption,cls)
  button.disabled=d<today
  button.classList.toggle('now',d===today)
  button.setAttribute('aria-label',date(d)+', '+group(d).length+' eventos')
  button.onclick=()=>selectView('day',d)
  return button
 }
 if(mode==='month'){
  const grid=add(cal,'div','','month')
  for(const w of ['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'])add(grid,'div',w)
  const start=monthStart(focusDate)
  for(let i=0;i<(asDay(start).getUTCDay()+6)%7;i++)add(grid,'div')
  for(let d=start;d<monthStart(start,1);d=shift(d,1)){
   const n=group(d).length
   const cell=dateButton(grid,d,String(Number(d.slice(-2))),'cell')
   if(n){
    cell.classList.add('busy')
    add(cell,'span',n)
   }
  }
  add(cal,'p','El número en naranja indica cuántos eventos hay. Tocá la fecha para ver los horarios.','note')
 }else{
  const week=mode==='week'
  const strip=add(cal,'div','',week?'week':'strip')
  const start=week?focusDate:shift(focusDate,-3)
  for(let i=0;i<7;i++){
   const d=shift(start,i), column=add(strip,'div'), items=group(d)
   const chip=dateButton(column,d,d===today?'Hoy':date(d),'chip')
   if(!week&&focusDate===d)chip.classList.add('active')
   if(!week)continue
   if(!items.length)add(column,'p','Sin eventos','note')
   for(const e of items){
    const tile=add(column,'button','','gig')
    add(tile,'time',e.date.slice(11))
    add(tile,'strong',e.name)
    add(tile,'div',e.venue+' · '+e.zone)
    tile.onclick=()=>show(e)
   }
  }
  if(!week){
   for(const e of visible){
    const row=add(cal,'button','','slot')
    add(row,'time',e.date.slice(11))
    const info=add(row,'div')
    add(info,'strong',e.name)
    add(info,'div',e.venue+' · '+e.zone)
    add(row,'span',e.price||'Consultar precio')
    row.onclick=()=>show(e)
   }
  }
 }
 if(!visible.length){
  const empty=add(cal,'div','','empty')
  add(empty,'p','No hay eventos para esta selección.')
  if(all.length)add(empty,'button','Ver fechas disponibles').onclick=()=>selectView('cards')
  else add(empty,'button','Limpiar filtros').onclick=resetFilters
 }
 return true
}
function resetFilters(){
 kind='Todos'
 $('#ig').checked=false
 $('#free').checked=false
 zone.value=day.value=query.value=venue.value=''
 updateVenues()
 render()
}
render()
function openShared(){
 if(!location.hash.startsWith('#evento='))return
 const e=[...coast,...capital].find(item=>eventURL(item)===location.href)
 if(!e)return
 if(e.zone==='Montevideo'&&!include.checked){include.checked=true;region();render()}
 show(e)
}
window.addEventListener('hashchange',openShared)
openShared()
