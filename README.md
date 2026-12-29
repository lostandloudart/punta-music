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
