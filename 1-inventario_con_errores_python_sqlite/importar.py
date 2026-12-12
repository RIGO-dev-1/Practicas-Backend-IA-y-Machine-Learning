import os
import sys
import csv
from decimal import Decimal, InvalidOperation
import sqlite3

def validar_fila(fila: dict) -> tuple[dict | None, str | None]:
    sku = fila.get("sku")
    nombre = fila.get("nombre")
    precio = fila.get("precio")
    stock = fila.get("stock")

    for campo in ("sku", "nombre", "precio", "stock"):
        if fila.get(campo) is None:
            return None, f"Falta la columna '{campo}'"

    sku_limpio = sku.strip()
    nombre_limpio = nombre.strip()
        
    if sku_limpio == "":
        error = "Clave 'sku' vacia"
        return None, error
    if nombre_limpio == "":
        error = "Nombre vacio"
        return None, error
    try:
        precio_decimal = Decimal(precio)
    except InvalidOperation:
        error = "Precio no es un numero"
        return None, error
    if not precio_decimal.is_finite():
        error = "Precio no es un numero valido"
        return None, error
    if precio_decimal <= 0:
        error = "Precio debe ser mayor que 0"
        return None, error
    centavos = precio_decimal * 100
    if centavos != centavos.to_integral_value():
        error = "Precio con mas de 2 decimales"
        return None, error
    try:
        stock_int = int(stock)
    except ValueError:
        error = "Stock no es un numero entero"
        return None, error
    if stock_int < 0:
        error = "Stock debe ser 0 o mayor"
        return None, error
    return {"sku": sku_limpio, "nombre": nombre_limpio, "precio": int(centavos), "stock": stock_int}, None


def importar(ruta_csv: str, ruta_db: str) -> dict:
    with open(ruta_csv, "r", newline="", encoding="utf-8") as archivo_csv:
        lector_csv = csv.DictReader(archivo_csv)
        validas = {}
        rechazadas = []
        duplicados = 0

        for fila in lector_csv:
            fila_limpia, error = validar_fila(fila)
            if error is not None:
                num_linea = lector_csv.line_num
                rechazadas.append({"linea": num_linea, "fila": fila, "motivo": error})
            else:
                if fila_limpia["sku"] in validas:
                    duplicados += 1
                validas[fila_limpia["sku"]] = fila_limpia

    insertados = 0
    actualizados = 0
    sin_cambios = 0

    conexion = sqlite3.connect(ruta_db)
    cursor = conexion.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        sku TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        precio_centavos INTEGER NOT NULL,
        stock INTEGER NOT NULL
    )
    """)

    for fila in validas.values():
        nuevos = (fila["nombre"], fila["precio"], fila["stock"])
        existente = cursor.execute(
            "SELECT nombre, precio_centavos, stock FROM productos WHERE sku = ?",
            (fila["sku"],),
        ).fetchone()

        if existente is None:
            cursor.execute(
                "INSERT INTO productos (sku, nombre, precio_centavos, stock) VALUES (?, ?, ?, ?)",
                (fila["sku"], *nuevos),
            )
            insertados += 1
        elif existente != nuevos:
            cursor.execute(
                "UPDATE productos SET nombre = ?, precio_centavos = ?, stock = ? WHERE sku = ?",
                (*nuevos, fila["sku"]),
            )
            actualizados += 1
        else:
            sin_cambios += 1

    conexion.commit()
    conexion.close()

    ruta_errores = os.path.join(os.path.dirname(os.path.abspath(ruta_csv)), "errores.csv")
    with open(ruta_errores, "w", newline="", encoding="utf-8") as archivo_errores:
        escritor = csv.writer(archivo_errores)
        escritor.writerow(["linea", "fila_original", "motivo"])
        for rechazo in rechazadas:
            original = ",".join("" if v is None else str(v) for v in rechazo["fila"].values())
            escritor.writerow([rechazo["linea"], original, rechazo["motivo"]])

    return {
        "insertados": insertados,
        "actualizados": actualizados,
        "sin_cambios": sin_cambios,
        "rechazados": len(rechazadas),
        "duplicados": duplicados,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python importar.py inventario.csv")
        sys.exit(1)
    ruta_csv = sys.argv[1]
    if not os.path.isfile(ruta_csv):
        print(f"No se encontro el archivo: {ruta_csv}")
        sys.exit(1)
    carpeta_e1 = os.path.dirname(os.path.abspath(__file__))
    ruta_db = os.path.join(carpeta_e1, "tienda.db")
    resumen = importar(ruta_csv, ruta_db)
    print(f"Insertados: {resumen['insertados']}")
    print(f"Actualizados: {resumen['actualizados']}")
    print(f"Sin cambios: {resumen['sin_cambios']}")
    print(f"Rechazados: {resumen['rechazados']}")
    print(f"Duplicados en el archivo: {resumen['duplicados']}")