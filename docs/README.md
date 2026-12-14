# Datos y método

La [nota sobre continuidad comercial](modeling/continuidad-publicada.md) explica qué locales entran en el mapa, cómo se comparan las zonas y qué límites tiene el cálculo. Incluye las pruebas con tres periodos del censo y las instrucciones para repetirlas.

## Usar el mapa

- [Recorrido por Histórico y Oportunidades](product/product-overview.md)
- [Actividades y ejemplos de cada categoría](reference/ACTIVITY_GLOSSARY.md)
- [Buscador por calle, número y letra](../workers/opportunity-geocode/README.md)

## Seguir el recorrido de los datos

1. [Inventario de fuentes](data/raw_data_inventory.md) y [documentación original de sus organismos](source-docs/README.md).
2. [Cortes mensuales del censo](data/censo_snapshot_manifest.md) y [tratamiento de coordenadas](data/censo_geospatial.md).
3. [Secciones censales](data/section_geography.md) y [panel de población y renta](data/section_socioeconomic_panel.md).
4. [Cálculos de la web](modeling/continuidad-publicada.md) y [comprobaciones antes de publicar](../front/tests/section-location.test.mjs).

## Para trabajar con el código

El [resumen técnico](project/project-overview.md) describe cómo se conectan la [preparación en Python](../back/README.md), la [aplicación web](../front/README.md) y el [servicio de direcciones](../workers/opportunity-geocode/README.md).

## Archivo de investigación

Los informes de [supervivencia](modeling/survival_canonical.md), [riesgos proporcionales](modeling/activity_survival_cox_ablation.md) y [validación temporal](modeling/activity_survival_rolling_backtest.md) conservan los experimentos previos con sus propios cortes de datos. Las cifras de las fichas actuales proceden del seguimiento por cohortes descrito en la nota metodológica.
