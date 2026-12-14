# Cómo se publica Localízate

La web combina dos calendarios. Los indicadores históricos se reconstruyen al cerrar una cohorte de locales. La selección de anuncios se comprueba mensualmente. Un anuncio nuevo recibe el contexto de su sección sin recalcular el historial de todo Madrid.

## Del censo al mapa

1. [Python](../../back/README.md) reúne los ficheros del Ayuntamiento y el INE. Conserva los cortes de origen, normaliza las actividades y asigna los locales a distritos, barrios y hexágonos.
2. [El cálculo de continuidad](../../back/src/localizate/continuity.py) identifica los locales comparables. Los generadores guardan tablas agregadas, límites territoriales y fichas en [los datos públicos](../../front/public/data).
3. [Las pruebas de publicación](../../front/tests/section-location.test.mjs) vuelven a situar los anuncios sobre los polígonos y contrastan la ficha, el orden de las zonas y los recuentos del mapa.
4. [GitHub Actions](../../.github/workflows) publica los datos en Cloudflare R2, la web estática en Pages y el [callejero](../../workers/opportunity-geocode/README.md) en un Worker independiente.

## Qué se puede reproducir

El código de la [web](../../front/README.md), los datos agregados y el índice municipal de direcciones se pueden usar desde un clon. Para reconstruir los indicadores desde cero hacen falta los archivos originales y los cortes procesados que se enumeran en la [metodología](../modeling/continuidad-publicada.md). Las credenciales de publicación se gestionan por separado.

[Guía de uso](../product/product-overview.md) · [Fuentes y documentación](../README.md)
