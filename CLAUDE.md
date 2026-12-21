# Aurora Perfumes – catálogo web

Catálogo de Aurora Perfumes (Mendoza). Publicado en https://aurora-perfumes.tiendamendoza.workers.dev/
(Cloudflare Workers publica la carpeta `site/` automáticamente con cada push a `main`; config en wrangler.jsonc). Antes estaba en Netlify (auroraperfumesmza.netlify.app), que cobra créditos por publicación: no usar.

La dueña escribe en español rioplatense; responderle siempre en español.

## Estructura
- `src/data.js` – datos del catálogo (DATA árabes, DEC decants, EXT extractos, TUB tubitos, HOG hogar y auto, HMETA, OUT_A, OUT_T).
- `src/template.html` – diseño y lógica (carrito, pedido por WhatsApp, precios por cantidad).
- `src/fichas.js` – fichas de los originales para el test (PERFIL).
- `src/build.py` – genera `site/index.html`. Correr `python3 src/build.py` antes de cada commit.
- `site/img/` – fotos de las tarjetas (tubitos/extractos/hogar 600x750, árabes 640x640 jpg). `site/img/hd/` – misma clave en alta (hasta 1200x1500, fichas 1200x1200): la usa la galería del detalle si existe (build.py arma el set HD). Al sumar fotos de Drive, generar las dos (recorte 4:5 centro; card -resize 600x750 q85, hd -resize '1200x1500>' q86). La clave en data.js = nombre del archivo sin `.jpg`. Fotos que la dueña manda por chat (sin Drive) usan nombre descriptivo, ej. `ext-goddess`.
  - árabes: nombre libre (ej. `asad`), fondo blanco.
  - extractos: `ext-<driveId>`, tubitos: `tub-<driveId>`, hogar: `hog-<driveId>` (recorte 4:5).
  - fichas de notas (Fragrantica): `fic-<driveId>` (800x800), siempre como foto 2 del perfume en árabes, extractos y tubitos.
    Carpeta Drive `1cqaheS2d4KB78Fg3hr7rDXc0pbsxxCLB`. En la galería se ven enteras (sin recorte) y se abren grandes al tocarlas. La tarjeta nunca muestra la ficha: si el producto no tiene foto propia, muestra las iniciales.
- `site/fonts/montserrat.woff2` – tipografía (Montserrat, pedida por la dueña; no cambiarla).

## Fuente de datos: Google Sheet
ID `1HM9X4Zg8wNx-NHFNsy_i4lg3ma0UGu1vHTOJr_Tbugg`. Pestañas:
ÁRABES ORIGINALES · TUBITOS ÁRABES 35ML · EXTRACTOS 60ML · PERFUMINAS TEXTILES 250ML ·
DIFUSORES DE AMBIENTE 125ML · DIFUSORES PARA AUTO 10ML.

Cuando la dueña dice **"actualizá"**: leer todas las pestañas, comparar con `src/data.js`
(nombres, precios, stock SI/NO/PRÓXIMAMENTE, fotos por ID de Drive), aplicar los cambios, `python3 src/build.py`,
commit y push. Contarle qué cambió. Para comparar: bajar las 6 pestañas con get_spreadsheet (fields formattedValue) y correr `python3 -I tools/comparar_planilla.py <archivo.json>`.

Reglas de la planilla (si se la edita): todas las filas de producto 62px, SIN filas separadoras entre marcas
(se borraron el 23/10/2026; las marcas se separan por el recuadro de la columna A), bordes completos B:G,
columna A coloreada por marca. Ojo: las tablas de escala de precios están en I1:J8 de tubitos y extractos;
borrar filas enteras las rompe (usar insertRange/deleteRange solo en A:G). Stock de árabes: SI/NO/PRÓXIMAMENTE (desplegable de la tabla).
Las fotos de la planilla son imágenes flotantes (la API no las puede poner ni mover). Para cargarlas/corregirlas la dueña
corre `ponerFotos` (tools/ponerFotos.gs, ya pegado en Extensiones → Apps Script de la planilla): borra las fotos de árabes,
tubitos y extractos y pone las mismas de la página (B = foto, C = ficha), usando `site/fotos-planilla.json` que genera build.py.
Si la dueña corrió `activarAutomatico`, un disparador cada 10 min corre `automatico`: si cambió fotos-planilla.json
rehace las fotos solo (no hace falta pedirle nada). Si no, después de agregar fotos: pedirle que corra `ponerFotos`.

