# Datos de Localízate

El [cálculo de continuidad](src/localizate/continuity.py) sigue los identificadores del censo municipal a doce y veinticuatro meses. Lo utilizan tanto el mapa histórico como las fichas de Oportunidades.

## Ejecutar las pruebas

Desde la raíz del repositorio, con Python 3.12, crea un entorno local.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r back/requirements.txt pytest
PYTHONPATH=back:back/src python -m pytest -q back/tests
```

## Reconstruir los datos

La [metodología](../docs/modeling/continuidad-publicada.md) detalla las fuentes necesarias y el orden de ejecución. El [control temporal](scripts/check_continuity.py) informa de las pérdidas de seguimiento y compara las tasas históricas con los resultados de la siguiente cohorte.

| Salida | Programa |
| --- | --- |
| Distritos, barrios y hexágonos | [Mapa histórico](scripts/build_frontend_map_artifacts.py) |
| Fichas territoriales y geometrías | [Secciones censales](scripts/build_frontend_opportunity_artifacts.py) |
| Selección de locales en venta o alquiler | [Anuncios](scripts/build_frontend_opportunity_listings.py) |
| Índice de direcciones | [Callejero](scripts/build_address_index.py) |

## Actualización mensual de anuncios

El [proceso mensual](../.github/workflows/refresh-opportunities-weekly.yml) conserva la última captura verificada si falta una operación, se interrumpe la consulta o desaparecen demasiados anuncios de golpe. El [registro de actualización](data/opportunities/last_successful_refresh.json) recoge la fecha de captura y los recuentos.

En el repositorio se conservan los campos estructurados y los enlaces a los anuncios. Se excluyen los textos comerciales y los enlaces de contacto. Antes de publicar se verifican las direcciones, las fichas y las URL. Tras la publicación se compara el SHA-256 de los datos servidos con el del fichero generado.
