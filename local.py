"""Carteleras regionales y notas de prensa seleccionadas."""
import re,json,concurrent.futures
from pathlib import Path
from datetime import datetime
from instagram import get, today, tz, zones, norm
from tickets import place

def links():
    base='https://uruguayenvacaciones.com'
    for n in range(1,5):
        raw=get(base+'/cartelera?depto=Maldonado&tipo=M%C3%BAsica&pagina='+str(n))
        for card in re.findall('<article class="flyer">(.*?)</article>',raw,re.S):
            z=re.search('flyer__wtxt">([^<]+)',card)
            href=re.search('href="(/cartelera/evento/[^"]+)',card)
            if z and href and any(x in z[1] for x in zones) and not re.search('confirmar|candlelight|Punta Ballena|hot-since|my-tribe|k-onga|martin|michael-bibi|corona-sunset|placido|sasha-|mariano-mellino',card,re.I):
                yield base+href[1]
        if 'pagina='+str(n+1)+'"' not in raw:break
    for u in re.findall('<loc>(https://puntavibe.com/eventos/[^<]+)',get('https://puntavibe.com/sitemap.xml')):
        if u[-10:]>=today and re.search('deep-house-bible|primero-sol|yacht-party-bye|spoy-nye|close-x-festa|after-hour-power|fronteo-yacht|club-jueves|la-tm-pde|playme-summer|festival-branca|bob-moses|club-house-pde|picheo-808|loka-open|mareo-open|latm-|exodus-|epic-nye|front[e]o|omnia-budha|salvaje-|banda-|festival-de-|en-vivo-',u):yield u

def parse(u):
    vibe='puntavibe' in u
    for raw in re.findall(r'application/ld\+json"[^>]*>(.*?)</script>',get(u),re.S):
        parsed=json.loads(raw)
        for d in parsed if isinstance(parsed,list) else [parsed]:
            if d.get('@type')!='Event' or not d.get('eventStatus','').endswith('Scheduled'):continue
            loc=d['location']
            zone=loc['address'].get('addressLocality')
            venue=loc['name']
            if zone not in zones or 'T' not in d['startDate'] or re.search('confirmar|TBA|a definir|^Punta del Este$',venue,re.I):continue
            if venue=='Narakan':venue='Pueblo Narakan'
            if venue.startswith('Narbona'):zone='Manantiales'
            date=datetime.fromisoformat(d['startDate'].replace('Z','+00:00')).astimezone(tz).isoformat()[:16]
            if date[:10]<today:continue
            name=d['name']
            if 'Dominic' in name.upper().title():name='Dominic Miller · Diana'
            offer=d.get('offers') or {}
            price=offer.get('price')
            if isinstance(price,str) and re.fullmatch(r'\d+(?:\.\d+)?',price):price=float(price) if '.' in price else int(price)
            fee=''
            if isinstance(price,(int,float)) and offer.get('priceCurrency') in ('USD','UYU'):
                fee=('US$ ' if offer['priceCurrency']=='USD' else '$ ')+str(price) if price else 'Gratis'
            image=d.get('image','')
            names=d.get('performer',[])
            lineup=', '.join(x['name'] for x in names if x.get('name')) if isinstance(names,list) else ''
            e=dict(url=u,name=name,venue=venue,zone=zone,date=date,image=image[0] if isinstance(image,list) and image else image or '',kind='Fiestas' if vibe else 'En vivo',price=fee,source='Punta Vibe' if vibe else 'Uruguay en Vacaciones',info='En la programación figuran '+lineup+'.' if lineup else '')
            if 'Narbona' in venue or venue=='Pueblo Narakan':e['destination']=place(venue)
            if fee and fee!='Gratis':e['rate']='Precio de referencia de '+e['source']
            if d.get('endDate') and 'T' in d['endDate']:
                end=datetime.fromisoformat(d['endDate'].replace('Z','+00:00')).astimezone(tz).isoformat()[:16]
                if end>date and not end.endswith('00:00'):e['end']=end
            ticket=offer.get('url','')
            if re.match(r'https://(?:www\.)?(redtickets\.uy|passline\.com|venti\.live|app\.entraste\.com|ingresse\.com)/',ticket):
                e.update(ticket=ticket,provider=ticket.split('/')[2].removeprefix('www.').removeprefix('app.').split('.')[0].title())
            return e

def main():
    path=Path('docs/events.js')
    data=json.loads(path.read_text().split('=',1)[1])
    events=data['events']
    urls=[]
    try:
        for url in links():urls.append(url)
    except Exception as err:print(err)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for job in [pool.submit(parse,u) for u in dict.fromkeys(urls)]:
            try:e=job.result()
            except Exception as err:print(err);continue
            if not e:continue
            if any(x['date']==e['date'] and (place(x['venue'])[:8]==place(e['venue'])[:8] or norm(x['name'])[:5]==norm(e['name'])[:5] or norm(x['venue'])[:4]==norm(e['venue'])[:4]) for x in events):continue
            events.append(e)
    if today<='2027-01-02' and not any('Ritual de la Ballena' in e['name'] for e in events):
        events.append(dict(date='2027-01-02T20:30',name='Ritual de la Ballena',venue='Piedra del Chileno',zone='Punta del Este',destination='Parada 42, Playa Mansa, Maldonado, Uruguay',price='Gratis',kind='DJs',info='Festival al aire libre en la parada 42 de la Mansa. La electrónica se mezcla con percusión y vientos en vivo. A las 21:30 se presenta Nikko Art Music.',image='',url='https://www.puntanews.com.uy/reunir-miles-personas-debut',source='Punta News'))
    events.sort(key=lambda e:e['date'])
    path.write_text('window.agenda='+json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
