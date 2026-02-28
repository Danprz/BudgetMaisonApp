# BudgetMaisonApp

Aplicación local de finanzas del hogar (MVP) para Daniel, Virginia y Aude.

## Stack elegido
- Backend: Python 3 + `http.server` (sin dependencias externas).
- Persistencia: SQLite local.
- Frontend: SPA HTML/CSS/JS vanilla (sin frameworks).
- Tests: `unittest` (stdlib).

## Requisitos
- Python 3.10+ (recomendado).
- Unix shell (macOS/Linux) para `make`.

## Comandos
```bash
make install
make migrate
make seed
make dev
```

La app queda disponible en:
- `http://127.0.0.1:8000`

## Tests
```bash
make test
```

Incluye tests unitarios mínimos para:
- cálculo de splits (`tests/test_splits.py`)
- cálculo de net worth (`tests/test_networth.py`)

## Convención de net worth individual
- Net worth hogar: activos totales - pasivos.
- Net worth individual: activos propios + parte igual de activos compartidos del hogar - parte igual de pasivos compartidos.

## Datos seed
El seed genera:
- personas: Daniel, Virginia, Aude
- categorías de gastos (módulo editable en pestaña Dépenses)
- gastos compartidos e individuales (con `equal`, `custom_percent` y `custom_fixed`)
- ingresos mensuales (salarios) en módulo separado de patrimonio
- pockets de patrimonio (hogar e individuales)
- snapshots/transacciones de patrimonio para tendencias mensuales.

## Build Windows
Para distribuir la app en un PC Windows sin instalar Python:

1. Deja preparada la base plantilla local:
```bash
make migrate
```

2. Ajusta en tu DB local lo que quieras entregar como plantilla:
- personas
- pockets
- categorías
- sin datos sensibles si no quieres compartirlos

3. En una máquina Windows, desde la carpeta del proyecto, ejecuta:
```bat
scripts\build_windows.bat
```

Si ya habías generado un `.exe` anterior, reconstruye desde cero con esta versión antes de probarlo otra vez.

Esto genera:
- `dist\BudgetMaison\BudgetMaison.exe`

### Qué hace el ejecutable
- Arranca el servidor local automáticamente.
- Abre el navegador en `http://127.0.0.1:8000` (o el siguiente puerto libre).
- Muestra una pequeña ventana con botones `Ouvrir BudgetMaison` y `Quitter`.
- Copia la base plantilla incluida en el ejecutable a la carpeta local del usuario.

### Dónde se guarda la base en Windows
- `%APPDATA%\BudgetMaison\budget_maison.db`

Ejemplo típico:
- `C:\Users\NOMBRE\AppData\Roaming\BudgetMaison\budget_maison.db`

### Notas
- El `.exe` debe construirse en Windows para Windows.
- Si SmartScreen muestra una advertencia al abrirlo por primera vez, es normal si el ejecutable no está firmado.
- El launcher usa como plantilla el archivo incluido `data/budget_maison.db`.
