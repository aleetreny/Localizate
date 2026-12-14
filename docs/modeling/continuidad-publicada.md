# Qué mide la continuidad comercial en Localízate

En Histórico puedes comprobar qué proporción de los locales de una zona seguía abierta con la misma categoría de actividad en dos revisiones anuales. En Oportunidades puedes comparar esa trayectoria entre zonas antes de visitar un local. La diferencia entre dos zonas puede reflejar su mezcla de actividades, cómo se actualiza el censo o el azar.

Esta es la metodología de los datos que genera esta versión de la web. Los informes previos de Cox, regresión logística y otros modelos de supervivencia documentan experimentos. Sus predicciones no intervienen en estas fichas.

## A quién seguimos

1. En el censo del Ayuntamiento de Madrid de marzo de 2024 seleccionamos locales abiertos con un identificador único y una categoría comercial válida e inequívoca. Incluimos locales que ya llevaban años abiertos. Fijamos el diccionario de actividades con el corte inicial.
2. Buscamos cada identificador en marzo de 2025 y marzo de 2026. A doce meses cuenta el primer control. A veinticuatro meses exigimos que el local figure abierto con la categoría inicial en ambos controles. Un cierre o cambio en el primer control interrumpe la continuidad aunque después revierta.
3. Si falta información necesaria para clasificar alguno de los dos resultados, excluimos el caso de ambos denominadores. Un cierre confirmado el primer año basta para resolver ambos. La muestra común permite comparar los dos plazos y puede introducir sesgo si se pierde el seguimiento de unos locales más que de otros.
4. Usamos la sección de origen y el catálogo de zonas de la cartografía. Los hexágonos requieren además una celda H3 válida. Los tres tamaños de hexágono conservan los mismos locales.

El censo sigue locales. Puede haber cambiado el titular o el negocio dentro de una categoría y puede haber habido cierres entre revisiones. El resultado tampoco mide ventas, beneficios, demanda insatisfecha o la probabilidad de éxito de una nueva apertura. La evolución anual desde 2015 describe la composición de cada año y tiene su propio denominador.

## Comprobación del corte de marzo de 2026

| Paso | Locales |
| --- | ---: |
| Abiertos y clasificables al inicio | 75.508 |
| Seguimiento insuficiente | 1.946 |
| Con resultado conocido | 73.562 |
| Con resultado conocido y sin correspondencia de sección | 235 |
| Incluidos en distritos y barrios | 73.327 |
| De ellos, con la misma actividad en ambos controles | 66.946 |
| Incluidos en cada resolución de hexágonos | 71.393 |

En distritos y barrios la continuidad observada fue del 94,06 % a doce meses y del 91,30 % a veinticuatro. En la población inicial completa, contando también los casos conocidos sin sección, la continuidad a veinticuatro meses estaría entre el 88,94 % y el 91,51 % si todos los casos sin seguimiento hubieran cambiado o si todos hubieran continuado. Son los extremos de un análisis de datos ausentes. No son intervalos de confianza.

En 6.381 casos se interrumpió la continuidad. En la primera revisión que detectó el cambio, 5.082 figuraban abiertos con otra categoría, 1.207 constaban como cerrados, 50 como baja por reunificación, 40 como uso de vivienda y 2 como baja. Un cambio puede deberse a una reclasificación administrativa. El número total de registros abiertos del censo pasó de 99.736 a 138.999 entre marzo de 2024 y marzo de 2025. El cálculo sigue los identificadores de origen para que las altas posteriores no entren en el denominador. No corrige posibles cambios en la forma de registrar los locales ya existentes.

## Cómo se ordena el mapa

Histórico muestra la fracción observada, `x / n`. Aquí `n` es el número de locales con seguimiento y `x` el de continuidades. Para ordenar las zonas y para mostrar la continuidad en Oportunidades se usa una proporción ajustada.

```text
continuidad ajustada = (x + k × p) / (n + k)
riesgo relativo para ordenar = 1 − continuidad ajustada a 24 meses
índice mostrado = (zonas con menor riesgo + 0,5 × zonas empatadas) / zonas comparadas
```

La referencia `p` es la media por local del mismo plazo, actividad y universo geográfico en Madrid. Al comparar todas las actividades se usa la media conjunta. Un índice bajo indica mayor continuidad ajustada. P85 sitúa la zona aproximadamente entre el 15 % con menor continuidad ajustada. El índice mide posición en la distribución.

El peso de la media se estima a partir de la dispersión entre secciones tras descontar la variación esperable por el tamaño de las muestras. Para `g` secciones de tamaños `nᵢ`, proporciones `pᵢ`, total `N` y media conjunta `p` a 24 meses, usamos el método de momentos.

```text
V = p × (1 − p)
E = Σ nᵢ × (pᵢ − p)² − (g − 1) × V
D = N − Σ nᵢ² / N − (g − 1)
k = max(0, V × D / E − 1)
```

