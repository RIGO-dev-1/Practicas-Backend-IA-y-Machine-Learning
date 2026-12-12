# Practicas-Backend-IA-y-Machine-Learning

Resolución de ejercicios orientados a Backend, IA y Machine Learning.

Cada ejercicio vive en su propia carpeta y tiene su propio README con las
instrucciones para ejecutarlo.

## Ejercicios

| # | Ejercicio | Tecnologías |
|---|---|---|
| 1 | [Importar un inventario CSV con errores a SQLite](1-inventario_con_errores_python_sqlite/README.md) | Python, `csv`, `sqlite3`, `decimal`, pytest |

## Entorno

El proyecto usa [uv](https://docs.astral.sh/uv/) y Python 3.13 o superior.

```powershell
uv sync
.\.venv\Scripts\Activate.ps1
```

Para ejecutar las pruebas de un ejercicio, entra a su carpeta y corre:

```powershell
python -m pytest -v
```
