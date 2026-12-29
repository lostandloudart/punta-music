import concurrent.futures, re, html, json, subprocess, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo
now=dt.datetime.now(ZoneInfo('America/Montevideo'))
today=now.date().isoformat()
path=Path('docs/events.js')
old=json.loads(path.read_text().split('=',1)[1])['events'] if path.exists() else []
bios=json.loads(Path('artists.json').read_text())
zones=['Punta del Este','La Barra','Manantiales','José Ignacio']
def fetch(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','22','--retry','1',url]).decode()
def event(url,date,name,venue,zone,image,price,info,kind):
    if date[:10]<today or zone not in zones:return
    for key,(title,cat,bio) in bios.items():
        if key.lower() in name.lower():
            name,kind,info=title,cat,bio
            break
    return dict(url=url,date=date[:16],name=name,venue=venue,zone=zone,image=image,price=price,info=info,kind=kind)
def onda(url):
    for raw in re.findall(r'application/ld\+json">(.*?)</script>',fetch(url),re.S):
        d=json.loads(raw)
        if d.get('@type')!='Event':continue
        if 'Cancelled' in d.get('eventStatus',''):return
        if not d.get('location'):return
        loc=d['location']
        desc=d.get('description','').split('\n')[0]
        p=re.search(r'(?:desde |de )((?:US)?\$\s?[\d.]*\d)(?: a ((?:US)?\$\s?[\d.]*\d))?',desc)
        price=('Desde '+p[1] if not p[2] else p[1]+' – '+p[2]) if p else ''
        if 'agotadas' in desc.lower():price='Agotado'
        line=re.search(r'Line-up: ([^;.]+)',desc)
        kind='DJs' if 'electrónica' in desc.lower() else 'Fiestas'
        info='En cabina, '+line[1]+'.' if line else 'Fiesta en '+loc['name']+'. Consultá la programación y las condiciones de ingreso en Ondapass.'
        return event(url,d['startDate'],d['name'],loc['name'],loc['address']['addressLocality'],(d.get('image') or [''])[0],price,info,kind)
def red(url):
    s=fetch(url)
    def field(k):return html.unescape(re.search('TXT'+k+'" >([^<]+)',s)[1]).strip()
    venue=field('ADDRESS').split(' - ')[0]
    zone=next((z for k,z in [('Open Park',zones[1]),('Pueblo Narakan',zones[0]),('Centro de Convenciones',zones[0]),('Atchugarry',zones[2]),('MACA',zones[2]),('Enjoy',zones[0])] if k in venue),None)
    if not zone:return
    title=field('TITLE')
    if venue!='Pueblo Narakan' and not any(k.lower() in title.lower() for k in bios) and not re.search('concierto|en vivo|festival musical|dj set',title,re.I):return
    dates=re.findall(r'\d{4}-\d\d-\d\d',re.search(r'alloweddates":"(.*?)"',s.replace(chr(92)+'"',"'"))[1])
    t=re.search(r'(\d{1,2})(?::(\d\d))?\s*hs',field('DATELONG'))
    if len(dates)!=1 or not t:return
    img=re.search(r'https://files.redtickets.uy/imagenes/[^"<> ]+?_Event_\d+.jpg',s)
    return event(url,dates[0]+'T'+t[1].zfill(2)+':'+(t[2] or '00'),title,venue,zone,img[0] if img else '','','Presentación en vivo en '+venue+'.','En vivo')
def collect(source):
    if source=='onda':return re.findall('<loc>(https://ondapass.app/evento/[^<]+)',fetch('https://ondapass.app/sitemap.xml'))
    links=set()
    for n in range(1,9):
        s=fetch('https://redtickets.uy/categoria/124/Punta_del_Este/'+str(n))
        links.update('https://redtickets.uy'+x for x in re.findall('href="(/evento/[^"]+)',s))
        if f'Punta_del_Este/{n+1}"' not in s:break
    # La categoría geográfica omite recitales indexados solo en Música.
    try:
        for n in range(1,16):
            s=fetch('https://redtickets.uy/seccion/UY-2/1/'+str(n))
            for card in s.split('class="rt-card-primary"')[1:]:
                match=re.search('href="(/evento/[^"]+)',card)
                if match and re.search('Pueblo Narakan|Centro de Convenciones de Punta del Este|Open Park|Atchugarry|MACA|Enjoy Punta',card[:1250],re.I):
                    links.add('https://redtickets.uy'+match[1])
            if f'UY-2/1/{n+1}"' not in s:break
    except Exception as exc:errors.append(str(exc))
    return sorted(links)
events=[]
errors=[]
for key,parser in [('onda',onda),('red',red)]:
    previous={e['url']:e for e in old if key in e['url'].split('/')[2] and e['date'][:10]>=today}
    try:
        links=collect(key)
        if not links:raise ValueError(key)
    except Exception as exc:
        errors.append(str(exc))
        events.extend(previous.values())
        continue
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs={u:pool.submit(parser,u) for u in links}
        for u,j in jobs.items():
            try:e=j.result()
            except Exception as exc:
                errors.append(f'{u} {exc}')
                e=previous.get(u)
            if e and not any(x['date']==e['date'] and x['name'].lower().split()[0]==e['name'].lower().split()[0] for x in events):events.append(e)
print(len(events),errors[:5])
if not events or len(errors)>10 or len(events)<len([x for x in old if x['date'][:10]>=today and x['url'].startswith(('https://ondapass.app/','https://redtickets.uy/'))])*.6:raise SystemExit('Revisar fuentes')
path.write_text('window.agenda='+json.dumps(dict(updated=now.isoformat(timespec='minutes'),events=sorted(events,key=lambda e:e['date'])),ensure_ascii=False,indent=2))
