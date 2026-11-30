# NetTrace

Prototipo educativo de blockchain para la trazabilidad de cambios de configuración en infraestructuras de telecomunicaciones. Modalidad B.

## Caso

Escenario de laboratorio de un operador, un contratista y un cliente de telecomunicaciones, con datos ficticios. Se registran huellas SHA-256 calculadas sobre archivos de configuración de muestra, no sus contenidos. Las configuraciones de `datos/configs/` son ejemplos sin credenciales, no datos de producción. Los actores son roles declarados, no identidades autenticadas.

## Ejecución (Windows PowerShell)

Desde la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src.main
```

En Linux, reemplazar `.\.venv\Scripts\python.exe` por `.venv/bin/python`.

## Notebook

Abrir `demo.ipynb` con Jupyter o VS Code desde la raíz del repositorio. En Colab, clonar el repositorio y cambiar el directorio de trabajo a su raíz antes de ejecutar las celdas. El notebook utiliza los módulos de `src/`, no una copia separada de la implementación.

## Estructura

- `src/`: bloque, cadena, persistencia, Merkle, red simulada, menú y medición.
- `tests/`: pruebas automáticas independientes.
- `datos/`: configuraciones ficticias y cadena JSON.
- `informe/`: mediciones CSV y gráfico PNG. El informe PDF está pendiente.

## Limitaciones

Simulación de nodos en un proceso, sin transporte de red ni firmas digitales. La identidad declarada y la veracidad inicial no están garantizadas. PoW didáctico de dificultad baja; una rama con suficiente trabajo puede reemplazar otra. Merkle exige una raíz de referencia confiable. Los cambios de configuración no se ejecutan automáticamente. No se implementa control de acceso real. Una base de datos con auditoría es preferible si los actores aceptan una autoridad central de confianza.

Las mediciones incluidas corresponden al entorno de ejecución inicial; ejecutar la opción 7 para generar datos del equipo utilizado en la defensa.
