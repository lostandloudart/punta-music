"""Agenda opcional de Montevideo. Solo fechas y salas identificadas."""
import concurrent.futures, datetime as dt, html, json, re
from pathlib import Path
from instagram import get, today, tz, norm

file=Path('docs/montevideo.js')
base='https://uruguayenvacaciones.com'
end='2027-03-31'
def discover():
    urls={}
    for category in ['M%C3%BAsica','Fiestas%20y%20festivales']:
        page=get(base+'/cartelera?depto=Montevideo&tipo='+category)
        for card in re.findall('<article class="flyer">(.*?)</article>',page,re.S):
            link=re.search('href="(/cartelera/evento/[^"]+)',card)
            if not link or re.search('cena-de-|almuerzo-|carnaval-de-las-promesas|apocalipsync',link[1]):continue
            if any(m in card for m in ['de abril','de mayo','de junio','de julio','de agosto','de setiembre','de octubre','de noviembre']):continue
            urls[base+link[1]]=category.startswith('Fiestas')
    return urls

def parse(url,party):
    for raw in re.findall(r'application/ld\+json"[^>]*>(.*?)</script>',get(url),re.S):
        d=json.loads(raw)
        if d.get('@type')!='Event' or not d.get('eventStatus','').endswith('Scheduled'):continue
        if not re.search(r'T\d\d:\d\d',d['startDate']):continue
        date=dt.datetime.fromisoformat(d['startDate'].replace('Z','+00:00')).astimezone(tz).isoformat()[:16]
        if not today<=date[:10]<=end:continue
        loc=d['location']
        venue=html.unescape(loc['name']).split(' (')[0]
        if loc['address'].get('addressLocality')!='Montevideo' or norm(venue) in ('montevideo','montevideodepartamentodemontevideo','rambla','hangar33','') or 'confirmar' in venue.lower():continue
        if 'Canario' in venue:venue='Anfiteatro Canario Luna'
        if 'Tablado' in venue and 'mayo' in venue.lower():venue='Tablado Primero de Mayo'
        name=html.unescape(d['name']).strip()
        if re.search('noct$|hirax',name,re.I):continue # horas de la cartelera pendientes de corroborar
        kind='Fiestas' if party or re.search('recibimos|previa del año|año nuevo en el club',name,re.I) else 'En vivo'
        if re.search('tablado|llamadas|cyranos|doña bastarda|tabladito',name,re.I):kind='En vivo'
        if re.search('no sleep club|404 new year',name,re.I):kind='DJs'
        offer=d.get('offers') or {}
        price=str(offer.get('price',''))
        fee=''
        if re.fullmatch(r'\d+(?:\.\d+)?',price) and offer.get('priceCurrency') in ('USD','UYU'):
            fee='Gratis' if not float(price) else 'Desde '+('US$ ' if offer['priceCurrency']=='USD' else '$ ')+price
        e=dict(name=name,date=date,venue=venue,zone='Montevideo',destination=venue+', Montevideo, Uruguay',image=d.get('image') or '',url=url,source='Uruguay en Vacaciones',price=fee,kind=kind,info='')
        if fee and fee!='Gratis':e['rate']='Referencia publicada por Uruguay en Vacaciones'
        ticket=html.unescape(offer.get('url') or '')
        for domain,provider in [('redtickets.uy','RedTickets'),('tickantel.com.uy','Tickantel'),('passline.com','Passline')]:
            if ticket.startswith(('https://'+domain+'/','https://www.'+domain+'/')):
                e.update(ticket=ticket,provider=provider)
        return e

def antel(url):
    raw=get(url)
    title=re.search(r'<title>([^|<]+)',raw)
    img=re.search(r'property="og:image" content="([^"]+)',raw)
    out=[]
    for row in re.findall(r'<li id="showing_.*?</li>',raw,re.S):
        date=re.search(r'm-date__day">(\d+).*?m-date__month">(\w+).*?m-date__year">(\d+).*?time cell">\s*(\d\d?:\d\d)',row,re.S)
        if not date or not title:continue
        month='ene feb mar abr may jun jul ago sep oct nov dic'.split().index(date[2].lower()[:3].replace('set','sep'))+1
        stamp=f'{date[3]}-{month:02}-{int(date[1]):02}T{date[4].zfill(5)}'
        if not today<=stamp[:10]<=end:continue
        ticket=re.search('href="(https://tickantel.com.uy/[^"]+)',row)
        e=dict(name=html.unescape(title[1]).strip(),date=stamp,venue='Antel Arena',zone='Montevideo',destination='Antel Arena, Montevideo, Uruguay',image=img[1] if img else '',url=url,source='Antel Arena',price='',kind='En vivo',info='')
        if ticket:e.update(ticket=html.unescape(ticket[1]),provider='Tickantel')
        out.append(e)
    return out

def build():
    urls=discover()
    events={}
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for j in [pool.submit(parse,u,p) for u,p in urls.items()]:
            try:e=j.result()
            except Exception as exc:print(exc);continue
            if not e:continue
            key=(e['date'],norm(e['venue']))
            if key not in events or e['price']:events[key]=e
        try:official=sorted(set(re.findall('href="(https://www.antelarena.com.uy/events/detail/[^"]+)',get('https://www.antelarena.com.uy/events'))))
        except Exception as exc:print(exc);official=[]
        for job in [pool.submit(antel,u) for u in official]:
            try:items=job.result()
            except Exception as exc:print(exc);continue
            for e in items:
                key=(e['date'],norm(e['venue']))
                old=events.get(key,{})
                if old:
                    e.update(price=old['price'],image=old['image'] or e['image'])
                    if e['price']:e['rate']='Referencia publicada por Uruguay en Vacaciones'
                events[key]=e
    return sorted(events.values(),key=lambda e:e['date'])

def save(events):
    notes=json.loads(Path('capital_notes.json').read_text())
    for e in events:
        e['info']=next((text for k,text in notes.items() if norm(k) in norm(e['name'])),e['info'])
    file.write_text('window.montevideo='+json.dumps(dict(updated=today,events=events),ensure_ascii=False,indent=2))
if __name__=='__main__':
    events=build()
    if file.exists():
        old=json.loads(file.read_text().split('=',1)[1])
        active=[e for e in old['events'] if e['date'][:10]>=today]
        if len(events)<len(active)*.6:raise SystemExit('Revisar fuentes de Montevideo')
    save(events)
