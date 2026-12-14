[![Localízate. El comercio de Madrid, barrio a barrio. Alejandro Treny Ortega.](front/public/localizate-madrid.png)](https://localizate.pages.dev/)

<p align="center">
  <strong><a href="https://localizate.pages.dev/">Abrir el mapa</a></strong> &nbsp; · &nbsp;
  <a href="https://localizate.pages.dev/oportunidades">Buscar una dirección</a> &nbsp; · &nbsp;
  <a href="https://www.youtube.com/watch?v=oI6ChgJu5iE">Ver el vídeo</a> &nbsp; · &nbsp;
  <a href="docs/modeling/continuidad-publicada.md">Cómo se calcula</a>
</p>

## ¿Dónde abrirías una cafetería en Madrid?

Paseando por una calle es fácil contar cuántas cafeterías hay. Lo difícil es saber cuántas de las que había hace dos años siguen ahí.

Con Localízate puedes hacer esa consulta para un barrio entero o para unas pocas manzanas. Si ya has visto un local, escribe la dirección para mirar qué negocios tiene alrededor, qué actividades se han mantenido y cuánto piden por otros locales de la zona.

**4.º puesto** en la categoría de servicios web, aplicaciones y visualizaciones de los [Premios a la Reutilización de Datos Abiertos del Ayuntamiento de Madrid 2026](https://datos.madrid.es/pages/candidatos-2026).

[![Vista de Histórico con los barrios de Madrid coloreados según la continuidad comercial ajustada.](docs/media/barrios.png)](https://localizate.pages.dev/)

## Dos formas de explorar Madrid

**[Histórico](https://localizate.pages.dev/)** permite elegir una actividad y comparar distritos, barrios o hexágonos. También puedes ver cómo ha cambiado la mezcla de negocios desde 2015.

**[Oportunidades](https://localizate.pages.dev/oportunidades)** reúne anuncios de venta y alquiler. Prueba con *Gran Vía 28* o pulsa en el mapa. La ficha muestra la sección censal, el tamaño de la muestra, la renta de los residentes y la cercanía al Metro, entre otros datos.

## Qué significa ese 91 %

De los 73.327 locales que pudimos seguir y situar en un barrio, 66.946 figuraban abiertos con la misma categoría de actividad en marzo de 2024, 2025 y 2026. El censo permite observar la actividad de un local. Puede haber cambiado de dueño entre dos visitas.

Al ordenar las zonas damos menos peso a los porcentajes basados en pocos casos. La [nota metodológica](docs/modeling/continuidad-publicada.md) explica el ajuste, los datos que faltan y qué ocurrió al probar las cifras con años posteriores.

## Código y datos

| Para consultar | En el repositorio |
| --- | --- |
| Cómo se sigue cada local | [Cálculo de continuidad](back/src/localizate/continuity.py) y [prueba temporal](back/scripts/check_continuity.py) |
| De dónde salen los datos | [Fuentes, cobertura y definiciones](docs/README.md) |
| Cómo funciona el buscador | [Callejero oficial de Madrid](workers/opportunity-geocode/README.md) |
| Cómo se construyen los mapas | [Preparación de datos en Python](back/README.md) e [interfaz en Next.js](front/README.md) |

### Ejecutar la web en local

Necesitas Node.js 22 actualizado y Git LFS. El repositorio incluye los datos preparados para el mapa.

```sh
git clone https://github.com/aleetreny/Localizate.git
cd Localizate
git lfs pull
cd front
cp .env.example .env.local
npm ci
npm run dev
```

Abre [localhost:3000](http://localhost:3000). El ejemplo de configuración utiliza el buscador público. Los datos brutos y los modelos experimentales se guardan aparte.

---

Proyecto de **[Alejandro Treny Ortega](https://aleetreny.github.io/)** · [GitHub](https://github.com/aleetreny) · [LinkedIn](https://www.linkedin.com/in/aleetreny/) · [YouTube](https://www.youtube.com/@alejandrotrenyortega6798) · [Contacto](mailto:alejandrotreny100@gmail.com)

Datos del [Ayuntamiento de Madrid](https://datos.madrid.es/), [INE](https://www.ine.es/) y [locales.es](https://www.locales.es/). Cartografía de [OpenStreetMap](https://www.openstreetmap.org/copyright) y [CARTO](https://carto.com/attributions).
