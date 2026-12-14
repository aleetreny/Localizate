# Mapa de Madrid

La interfaz usa Next.js, TypeScript, MapLibre y deck.gl. Desde esta carpeta, con Node.js 22 actualizado y Git LFS instalado, ejecuta lo siguiente.

```sh
git lfs pull
cp .env.example .env.local
npm ci
npm run dev
```

Si ya tienes un fichero de configuración local, conserva sus valores. Abre [localhost:3000](http://localhost:3000).

## Configuración

- Deja `NEXT_PUBLIC_DATA_BASE_URL` vacío para leer [los datos locales](public/data). Si indicas una URL de R2, la web descargará los datos desde allí y los excluirá de la exportación estática.
- `NEXT_PUBLIC_OPPORTUNITY_GEOCODE_ENDPOINT` indica dónde consultar el [callejero](../workers/opportunity-geocode/README.md). El ejemplo apunta al servicio público de Localízate.
- `NEXT_PUBLIC_SITE_URL` fija el dominio de los enlaces canónicos y de las imágenes al compartir la página.

Para consultar la evolución anual de hexágonos en local con menos consumo de memoria, ejecuta `python ../back/scripts/materialize_hex_composition_parts.py` antes de iniciar la web.

## Comprobaciones

```sh
npm test
npm run typecheck
npm run build:static
```

La exportación queda en `out/`. Las pruebas contrastan los anuncios con sus secciones y comprueban que los tres tamaños de hexágono conservan los mismos recuentos.
