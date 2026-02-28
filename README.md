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