Si no hay dispersión excedente identificable o el denominador no es positivo, se usa la media. En este corte, `k = 70,38`. Se reutiliza para los dos plazos, categorías y escalas. Es una decisión de estabilidad del ranking bajo una aproximación binomial. La dependencia espacial y las diferencias entre categorías limitan esa aproximación. El ajuste reduce el peso de los grupos pequeños y deja incertidumbre sobre el orden exacto.

En Oportunidades se aplica lo siguiente.

- Con menos de cinco casos en la sección se utiliza la referencia del barrio, incluido su tamaño de muestra. Ocurre en 234 de 2.461 secciones.
- Para listar una actividad se requieren al menos 40 locales de esa categoría en el barrio o, en su defecto, 80 en el distrito. Si faltan ambas referencias se omite. Se muestran hasta cinco por continuidad ajustada. Son umbrales operativos.
- Venta y alquiler tienen medianas separadas. La selección del 2 de diciembre de 2026 incluye 308 de los 652 anuncios del fichero de origen. Las ubicaciones pueden ser aproximadas. La asignación geográfica requiere un único polígono y descarta casos ambiguos. Metro y equipamientos se calculan desde un punto interior representativo de la sección. Las distancias son en línea recta.
- Los indicadores de renta, avisos, población y accesibilidad aportan contexto. No determinan el índice de continuidad. El corte de renta es 2023. Para evitar anticipar la publicación del [Atlas de renta del INE](https://ine.es/metodologia/metodologia_adrh.pdf), el panel histórico aplica un desfase conservador por año y deja vacíos los años previos a 2020. Para una evaluación por fecha exacta haría falta conservar todas las versiones publicadas y sus fechas de disponibilidad.

## ¿Funcionaría como pronóstico?

Congelamos las medias de cada periodo y medimos su error sobre los resultados de la siguiente cohorte. El error de Brier es la media del cuadrado de la diferencia entre el pronóstico y el resultado binario. Cuanto menor, mejor. En secciones sin datos previos usamos la media de Madrid. Cada local evaluado pesa lo mismo.

| Periodo de referencia → periodo evaluado | Locales | Madrid | Sección sin ajuste | Sección ajustada |
| --- | ---: | ---: | ---: | ---: |
| Marzo 2018–2020 → marzo 2021–2023 | 76.141 | 0,137529 | 0,141490 | 0,138185 |
| Marzo 2021–2023 → marzo 2024–2026 | 73.327 | 0,084104 | 0,090488 | 0,085347 |

En las dos pruebas la media de Madrid obtuvo el menor error. El resultado se mantuvo al restringir la evaluación a identificadores ausentes de la muestra geolocalizada anterior (5.978 y 6.600 casos). La mejora del ajuste frente a la sección sin ajustar no basta para justificar una predicción individual. Las pruebas son temporales, con zonas que pueden repetirse. No evalúan el modelo Cox, barrios inéditos, efectos causales ni aperturas nuevas.

La reconstrucción experimental independiente de la tabla de supervivencia por actividad produjo 203.870 filas. Al limitar los resultados a lo observable en cada fecha, la parte de prueba del modelo heurístico carecía de cohortes maduras a 24 meses. Ese horizonte se deja sin puntuación y el control exige revisión. Esta limitación no afecta al seguimiento completo de marzo de 2024 a marzo de 2026.

## Reproducción

Se necesita el archivo de datos local con los censos georreferenciados, las instantáneas de actividad, la cartografía y las fuentes auxiliares. Los anuncios parten de la última captura guardada en el repositorio. Desde la raíz, con Python 3.12, las dependencias de `back/requirements.txt`, pytest y Node 22 actualizado o posterior, ejecutar lo siguiente.

```sh
python back/scripts/build_raw_inventory.py
python back/scripts/build_section_geography.py
python back/scripts/build_section_socioeconomic_panel.py
python back/scripts/check_continuity.py
python back/scripts/build_frontend_map_artifacts.py --metrics-only
python back/scripts/build_frontend_opportunity_artifacts.py
python back/scripts/validate_opportunity_refresh_outputs.py --summary-json back/data/opportunities/last_successful_refresh.json
PYTHONPATH=back:back/src python -m pytest -q back/tests
npm --prefix front ci
npm --prefix front test
npm --prefix front run typecheck
npm --prefix front run build:static
```

El inventario requiere los metadatos de CKAN para fechar los avisos. La opción `--metrics-only` conserva la evolución anual. La [implementación compartida](../../back/src/localizate/continuity.py) y el [control temporal](../../back/scripts/check_continuity.py) permiten revisar los cálculos. Web y ficheros de datos se deben publicar juntos para que las etiquetas correspondan a esta versión.

Dos referencias útiles para comunicar el alcance son la [definición por cohortes del portal de Seúl](https://golmok.seoul.go.kr/policy/populationAnalysis.do) y la [explicación de fuentes y limitaciones de 2ndSight](https://use2ndsight.com/methodology). Los cálculos y los controles anteriores utilizan datos de Madrid.
