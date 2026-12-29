"""Contrastar horarios y tarifas con las fichas públicas de las ticketeras."""
import concurrent.futures, datetime as dt, json, re
from pathlib import Path
from instagram import get, norm, tz, today

destinations={
 'Open Park':'Open Park, La Barra, Maldonado, Uruguay',
 'La 104':'Ruta 104 km 3,5, Manantiales, Uruguay',
 'Ferona':'Ferona, 588R+MG7 Albatros, La Juanita, José Ignacio, Uruguay',
 'Pueblo Narakan':'Pueblo Narakan, Juan Díaz de Solís 678, Punta del Este, Uruguay',
 'Narbona':'Narbona, Camino de la Vid, Maldonado, Uruguay',
 'Centro de Convenciones':'Centro de Convenciones de Punta del Este, Av. Pedragosa Sierra y Aparicio Saravia, Uruguay',
 'Aguaverde':'Aguaverde Wine Lodge, Camino del Cerro Eguzquiza km 7, Maldonado, Uruguay',
 'Barco Oceanía':'Puerto de Punta del Este, Maldonado, Uruguay',
 'Medellin Polo':'Medellín Polo Club, Ruta 10 km 176, Maldonado, Uruguay',
 'El bosque':'Ruta 10 km 169, Maldonado, Uruguay',
 'Rock & Roll':'Parada 8, Playa Brava, Punta del Este, Uruguay',
 'HUMA':'The Grand Hotel, Punta del Este, Uruguay',
 'Jean Clevers':'Parque Hotel Jean Clevers, Punta del Este, Uruguay',
 'Montoya':'Playa Montoya, La Barra, Maldonado, Uruguay',
 'OAK':'Oak Club, La Barra, Maldonado, Uruguay',
 'Manantiales Beach':'Playa Manantiales, Maldonado, Uruguay'
}
def place(v):
    if 'Atchugarry' in v:return 'Museo de Arte Contemporáneo Atchugarry, Ruta 104 km 4,5, Manantiales, Uruguay'
    return next((value for key,value in destinations.items() if v.lower().startswith(key.lower())),v)
