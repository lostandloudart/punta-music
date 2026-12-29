"""Sumar anuncios públicos y perfiles de los organizadores a la agenda."""
import concurrent.futures, datetime as dt, json, re, subprocess, unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo

tz=ZoneInfo('America/Montevideo')
today=dt.datetime.now(tz).date().isoformat()
zones=['Punta del Este','La Barra','Manantiales','José Ignacio']
post=r'https://(?:www\.)?instagram\.com/(?:[\w.]+/)?(?:p|reel)/[\w-]+/?'
profile=r'https://(?:www\.)?instagram\.com/[\w.]+/?'
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','18','--retry','1',url]).decode()
def norm(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()))
def merge(events,e):
    if not e or e['date'][:10]<today or e['zone'] not in zones:return
    for x in events:
        if x['date'][:10]!=e['date'][:10]:continue
        place=norm(x['venue'])[:9]==norm(e['venue'])[:9]
        same=x['date']==e['date'] and (place or norm(x['name'])==norm(e['name']))
        if same or (place and norm(x['name'])==norm(e['name']) and 'candlelight' not in norm(x['name'])):
            if e.get('post') or not x.get('instagram'):x['instagram']=e['instagram']
            if e.get('post'):x['post']=True
            if not x['price']:x['price']=e['price']
            return
    events.append(e)
def plan(url):
    raw=get(url)
    for script in re.findall(r'application/ld\+json">(.*?)</script>',raw,re.S):
        data=json.loads(script)
        for d in data if isinstance(data,list) else [data]:
            if d.get('@type') not in ('Event','MusicEvent') or not d.get('eventStatus','').endswith('EventScheduled'):continue
            ig=(d.get('organizer') or {}).get('url','')
            if not re.fullmatch(profile,ig or ''):continue
            loc=d['location']
            venue=loc['name']
            zone=loc['address']['addressLocality']
            if venue.startswith('Narbona'):zone='Manantiales'
            if venue.startswith('Ferona'):zone='José Ignacio'
            offer=d.get('offers') or {}
            price=offer.get('price')
            fee=''
            if isinstance(price,(int,float)) and offer.get('priceCurrency') in ('USD','UYU'):
                fee=('US$ ' if offer['priceCurrency']=='USD' else '$ ')+str(price) if price else 'Gratis'
            name=d['name']
            kind='DJs' if re.search(r'\bDJ\b|Guy Gerber|ReSolute',name,re.I) else 'En vivo'
            info='Presentación en '+venue+'. Consultá los detalles con el organizador.'
            if name.startswith('Candlelight'):
                info='Un concierto a la luz de las velas con arreglos instrumentales en el salón del Jean Clevers.'
            if 'Guy Gerber' in name:info='El productor de house melódico toca al atardecer en la terraza de The Grand Hotel.'
            if 'Café Misterio' in name:info='Fer Picón, DJ Oliver y Sofi Car comparten la cabina en la edición de verano de Café Misterio.'
            if 'ReSolute' in name:info='Ricardo Villalobos, Kenny Larkin y Cassy se reúnen en el cierre de Collage y ReSolute.'
            return dict(name=name,venue=venue,zone=zone,date=dt.datetime.fromisoformat(d['startDate']).astimezone(tz).isoformat()[:16],price=fee,kind=kind,info=info,image=d['image'][0],url=url,instagram=ig)
def direct():
    # Anuncios enlazados como fuente original, no perfiles ni imágenes ilustrativas.
    for n in range(1,7):
        raw=get('https://agendadeleste.com/agenda?category=musica-en-vivo&page='+str(n))
        for chunk in re.findall(r'(?:\.rsc\.push\(|self.__next_f.push\(\[1,)(".*?")\]?\)',raw):
            s=json.loads(chunk)
            for m in re.finditer(r'\{"id":\d+,"slug":"[^"]+","title":',s):
                try:d=json.JSONDecoder().raw_decode(s[m.start():])[0]
                except ValueError:continue
                link=(d.get('source_url') or '').split('?')[0]
                if not re.fullmatch(post,link) or d.get('status')!='published' or not d.get('venue'):continue
                for o in d.get('occurrences',[]):
                    if o.get('status')!='confirmed' or o.get('time_precision')!='exact':continue
                    yield dict(name=d['title'],date=dt.datetime.fromisoformat(o['starts_at'].replace('Z','+00:00')).astimezone(tz).isoformat()[:16],venue=d['venue']['name'],zone=d['locality']['name'],price='Gratis' if d.get('is_free') else '',url='https://agendadeleste.com/evento/'+d['slug'],instagram=link,post=True,kind='DJs' if re.search(r'\bDJ\b',d['title'],re.I) else 'En vivo',image='',info='Consultá el anuncio original del organizador en Instagram.')
        if f'&amp;page={n+1}"' not in raw:break
def submitted(issue):
    if issue.get('pull_request') or not issue.get('locked') or 'aprobado' not in [x['name'] for x in issue['labels']]:return
    fields=dict(re.findall(r'^### ([^\n]+)\n+([^\n]+)',(issue['body'] or '').replace('\r',''),re.M))
    link=fields['Instagram'].strip().split('?')[0]
    if not re.fullmatch(post,link) or fields['Tipo'] not in ['En vivo','DJs','Fiestas']:return
    date=dt.datetime.strptime(fields['Fecha y hora'],'%Y-%m-%d %H:%M')
    return dict(name=fields['Evento'][:140],venue=fields['Lugar'][:100],zone=fields['Zona'],date=date.isoformat()[:16],kind=fields['Tipo'],price=fields['Precio'][:60],info=fields['Reseña'][:480],instagram=link,post=True,url=link,image='')
def main():
    path=Path('docs/events.js')
    data=json.loads(path.read_text().split('=',1)[1])
    events=data['events']
    cache=Path('previous.js')
    prior={}
    if cache.exists():
        previous=json.loads(cache.read_text().split('=',1)[1])
        for e in previous['events']:
            if e['url'].startswith('https://plandeleste.com/') and e['date'][:10]>=today:
                e.setdefault('stale',previous['updated'][:10])
                if (dt.date.fromisoformat(today)-dt.date.fromisoformat(e['stale'])).days<=2:
                    prior[e['url']]=e
    try:
        links=re.findall('<loc>(https://plandeleste.com/evento/[^<]+)</loc>',get('https://plandeleste.com/sitemaps/eventos.xml'))
        candidates=[u for u in links if re.search('candlelight|guy-gerber|cafe-misterio|collage-x-resolute|en-vivo|dj-|recital-|concierto-|ferona|narakan|jazz-en-|musica-en-|tributo-',u) and not re.search('piriapolis|arboretum|medio-y-medio',u)]
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            for u,j in [(u,pool.submit(plan,u)) for u in candidates[-100:]]:
                try:merge(events,j.result())
                except Exception as err:
                    print('Ficha no disponible',err)
                    merge(events,prior.get(u))
    except Exception as err:
        print('Plan del Este',err)
        for e in prior.values():merge(events,e)
    try:
        for e in direct():merge(events,e)
    except Exception as err:print('Agenda del Este',err)
    if Path('issues.json').exists():
        for item in json.loads(Path('issues.json').read_text()):
            try:merge(events,submitted(item))
            except (KeyError,ValueError):print('Revisar propuesta',item['number'])
    events.sort(key=lambda e:e['date'])
    print(len(events),'eventos,',sum('instagram' in e for e in events),'con Instagram')
    path.write_text('window.agenda='+json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
