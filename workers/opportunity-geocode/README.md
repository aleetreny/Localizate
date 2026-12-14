# Búsqueda por dirección

El buscador usa el [Callejero oficial del Ayuntamiento de Madrid](https://datos.madrid.es/dataset/213605-0-callejero-oficial-madrid/downloads), publicado por el Ayuntamiento de Madrid bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). El fichero de direcciones vigentes del 8 de diciembre de 2026 se publicó el 9 de diciembre.

El índice contiene 213.731 direcciones numeradas en 8.623 vías. Incluye portales, fachadas, garajes, parcelas y puntos de parques o jardines. Excluye referencias kilométricas y siete calificadores especiales. Las coordenadas ETRS89 / UTM zona 30N se convierten a longitud y latitud WGS84.

Una consulta como `?q=Gran%20V%C3%ADa%2028` devuelve la dirección, sus coordenadas y el indicador de coincidencia del número. Se admiten abreviaturas de vía, tildes opcionales, letras de portal y código postal. Si hay varias respuestas, hace falta precisar la vía o el código postal. La web comprueba por separado que el punto pertenezca a una única sección censal.

## Actualizar el índice

Descarga el CSV de direcciones vigentes del enlace anterior y guárdalo en `storage/raw/callejero/direcciones.csv`. Desde la raíz del repositorio, con Python, pyproj y Node 22 actualizado, ejecuta lo siguiente.

```sh
python back/scripts/build_address_index.py storage/raw/callejero/direcciones.csv
node --experimental-strip-types --test workers/opportunity-geocode/test.mjs
```

El generador reparte las vías en 32 archivos según la última palabra del nombre. El Worker lee un solo archivo mediante el [enlace de recursos estáticos de Cloudflare](https://developers.cloudflare.com/workers/static-assets/binding/). La consulta del usuario se resuelve dentro del Worker sin reenviarla a un geocodificador externo. Las direcciones de los anuncios proceden de otro proceso y pueden ser aproximadas.

Al actualizar los datos, comprueba los casos de prueba y actualiza la fecha, los recuentos y la suma SHA-256 del CSV de origen. La de esta versión es `f485369a4b5654c8bd055adb33803dd448bd0f0347a374d5bd2ff86c2b13fa3e`.
