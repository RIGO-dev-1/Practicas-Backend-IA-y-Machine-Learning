from importar import importar, validar_fila

# El inventario del enunciado, escrito como texto
INVENTARIO = """sku,nombre,precio,stock
TEC-001,Teclado mecánico,899.00,15
MOU-002,Mouse inalámbrico,349.50,40
MON-003,"Monitor 24"" Full HD",2899.00,8
CAB-004,Cable HDMI,-50,100
AUD-005,Audífonos,599.00,tres
,Webcam HD,450.00,10
TEC-001,Teclado mecánico RGB,949.00,20
USB-006,"Memoria USB, 64GB",129.00,0
"""


# 1. validar_fila: una fila buena sale limpia
def test_validar_fila_valida():
    fila, error = validar_fila(
        {"sku": " A-1 ", "nombre": "Algo", "precio": "10.50", "stock": "5"}
    )
    assert error is None
    assert fila == {"sku": "A-1", "nombre": "Algo", "precio": 1050, "stock": 5}


# 2. validar_fila: una fila mala se rechaza con su motivo
def test_validar_fila_rechaza_precio_negativo():
    resultado, error = validar_fila(
        {"sku": "A-1", "nombre": "Algo", "precio": "-50", "stock": "5"}
    )
    assert resultado is None
    assert "Precio" in error


# 3. importar: ejecutarlo dos veces no duplica nada
def test_importar_dos_veces(tmp_path):
    ruta_csv = tmp_path / "inventario.csv"
    ruta_csv.write_text("sku,nombre,precio,stock\nA-1,Algo,10.00,5\n", encoding="utf-8")
    ruta_db = tmp_path / "tienda.db"

    primera = importar(str(ruta_csv), str(ruta_db))
    assert primera["insertados"] == 1
    assert primera["sin_cambios"] == 0

    segunda = importar(str(ruta_csv), str(ruta_db))
    assert segunda["insertados"] == 0
    assert segunda["sin_cambios"] == 1


# 4. importar el inventario completo del enunciado, dos veces
def test_tabla_del_enunciado(tmp_path):
    ruta_csv = tmp_path / "inventario.csv"
    ruta_csv.write_text(INVENTARIO, encoding="utf-8")
    ruta_db = tmp_path / "tienda.db"

    primera = importar(str(ruta_csv), str(ruta_db))
    assert primera == {
        "insertados": 4,
        "actualizados": 0,
        "sin_cambios": 0,
        "rechazados": 3,
        "duplicados": 1,
    }

    segunda = importar(str(ruta_csv), str(ruta_db))
    assert segunda == {
        "insertados": 0,
        "actualizados": 0,
        "sin_cambios": 4,
        "rechazados": 3,
        "duplicados": 1,
    }
