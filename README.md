# NominaFlex · WebApp (nominaflex-webapp-)

Interfaz web de NominaFlex (Flask + Jinja2 + Bootstrap 5, Gunicorn). Guarda los usuarios en `webapp-db` (PostgreSQL) con la contraseña en hash **bcrypt** y consume la API para todo lo demás. No tiene acceso a la base de la API.

El despliegue completo está en el repositorio `nominaflex-Script`.

## Pantallas

| Ruta | Caso de uso | Nivel |
|---|---|---|
| `/login`, `/logout` | CU-01, CU-02 | — |
| `/register` | CU-03 (alta de cuenta, inactiva hasta que un administrador la active) | — |
| `/users` | CU-03 (activar, desactivar y asignar nivel) | Administrador |
| `/employees/new` | CU-04 | Operador |
| `/employees/<id>/edit` | CU-05 | Administrador |
| `/employees` | CU-06 | Operador |
| `/attendance` | CU-07, CU-08 | Operador |

Esta versión (MVP) cubre CU-01 a CU-08 de la Asignación 5. Vacaciones (CU-09, CU-10) y planilla (CU-11, CU-12) se agregan en la entrega final.

La WebApp oculta lo que el nivel no permite, pero la autoridad real es la API (responde 403).

## Seguridad

- Contraseñas con bcrypt (factor 12), mínimo 8 caracteres.
- Token de la API en la sesión (cookie firmada, `HttpOnly`, 30 min). Si la API responde 401, se cierra la sesión.
- Token anti-CSRF en todos los formularios `POST`.
- Mensaje de login genérico; el estado «pendiente de activación» solo se muestra con la contraseña correcta.

## Desarrollo local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest                      # pruebas del cliente de la API (sin red)
```

Variables de entorno: `SECRET_KEY`, `DATABASE_URL`, `SERVICE_KEY`, opcional `API_URL` (por defecto `http://api-service:8000`).
Bootstrap se carga desde la CDN de jsDelivr: el navegador necesita Internet.
