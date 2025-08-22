# Call Center PoC (Django + DRF)

Dos servicios Django:
- `bank_api`: **mock API** del banco (CRUD de clientes y pagos).
- `callcenter_api`: API del **call center** (login JWT, debtors, reports, cases, validation).

## Opciones de ejecución

### A) Dos servicios reales (recomendado)
En dos terminales:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1) Banco
cd bank_api
python manage.py migrate
python manage.py createsuperuser  # opcional
python manage.py runserver 7000

# 2) Call center
cd ../callcenter_api
python manage.py migrate
python manage.py createsuperuser  # usuario agente
# Config: .env con BANK_API_URL si no usas el default
python manage.py runserver 8000
```

### B) Modo **mock** (sin levantar bank_api)
El callcenter puede simular respuestas del banco con datos locales:
1. En `callcenter_api/.env` coloca `MOCK_BANK=1`.
2. Usa los endpoints del callcenter normalmente; los deudores y pagos
   se leerán/registrarán en `callcenter_api/mock_bank_storage.json`.

> Puedes alternar: si `MOCK_BANK=0` (o ausente) llama al `bank_api` real.

## Endpoints clave

- JWT: `POST /api/token/`
- Deudores: `GET /api/debtors/`
- Reportes: `POST /api/reports/` (outcome: `PAGO|PROMESA|NO_CONTESTA|NO_PAGO`)
- Casos: `GET /api/cases/`
- Validación: `POST /api/validate/payments/`

### Banco (si lo usas)
- Clientes: `GET/POST /api/clients/` (+ filtros `?condition=DEBTOR` y `?dni=`)
- Set condition: `PATCH /api/clients/{id}/set_condition/`
- Status: `GET /api/clients/{id}/status/`
- Pagos: `GET/POST /api/payments/`

## Semillas rápidas

```bash
# crear cliente deudor
curl -X POST http://localhost:7000/api/clients/ -H "Content-Type: application/json" -d '{"dni":"12345678","full_name":"Juan Pérez","phone":"+51911111111","account":"001-123","condition":"DEBTOR","comments":"mora 60d","balance":"350.00"}'

# token agente
curl -X POST http://localhost:8000/api/token/ -H "Content-Type: application/json"  -d '{"username":"<tu_user>","password":"<tu_pass>"}'
```

## Notas de mock
- El archivo `mock_bank_storage.json` persiste clientes y pagos básicos para pruebas rápidas.
- La validación de pagos en modo mock marca pago "reciente" si existe un pago registrado en los últimos 7 días.
