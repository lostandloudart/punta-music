# Punta Music

[Agenda del verano 2026–27](https://lostandloudart.github.io/punta-music/)

Abrí docs/index.html o serví docs con un servidor estático. GitHub Actions consulta Ondapass y RedTickets cada día a las 10:23 UTC (07:23 en Uruguay). Para actualizar y publicar en el momento usá Actions → Agenda diaria → Run workflow.

Para regenerar localmente con Python 3.11+, curl, Node 22 y Google Chrome:

    npm ci
    python3 update.py
    node prices.mjs

El sitio oculta fechas anteriores al día de Uruguay. Ondapass aporta eventos con localidad identificada y rangos de precio. RedTickets se filtra por sala y artista o título musical. Para ampliar cobertura agregá salas en update.py y reseñas en artists.json con una parte distintiva del título, nombre visible, categoría y texto. Los anuncios exclusivos de redes sociales no se importan.

El precio de RedTickets corresponde a la opción más económica detectada, salvo promociones y servicios adicionales reconocidos. La ficha muestra la tarifa seleccionada. Si falla una fuente se intenta conservar el último registro disponible. Si el total cae abruptamente, la acción falla antes de reemplazar la cartelera.

## Instagram

Después de los dos comandos anteriores, ejecutá `python3 instagram.py`. El filtro «Con Instagram» incluye perfiles de organizadores identificados por Plan del Este y anuncios cuyo enlace original en Agenda del Este sea un post o reel público con horario exacto. No se recorren cuentas ni historias automáticamente.

El botón «Sugerir un evento» abre un formulario público de GitHub. Para aceptar una propuesta, bloqueá la conversación con Lock conversation, verificá los datos y el enlace, aplicá la etiqueta aprobado y dejá el issue abierto. La siguiente ejecución diaria lo incorpora. Para retirarlo cerrá el issue o quitá la etiqueta y ejecutá Agenda diaria. El flujo descarga las propuestas en issues.json y solo publica los campos de la ficha.

## Fuentes adicionales y criterios

Para reproducir la actualización completa, copiá docs/events.js a previous.js antes de arrancar. Después de instagram.py ejecutá en orden tickets.py, local.py y editorial.py. El orden exacto figura en .github/workflows/agenda.yml.

Entraste y Venti aportan horarios convertidos a Uruguay, y Entraste aporta lotes disponibles. Uruguay en Vacaciones y Punta Vibe complementan la agenda por localidad, sala y selección de eventos musicales. Se descartan fichas sin horario preciso o lugar definido. Las notas de prensa y reseñas en editorial.py son selecciones manuales de la temporada. Los enlaces de Google Maps usan el nombre del lugar o su dirección y, para Open Park, las coordenadas de Entraste. En embarcaciones hay que confirmar el muelle.

## Diseño

La portada usa una [fotografía de concierto de Unsplash](https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3) como ambientación. Las tipografías Anton y DM Sans se sirven localmente, con sus licencias en docs. Guardados usa localStorage en cada navegador, sin cuentas ni sincronización entre dispositivos.
