import {chromium} from 'playwright'
import fs from 'node:fs'
const file='docs/events.js'
const data=JSON.parse(fs.readFileSync(file,'utf8').slice('window.agenda='.length))
const browser=await chromium.launch({channel:'chrome'})
const queue=data.events.filter(e=>e.url.startsWith('https://redtickets.uy/'))
async function worker(){
 while(queue.length){
  const e=queue.shift()
  const p=await browser.newPage()
  try{
   await p.goto(e.url,{waitUntil:'domcontentloaded',timeout:25000})
   await p.waitForFunction(()=>/\((?:U\$S|US\$|USD|\$)\s*\d/.test(document.body.innerText),null,{timeout:9000})
   const rows=(await p.innerText('body')).split('\n')
   const options=[]
   for(const row of rows){
    const m=row.match(/^(.*?)\s*\((U\$S|US\$|USD|\$)\s*([\d.]+)(?:,00)?\)/)
    if(!m||/%|amigos |parking|estacionamiento|traslado|club el pa.s|2x1|beneficio|exclusiv|socio|santander|prex|agotad|canje|descuento|itau|itaú|promo|prevent[a] exclusiva/i.test(row))continue
    const value=Number(m[3].replace(/\.(?=\d{3}\b)/g,''))
    if(value>0)options.push({label:m[1],currency:m[2],value})
   }
   if(!options.length||new Set(options.map(o=>o.currency)).size>1)continue
   const min=options.sort((a,b)=>a.value-b.value)[0]
   e.price='Desde '+min.currency+' '+min.value.toLocaleString('es-UY')
   e.rate=min.label
   console.log(e.name,e.price,e.rate)
  }catch(err){console.log('Sin precio',e.name,err.message.slice(0,120))}
  finally{await p.close()}
 }
}
await Promise.all([worker(),worker()])
await browser.close()
fs.writeFileSync(file,'window.agenda='+JSON.stringify(data,null,2))