## Reglas de negocio
- Stock en la planilla: SI · NO (sin stock, `OUT_A`/`OUT_T`/ok=0) · PRÓXIMAMENTE (mercadería en camino: `SOON_A` en data.js; la tarjeta se ve en blanco y negro con el cartel "Próximamente" y no se puede agregar al pedido). Cuenta regresiva "Llega en 02:07:36:10" (días:horas:min:seg, sin letras): `SOON_AT` en data.js ({"*": fecha ISO con -03:00} para todos, o por nombre); sin fecha o vencida muestra "Próximamente". `HIDE_SOON=true` en data.js oculta de la página los árabes Próximamente (la planilla no cambia); al llegar la mercadería: sacarlos de SOON_A y/o poner HIDE_SOON=false. `HIDE_OUT=true` oculta también los árabes sin stock (OUT_A). `HIDE_OUT_E=true` oculta los extractos sin stock (ok=0).
- Precio de árabes desde factura del proveedor: costo US$ × 1750 (dólar desde 29/11/2026; antes 1630), + 21000 minorista / + 16000 mayorista, redondeado para arriba a $1.000. Los costos que pasa la dueña por chat ya incluyen el +2 US$; los de las facturas de Pacote no (el 29/11 se repreció todo con costo real × 1750 y la dueña pidió no bajar ningún precio: solo se aplicaron las subas). Si los productos ya están cargados, solo se les vuelve a dar stock: no se recalcula el precio. Perfumes de diseñador y nicho (ej. Jean Paul Gaultier, Xerjoff): + 40000 minorista en vez de + 21000 (desde 07/11/2026); el mayorista sigue siendo minorista − 5000. Los precios de productos existentes no se tocan hasta que la dueña lo pida.
- Promo especial de árabes: `PROMO_A` en data.js {"NOMBRE":[precio, "motivo"]}: precio único (min y may), cartel "Promo especial", precio viejo tachado. La planilla mantiene el precio normal (no tocar al sincronizar).
- Árabes: 100% originales; mayorista desde 4 unidades combinadas.
- Decants originales (desde 18/11/2026): perfumes de diseñador/nicho abiertos y fraccionados en 5 ml y 10 ml. `DEC` en data.js: [marca,[[perfume,[[ml,precio,stock 1/0,foto],...]]]]; precio 0 = se muestra "Precio a consultar" con botón que abre WhatsApp a Ana (pedido de la dueña: no ocultarlos aunque falte el precio). Cada tamaño es un ítem y una tarjeta aparte (pedido de la dueña: 5 perfumes = 10 ítems); el detalle tiene "También en X ml". Agrupados por marca como el resto. Título de la sección: "Decants". Cada decant muestra "Rinde aprox. N atomizaciones" (SPRAYS_ML=18 por ml en template: 5 ml ≈ 90, 10 ml ≈ 180, dato de la dueña). Fotos `dec-<perfume>-<ml>` (placas cuadradas que manda la dueña, 720x720 + hd 1350). Sin mayorista. Pestaña DECANTS en la planilla (sheetId 804475772, creada 18/11/2026): calculadora de precios, una fila por perfume: costo por ml = precio de venta de la botella en la página / ml; costo decant = ml × costo/ml + frasco (5 ml $1.700, 10 ml $1.800) + bolsa holo $200 + sticker (provisorio $150); precio = costo × multiplicador (5 ml x1,75, 10 ml x1,6 desde 18/11 noche; antes x2 y x1,75; se probaron x1,4 y x1,9 en 10 ml) redondeado arriba a $1.000. Parámetros en M1:N7. Los precios de DEC en data.js se copian de G (5 ml) y J (10 ml) cuando la dueña lo pide (comparar_planilla todavía no lee esta pestaña).
- Extractos 60 ml y tubitos 35 ml: inspirados, NO originales (mantener el aviso). Precio por escala (TIERS en template).
- Extractos: 1 u $20.000 · 2+ $15.000 · 5+ $13.000 · 10+ $11.000 · 20+ $10.000 (desde 06/11/2026; antes $9.500; la escala de 40+ a $9.000 se sacó el 26/10/2026).
- Tubitos: 1 u $4.000 · 10+ $2.600 · 20+ $2.000 · 60+ $1.900 · 100+ $1.800. Caja surtida x20 (aromas a elección del local, no se eligen) $36.000: producto aparte (B|BOX en template, foto tub-caja-surtida), no suma a la escala de tubitos.
- Hogar y auto: mayorista desde 10 unidades combinadas entre difusores. Las perfuminas textiles se sacaron de la página el 17/11/2026 (la pestaña sigue en la planilla; comparar_planilla la ignora porque no está en HOG).
- Precios por cantidad: tablas siempre visibles (sin desplegables). La dueña prefiere las tablas (se probó una fila de "pastillas" el 18/11/2026 y pidió volver). Debajo de la tabla, botón "Ver fragancias disponibles" que baja a la lista, para que se note que abajo están los productos. Texto de presentación de cada categoría: 1-2 renglones. El aviso de "no originales" de extractos y tubitos va al final de la lista y en cada detalle.
- Detalle de producto: botón "Compartir" (arriba a la izquierda). Enlace directo `?p=<categoría>-<marca>-<nombre>` (slug en template) abre ese producto.
- Detalle de producto: "Te puede gustar" (4 parecidos en stock de la misma categoría: misma primera palabra, misma marca, precio cercano; función similar() en template).
- Botón de WhatsApp en la barra fija (al lado del carrito), sin botón flotante. Botón "volver arriba" abajo a la derecha. Encabezado compacto en celular (sin el texto de presentación). "Ocultar sin stock" solo aparece si la categoría tiene productos sin stock.
- WhatsApp de pedidos: dos opciones al enviar el pedido: Ana 5492612420544 (WA) y Juan Cruz 5492616812944 (WA2). El botón "Enviar" de la barra del pedido abre el pedido para elegir. Las consultas (barra y detalle) van a Ana.

