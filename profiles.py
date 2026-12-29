"""Apply reviewed notes only to the corresponding listing and performance date."""
import json
from pathlib import Path

profiles = json.loads(Path('program.json').read_text())
for filename in ('events.js', 'montevideo.js'):
    path = Path('docs') / filename
    prefix, raw = path.read_text().split('=', 1)
    data = json.loads(raw.rstrip().rstrip(';'))
    data['events'] = [e for e in data['events'] if e['name'] != 'Taumaturgos']
    for event in data['events']:
        note = profiles.get(event['url'])
        if not note or note['date'] != event['date'][:10]:
            continue
        event['genre'] = note['genre']
        if note.get('ticket') and not event.get('ticket'):
            event.update(ticket=note['ticket'], provider=note['provider'])
        if note.get('destination'):
            event['destination'] = note['destination']
        if note.get('end','') > event['date'] and not event.get('end'):
            event['end'] = note['end']
        review = note.get('review')
        info = event.get('info') or ''
        if review and review != info:
            if not info or (filename == 'events.js' and not info.startswith('En cabina') and
                            (len(info) < 115 or info.startswith(('Fiesta en', 'Consultá', 'Presentación en')))):
                event['info'] = review
            elif not event.get('detail') and (filename == 'montevideo.js' or info.startswith('En cabina')):
                event['detail'] = review
        if note.get('tips'):
            event['practical'] = list(dict.fromkeys(event.get('practical', []) + note['tips']))
    print(filename, len(data['events']), [e['name'] for e in data['events'] if not e.get('genre') or not e.get('info')])
    path.write_text(prefix + '=' + json.dumps(data, ensure_ascii=False, indent=2))
