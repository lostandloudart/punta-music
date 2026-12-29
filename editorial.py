"""Notas editoriales del verano 2026/27."""
import json
from pathlib import Path
from instagram import norm

notes={
'club jueves':'El ciclo de los jueves de Lotus tiene tres fechas anunciadas en enero, los días 14, 21 y 28. Las entradas se ofrecen por fecha a través de Cobraticket.',
'picheo 808':'Picheo tiene dos noches anunciadas en La Barra, el 2 y el 8 de enero. Verificá la fecha en Cobraticket antes de elegir tu entrada.',
'blavicio':'El ciclo de fiestas de Open Park tiene fechas el 5, el 16 y el 23 de enero. Cada noche se vende por separado y los lotes de entradas pueden cambiar de precio.',
'festival fernet':'La edición de verano del Festival Fernet Branca se realiza en Open Park, junto al puente de La Barra. Entraste gestiona las entradas y los sectores.',
'spoy nye':'La celebración de Año Nuevo de OAK comienza poco antes de medianoche en La Barra. En Flashpass se pueden consultar los sectores de la fiesta.',
'club house pde':'Fiesta de Año Nuevo en formato de encuentro en una casa de Montoya. Confirmá el punto de ingreso con la organización antes de ir.',
'yacht party bye':'Despedida del año a bordo, con DJs y vista a los fuegos artificiales desde el agua. La organización también anuncia mesas VIP.',
'flamenco handpan':'El encuentro entre flamenco y handpan combina los acentos rítmicos del flamenco con la percusión melódica de este instrumento de metal.',
'ave fenix':'El espectáculo combina música clásica y puesta en escena en el Cine Teatro Cantegril. La venta se realiza por RedTickets.',
'taumaturgos':'El ciclo de Pueblo Narakan tiene dos presentaciones anunciadas, el 19 y el 26 de enero. Ambas comienzan a las 21:30.',
'latm 35':'La edición para mayores de 35 años se realiza en OAK a las 23:00. La otra fecha de La TM de esa misma noche figura con un horario diferente.',
'zorrito von':'Fabián Von Quintiero, tecladista que acompañó a Charly García, llega con los Gustocks. El grupo tiene dos presentaciones de rock y funk anunciadas en La Juanita, el 2 y el 16 de enero.',
'arcana experience':'Encuentro de música electrónica en el MACA. El acceso es para mayores de 18 años y el anuncio fija el cierre de puertas a las 21:00.',
'reggaeton hits':'Una noche de reguetón y éxitos de pista en Soho, sobre la rambla del puerto de Punta del Este.',

'pasan cosas':'Roy Rosenfeld comparte la fecha con Calu Rivero junto a La Bomba de Tiempo. El cruce entre electrónica y percusión en vivo se completa con Landikhan, Pic Schmitz, Matías Carreño y Reem.',
'deep house bible':'El atardecer en el parque del MACA reúne a Carlita, Jimi Jules, Ahmed Spins, Ankhoï, Badaró y Enrico. La fecha integra el ciclo Réveillon Punta. Revisá si el pase incluye una fecha o el ciclo completo.',
'pablo vares':'Pablo Vares y Valeria Galán ponen en diálogo la tradición flamenca y la resonancia metálica del handpan. El formato de Narakan permite seguir el intercambio entre los dos intérpretes de cerca.',
'creedence':'El Pantano Gris repasa el repertorio de Creedence Clearwater Revival, la banda californiana que mezcló rock, blues y country a fines de los sesenta.',
'año nuevo en the grand hotel':'Nacho Obes canta en vivo y Roberto Suárez está a cargo del DJ set. La celebración de The Grand Center incluye cena buffet y barra libre. Es una propuesta distinta de la fiesta en la terraza HUMA.',
'primero sol':'Peces Raros lleva su formato de electrónica en vivo al piso 9 de The Grand Hotel. El dúo argentino combina sintetizadores y canciones de raíz rockera. La fiesta anuncia barra libre de 23:59 a 06:00.',
'music on':'Marco Carola y Dennis Cruz se alternan en la cabina en un set compartido. Mau P, Frank Storm y Anto Zagu completan la fecha del ciclo de house y techno de Carola.',
'festival bum bum':'Andrés Calamaro y Carlos «La Mona» Jiménez encabezan la edición de Punta del Este del festival cordobés. La misma noche reúne canciones de rock argentino y cuarteto bailable.',
'adrian berra':'El cantautor argentino presenta su ciclo Conciertos Íntimos. Su repertorio se apoya en la guitarra acústica, las historias cotidianas y el intercambio con el público.',
'pablo novak':'En Pablo canta de chico, el actor y músico argentino vuelve a canciones de su infancia. Una propuesta de canción y relato en la sala de Pueblo Narakan.',
'bob moses':'Tom Howie y Jimmy Vallance forman el dúo canadiense Bob Moses. Combinan voces y guitarras de indie rock con bases de house. La fecha es en la terraza de The Grand Hotel, frente a Playa Brava.',
'martes on fire':'El bajista uruguayo Francisco Fattoruso dirige este encuentro de músicos. La propuesta combina funk, jazz e improvisación, con espacio para que los instrumentistas se turnen en el centro de la escena.',
'dominic miller':'El guitarrista de Sting presenta Diana. En su trabajo solista, Miller explora el jazz y la música instrumental con una guitarra melódica y arreglos de cámara.',
'cofradia de candombe':'El trío cruza los ritmos del candombe con la improvisación del jazz. La presentación forma parte de la programación musical del Museo Ralli.',
'cinema lirico':'El trío Héroe lleva al escenario música de películas con arreglos para voces líricas. El espectáculo combina repertorio cinematográfico y pop.',
'paco de lucia':'Homenaje al guitarrista de Algeciras que abrió el flamenco al jazz y a la música latinoamericana. El encuentro es en el Museo Ralli, con acceso gratuito.',
'escalandrum':'El sexteto argentino liderado por el baterista Daniel «Pipi» Piazzolla cruza jazz y música rioplatense. Abre la edición aniversario de Música en el Faro al atardecer en La Huella.',
'camerata bariloche':'La orquesta de cámara argentina protagoniza el segundo jueves de Música en el Faro en Pavilion VIK. El ciclo celebra 25 años con tres conciertos de acceso libre en José Ignacio.',
'karin lechner':'La pianista argentina cierra la edición aniversario de Música en el Faro. Esta tercera fecha cambia de sede y se realiza en la Fundación Cervieri Monsuárez.',
'nico ibarburu':'El guitarrista y compositor uruguayo combina canción, candombe y jazz. En su música, los arreglos de guitarra dialogan con ritmos del Río de la Plata.',
'palta and the moods':'La banda argentina combina soul, funk y jazz con arreglos de vientos y un pulso bailable. Su presentación es en Ferona, en La Juanita.',
'joaco burgos':'El cantante argentino forma parte de la nueva escena de soul y R&B en español. Su repertorio combina voces melódicas y ritmos urbanos en un formato de canción.',
'anita alvarez':'Anita Álvarez de Toledo, cantante argentina de trayectoria en el rock y el soul, llega a Ferona en formato de septeto.',
'mr koolt':'Los DJs uruguayos Mr. Koolt y Melina Serser comparten cabina. Son dos referentes de la escena de clubes de Montevideo, con selecciones que atraviesan house, electro y techno.',
'mono roots':'Mono Roots y Slow Burnin comparten una noche de reggae en La Juanita. La fecha reúne ambos proyectos en el escenario de Ferona.',
'sensation':'Toman, Agustín Clark, Dellacasa y Sour District integran la programación electrónica de Año Nuevo en La 104.',
'loli molina':'La guitarrista y cantautora argentina construye sus canciones con capas de voz y guitarra. El formato íntimo de Pueblo Narakan permite escuchar los matices de sus arreglos acústicos.',
'la triple nelson':'Christian Cary, Fernando «Paco» Pintos y Rafael Ugo traen el rock y el blues de La Triple Nelson. Presentan De amor, de locura y de guerra, grabado en Sonic Ranch, Texas, junto con clásicos del trío.',
'jorge drexler':'El cantautor uruguayo presenta Taracá en Open Park. Su música combina guitarra acústica, ritmos de raíz rioplatense y producción electrónica, con letras que juegan con la métrica y los dobles sentidos.',
'solomun':'El DJ y productor criado en Hamburgo es cofundador del sello Diynamic. Sus sesiones recorren el house melódico, los bajos profundos y los pasajes vocales. Esta fecha abre el ciclo de verano de Key en Open Park.'
}
press={
'festival bum bum':['El País','https://www.elpais.com.uy/tvshow/musica/andres-calamaro-y-la-mona-jimenez-encabezan-un-nuevo-festival-en-punta-del-este-fecha-grilla-y-entradas'],
'music on':['Resident Advisor','https://es.ra.co/events/2489895'],
'año nuevo en the grand hotel':['El País','https://www.elpais.com.uy/vida-actual/verano/donde-festejar-ano-nuevo-en-punta-del-este-de-cenas-en-hoteles-a-fiestas-frente-al-mar-y-un-atardecer-en-barco'],
'musica en el faro':['Modo Punta','https://modopunta.com/agenda/musica-en-el-faro-2027-jose-ignacio/'],
'collage x resolute':['Resident Advisor','https://ra.co/events/2601417'],
'solomun':['Electronic Groove','https://ege.electronicgroove.com/key-producciones-anuncia-su-calendario-para-punta-del-este-2027/'],
'primero sol':['Jodify','https://jodify.com.ar/event/3ff4f293-5626-4c22-880d-dffc27816f2d']
}
def apply(e):
    if not '2026-12-01'<=e['date'][:10]<='2027-03-31':return
    if 'fronteo' in norm(e['name']):e.pop('end',None)
    if '29-12-my-tribe' in e['url']:
        e.update(name='My Tribe · Pasan Cosas',detail='Mayores de 21 años. Venti muestra las 19:00 en su calendario y las 18:00 en el anuncio. Confirmá la apertura antes de salir.')
    if 'cipriani-nye-04-01-whomadewho' in e['url']:
        e.update(venue='Casablanca by Cipriani',zone='La Barra',
            destination='Casablanca Beach Club, Ruta 10, parada 49, La Barra, Uruguay',
            end='2027-01-05T02:00',provider='GETIN',ticket='https://get-in.com/event/41637',
            format='Hybrid DJ Set',genre='Electrónica · Indie dance',
            info='WhoMadeWho nació en Copenhague en 2003. Tomas Høffding, Jeppe Kjellberg y Tomas Barfod combinan la estructura de una banda de indie rock con bajos de house, voces melódicas y sintetizadores.',
            detail='En Casablanca presentan su formato híbrido. Es una sesión de DJ que incorpora interpretación en vivo sobre la mezcla, distinta del concierto de la banda completa. La fiesta empieza de tarde frente al mar y sigue después de medianoche.',
            practical=['Ingreso para mayores de 18 años con documento de identidad físico.','Vestimenta smart casual (informal elegante).','Comida y bebidas se venden por separado.','Las 14:00 marcan el inicio de la fiesta. El horario de WhoMadeWho no está publicado.'],
            press=['Garita · ubicación y accesos','https://garita.uy/verano/eventos/whomadewho-casablanca-cipriani'])
    title=norm(e['name'])
    for key,text in notes.items():
        if norm(key) in title:
            e['info']=text
            break
    for key,ref in press.items():
        if norm(key) in title:e['press']=ref
    if 'sensation' in title:e['kind']='DJs'
    if 'primero sol' in e['name'].lower() or 'deep house bible' in e['name'].lower():e['kind']='DJs'
    if 'candlelight' in title:
        e['detail']='El programa es un homenaje instrumental. Los artistas nombrados en el repertorio no se presentan en persona.' if 'tributo' in title or 'homenaje' in title or 'edsheeran' in title or 'queen' in title else 'El repertorio se interpreta en vivo en el salón del hotel. Revisá el sector de la entrada para elegir la ubicación.'
    if 'boat' in title or 'yacht' in title or 'barco' in norm(e['venue']):
        e['detail']='Confirmá el muelle y la hora de embarque con el organizador. La ubicación del puerto es orientativa.'
        e['destination']='Puerto de Punta del Este, Maldonado, Uruguay'
    if e.get('end') and e.get('kind')=='DJs' and not e.get('detail'):
        e['detail']='El horario corresponde al evento completo. El inicio de cada set puede ser posterior.'
    if e.get('rate') and 'mesa' in e['rate'].lower():
        e['detail']='La tarifa depende de la ubicación. Revisá si el precio corresponde a una plaza individual o a una mesa completa.'
    if e['venue'].startswith('Narbona'):e.update(zone='Manantiales',venue='Narbona')
    if 'atchugarry' in norm(e['venue']):e.update(zone='Manantiales',venue='MACA · Fundación Atchugarry')
    if e['venue'].startswith('HUMA'):e['venue']='HUMA · The Grand Hotel'
    if e['venue'].startswith('Centro de Convenciones'):e['venue']='Centro de Convenciones'
    if e['venue'].startswith('Lotus'):e['venue']='Lotus Club'
    if e['venue'].startswith('OAK'):e['venue']='OAK'
    if e['venue']=='La 104':e['destination']='Ruta 104 km 3,5, Manantiales, Uruguay'
if __name__=='__main__':
    path=Path('docs/events.js')
    data=json.loads(path.read_text().split('=',1)[1])
    for e in data['events']:apply(e)
    path.write_text('window.agenda='+json.dumps(data,ensure_ascii=False,indent=2))