def parse(u):
    s=get(u)
    for raw in re.findall(r'application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
        d=json.loads(raw)
        if not isinstance(d,dict) or not d.get('startDate') or not d.get('location'):continue
        t=dt.datetime.fromisoformat(d['startDate'].replace('Z','+00:00'))
        if not t.tzinfo:continue
        date=t.astimezone(tz).isoformat()[:16]
        if date[:10]<today:continue
        v=d['location'].get('name','').strip()
        slug=u.split('/')[-1]
        if not v and slug.startswith(('blavicio','farrazo-punta')):v='Open Park'
        if not v and slug in ('nye-en-soho','imanol-theic-3012'):v='Soho'
        venues={'open park':('Open Park','La Barra'),'104':('La 104','Manantiales'),'ferona':('Ferona La Juanita','José Ignacio'),'playa montoya':('Montoya','La Barra'),'soho':('Soho, Punta del Este','Punta del Este'),'el bosque':('El bosque','Punta del Este'),'narbona':('Narbona','Manantiales'),'aguaverde wine lodge':('Aguaverde Wine Lodge','La Barra'),'medellin polo':('Medellin Polo Club & Cabalgatas','Punta del Este'),'museo de arte contemporáneo atchugarry':('Fundación Atchugarry','Manantiales')}
        match=next((val for k,val in venues.items() if v.lower().startswith(k)),None)
        if not match:continue
        venue,zone=match
        provider='Venti' if 'venti.live' in u else 'Entraste'
        offer=d.get('offers') or {}
        if provider=='Venti' and offer.get('priceCurrency')=='ARS':continue
        image=d.get('image','')
        if isinstance(image,list):image=image[-1] if image else ''
        name=d['name']
        kind='Fiestas'
        info='Consultá la programación y las condiciones de ingreso en '+provider+'.'
        if re.search('vinocio|nico-bereciartua|gustocks',slug):kind='En vivo'
        announced=re.search(r'\b(\d{2})/(\d{2})\b',name)
        if announced and announced[1]+'/' +announced[2]!=t.astimezone(tz).strftime('%d/%m'):
            print('Revisar fecha contradictoria',name,date)
            return
        if venue.startswith('Ferona') and slug not in ('daltonica','a-o-nuevo-en-ferona'):kind='DJs' if 'mr-koolt' in slug else 'En vivo'
        if 'vinocio' in slug:info='El dúo argentino Vinocio cruza soul, jazz y hip hop en un formato íntimo.'
        if 'nico-bereciartua' in slug:info='El guitarrista argentino Nico Bereciartúa combina blues y rock de raíces estadounidenses.'
        if 'argy' in slug:kind,info='DJs','El productor griego Argy presenta su selección de techno melódico en Open Park.'
        if 'bresh' in slug:info='La fiesta Bresh trae una selección de pop, reguetón y clásicos de pista a Open Park.'
        e=dict(url=u,provider=provider,date=date,name=name,venue=venue,zone=zone,kind=kind,price='',image=image,info=info)
        if d.get('endDate'):
            end=dt.datetime.fromisoformat(d['endDate'].replace('Z','+00:00')).astimezone(tz).isoformat()[:16]
            if end>date:e['end']=end
        if 'Cancelled' in d.get('eventStatus',''):e['cancelled']=True
        if 'SoldOut' in offer.get('availability',''):e['price']='Agotado'
        if provider=='Entraste' and not e['price']:
            text=s.replace(chr(92)+'"','"')
            marker='"ticket_types":'
            if marker in text:
                rows=json.JSONDecoder().raw_decode(text.split(marker,1)[1])[0]
                available=[r for r in rows if r.get('status')=='ACTIVE' and not r.get('is_sold_out') and r.get('available_quantity',0)>0 and r.get('price',0)>0 and r.get('min_per_order',1)==1 and r.get('sell_in_multiples_of',1)==1 and not r.get('required_subscription_plans') and not any(p.get('is_restriction') for p in r.get('promotions',[])) and not re.search('parking|traslado|estacionamiento|canje|2x1|descuento|combo|pack|[0-9]x[0-9]|mesa|bus |santander|itau',r['name'],re.I)]
                if available:
                    r=min(available,key=lambda x:x['price'])
                    currency=r.get('currency') or offer.get('priceCurrency')
                    if currency in ('USD','UYU'):
                        e.update(price='Desde '+('US$ ' if currency=='USD' else '$ ')+str(r['price']),rate=r['name'])
        return e
def reconcile(events,e):
    if not e:return
    def same(x):
        return place(x['venue'])==place(e['venue']) and x['date'][:10]==e['date'][:10] and (x['date']==e['date'] or norm(e['name']).startswith(norm(x['name'])[:6]) or norm(x['name']).startswith(norm(e['name'])[:6]))
    x=next((x for x in events if same(x)),None)
    if e.get('cancelled'):
        if x:events.remove(x)
        return
    if not x:
        events.append(e)
        return
    if x['url'].startswith('https://redtickets.uy/'):return
    if x['date']!=e['date']:print('Cambio de hora',x['name'],x['date'],e['date'])
    x.update(ticket=e['url'],provider=e['provider'],date=e['date'])
    if e.get('end'):x['end']=e['end']
    if e['price'] or e['provider']=='Entraste':
        x['price']=e['price']
        x.pop('rate',None)
        if e.get('rate'):x['rate']=e['rate']
    elif x['price']:x['rate']='Precio de referencia de la agenda. Confirmá en Venti.'
def main():
    path=Path('docs/events.js')
    data=json.loads(path.read_text().split('=',1)[1])
    events=data['events']
    for host in ['app.entraste.com','venti.live']:
        if host=='app.entraste.com':
            links=re.findall('<loc>(https://app.entraste.com/events/[^<]+)',get('https://app.entraste.com/sitemap.xml'))
        else:
            links=re.findall("<loc>(https://venti.live/evento/[^<]+)",get("https://venti.live/sitemap.xml"))
            links=[u for u in links if re.search('pde|punta-del-este|jose-ignacio|ferona|manantiales|la-barra|narbona|my-tribe|daltonica|artbat|arcana|medellin|franky-rizardo|hot-since|collage|montoya|cedres|gustocks|chinwezz|mono-roots|joaco-burgos$|benicio-catalina|anita-alvarez-de-toledo|mr-koolt|palta-and-the-moods|colectivo-obligado|/pow$|/s$',u,re.I)]
        hits=0
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            for j in [pool.submit(parse,u) for u in links]:
                try:e=j.result()
                except Exception as err:print('Ficha omitida',err);continue
                if e:hits+=1
                reconcile(events,e)
        print(host,hits)
        if not links:raise ValueError(host)
    for e in events:
        destination=place(e['venue'])
        if destination!=e['venue']:e['destination']=destination
    events.sort(key=lambda x:x['date'])
    path.write_text('window.agenda='+json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