## Stock en vivo y /admin (desde 17/12/2026)
- `/admin` (site/admin/index.html, generado por build.py desde src/admin.html): Juan Cruz (cuenta propia, GitHub juancruzruffa) y la dueña cargan la CANTIDAD de cada original y extracto con un PIN. Sin enlace desde la página, noindex.
- Habla con `tools/stockApi.gs`, publicado como aplicación web desde el Apps Script de la planilla (Ejecutar como: yo; acceso: cualquier usuario). PIN en Propiedades del script (`PIN`). Su enlace va en `STOCK_API` de data.js (vacío = todo funciona como antes, solo con data.js).
- Columna H "CANTIDAD" en ÁRABES ORIGINALES y EXTRACTOS 60ML. Al guardar una cantidad el script pone G en SI (>0) o NO (0).
- La página lee G de la planilla al abrirse (loader al final de template.html; el script principal es `<script type="text/plain" id="app">` y corre después) y pisa OUT_A, SOON_A y el ok de EXT. Guarda la última respuesta en localStorage. Si la respuesta llega cuando la página ya se mostró (espera hasta 3 s) y el stock mostrado es distinto (`stockViejo` en template), recarga una vez por sesión; el pedido no se pierde. Igual conviene mantener data.js al día: es el respaldo si la planilla no responde.
- Al marcar stock a mano (pedidos por chat): cambiar G como siempre y, si la fila tiene CANTIDAD, ponerla en 0 al sacar del stock, para que no queden desparejas.

## Test "¿Cuál es tu perfume ideal?" (desde 21/12/2026, pedido de Juan Cruz)
- Botón "¿No sabés cuál elegir?" arriba de los originales. Enlace para compartir: `/test/` (lo genera build.py, con título propio para WhatsApp) → abre `/?test`. 7 preguntas; recomienda 1 original + 2 alternativas de precios distintos, solo con stock en vivo.
- Fichas en `src/fichas.js` (`PERFIL`): para quién, 2 olores, 2 momentos, época, intensidad, 2 estilos, frase (los valores posibles están arriba del archivo; el primero pesa más). Al sumar un original nuevo, agregarle la ficha (build.py avisa "SIN FICHA"; sin ficha no se recomienda). Salieron de una planilla borrador que está en el Drive de Juan Cruz ("Test perfume ideal - fichas de originales (borrador)"); esa planilla quedó con las opciones viejas (desde el 21/12 hay 8 olores, 5 momentos con Playa y 8 estilos): manda fichas.js.
- Las opciones de olor, momento y estilo se muestran solo si algún perfume en stock del género elegido las cumple (`tpOpc`): ej. "Brisa de mar" no aparece para mujer mientras no haya uno.
- "Para quién": ojo, Fragrantica marca "hombres y mujeres" a muchos que tiran a hombre. Unisex es solo el que se le vendería tranquilo a una mujer; ante la duda (ej. inspirado en un perfume masculino, como Rayhaan Elixir), va Masculino. Nunca se recomienda un masculino a una mujer ni al revés.
- Descuento: `TEST_DESC=5000` en data.js (0 = sin descuento). 1 unidad de cada uno de los 3 perfumes del último resultado, solo a precio minorista: no se suma al mayorista (4+) ni a `PROMO_A`. Queda guardado en el navegador del cliente (`tp-desc`). En el pedido de WhatsApp figura como [TEST: -$5.000]. No se anuncia antes de hacer el test. La planilla no cambia.
- Para regalo no se recomiendan los que están en `PROMO_A` (ej. vienen sin envoltorio).
