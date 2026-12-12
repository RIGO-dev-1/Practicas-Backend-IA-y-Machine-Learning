# Importador de inventario CSV a SQLite

Carga el inventario de un proveedor (`inventario.csv`) en una base SQLite sin
que el programa se caiga por datos malos y sin duplicar productos.

## Cómo ejecutarlo

Desde esta carpeta, con el entorno virtual activado:

```powershell
python importar.py inventario.csv
```

Al terminar imprime cuántos productos fueron insertados, actualizados, sin
cambios, rechazados y cuántos sku válidos se repetían en el archivo.

Genera dos archivos junto a `importar.py`:

- `tienda.db`: la base SQLite, con la tabla `productos`.
- `errores.csv`: las filas rechazadas, con su número de línea, la fila original y el motivo.

## Cómo ejecutar las pruebas

```powershell
python -m pytest -v
```

Las pruebas usan carpetas temporales, así que no tocan `tienda.db` ni `errores.csv`.

## Reglas de validación

Una fila se rechaza si:

- el `sku` o el `nombre` están vacíos, o falta alguna columna;
- el `precio` no es un número, no es finito (`NaN`, `Infinity`) o no es mayor que 0;
- el `precio` tiene más de 2 decimales;
- el `stock` no es un entero de 0 o más.

Si un `sku` válido se repite en el archivo, **gana la última fila**. Un `sku`
que ya está en la base se actualiza en vez de duplicarse.

## Decisiones de diseño

- **Precio en centavos (entero).** Se convierte con `Decimal` y se guarda como
  `INTEGER` (`349.50` se guarda como `34950`). Así no hay errores de redondeo
  como los de `float`, y detectar "sin cambios" es comparar dos enteros.
- **Precios con más de 2 decimales se rechazan**, en vez de redondearse en
  silencio, para no alterar el dato del proveedor.
- **Un sku inválido no cuenta como duplicado.** Solo se cuentan como duplicados
  las filas válidas cuyo sku ya apareció antes en el archivo.
- **Insertado, actualizado o sin cambios** se decide con un `SELECT` por sku
  antes de escribir, comparando nombre, precio y stock.

## Resultado esperado con el archivo de ejemplo

| Ejecución | Insertados | Actualizados | Sin cambios | Rechazados | Duplicados |
|---|---|---|---|---|---|
| Primera | 4 | 0 | 0 | 3 | 1 |
| Segunda | 0 | 0 | 4 | 3 | 1 |

## Archivos

- `importar.py`: `validar_fila`, `importar` y la ejecución por línea de comandos.
- `test_importar.py`: pruebas con pytest.
- `inventario.csv`: archivo de ejemplo del proveedor.
