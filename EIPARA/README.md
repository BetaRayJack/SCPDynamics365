# E.I.P.A.R.A.

Terminal local de investigación y consulta documental. Esta entrega implementa la estructura inicial y el catálogo SQLite de niveles y fuentes. No incluye navegación, viajes, combate ni otros sistemas de juego.

Este proyecto se mantiene separado del código Dynamics 365, agrupado en la carpeta hermana `Dynamics365/`.

## Requisitos

- Windows 11.
- Python 3.12 o superior.

SQLite forma parte de Python. Textual y Rich son dependencias de ejecución; Pytest y pytest-asyncio se instalan para desarrollo y pruebas.

## Instalación y ejecución

Abre PowerShell en la carpeta `EIPARA`:

```powershell
winget install --id Python.Python.3.12 --exact
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m eipara
```

Si Python 3.12 ya está instalado, omite la primera línea. Si el lanzador `py` no está disponible, sustituye la segunda línea por:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
```

La ruta anterior corresponde a la instalación por usuario predeterminada de Python.org; si elegiste otra ubicación, usa la ruta de ese intérprete. La aplicación crea su base local al iniciarse.

Para ejecutar las pruebas:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Uso de la terminal

- `help`: muestra los comandos disponibles.
- `levels`: enumera los niveles registrados.
- `level 0`: consulta el expediente del Nivel 0.
- `sources`: enumera las fuentes documentales registradas.
- `exit`: cierra la aplicación.

La terminal no ejecuta comandos del sistema operativo. Los comandos desconocidos se rechazan.

## Persistencia y datos documentales

Por defecto, la base de datos y el registro de errores se guardan en:

```text
%LOCALAPPDATA%\EIPARA\
```

Puedes cambiar esa ubicación con la variable de entorno `EIPARA_DATA_DIR`. La base contiene las tablas `levels`, `document_sources` y `level_sources`, con claves foráneas habilitadas.

`src/eipara/data/levels/0.json` registra únicamente el identificador y nombre del Nivel 0, deja los detalles desconocidos vacíos y marca el expediente como incompleto/no verificado. No afirma datos canónicos ni inventa una fuente. Los cambios en ese JSON se incorporan al iniciar la aplicación.

## Archivos principales

- `pyproject.toml`: versión mínima de Python, dependencias, empaquetado y configuración de Pytest.
- `src/eipara/__main__.py`: configuración de registro, inicialización de la base y entrada de consola.
- `src/eipara/app/config.py`: rutas locales de datos configurables por entorno.
- `src/eipara/database/schema.sql`: esquema SQLite inicial.
- `src/eipara/database/manager.py`: conexiones SQLite con claves foráneas e inicialización del esquema.
- `src/eipara/domain/models.py`: modelos tipados de expedientes y fuentes.
- `src/eipara/repositories/`: lecturas y escrituras parametrizadas del catálogo y sus fuentes.
- `src/eipara/services/catalog_service.py`: capa de consulta entre terminal y repositorios.
- `src/eipara/ui/`: terminal Textual y tema institucional.
- `src/eipara/data/levels/0.json`: expediente inicial deliberadamente incompleto y no verificado.
- `tests/`: pruebas del esquema, catálogo y comandos de la terminal.

## Alcance no implementado

No están implementados el grafo de niveles, conexiones dirigidas, navegación, semillas de partida, mapas, guardado de partidas, inventario, supervivencia, entidades, combate ni escuadrones. No hay conexiones cargadas, pues no se ha proporcionado una fuente verificada para ellas.
