# NominaFlex · Despliegue (nominaflex-Script)

En este repositorio tenemos los archivos para levantar NominaFlex, nuestro sistema web de planilla y recursos humanos del proyecto final de Metodología para el Desarrollo de Sistemas (UTP, grupo 1M3211).

El sistema corre en 4 contenedores definidos en un solo `docker-compose.yml`:

| Contenedor | Qué hace | Puerto |
|---|---|---|
| `webapp` | Interfaz web (Flask + Gunicorn) | 80 (el único publicado) |
| `webapp-db` | PostgreSQL con los usuarios del sistema | interno |
| `api-service` | API REST (FastAPI + Uvicorn) | 8000, interno |
| `api-db` | PostgreSQL con empleados, marcaciones, vacaciones y planillas | interno |

La WebApp solo se comunica con su base de datos y con la API. La base de datos de la API solo la usa la API.

## Repositorios del proyecto

| Repositorio | Contenido |
|---|---|
| `nominaflex-webapp-` | Código de la WebApp |
| `nominaflex-api` | Código de la API |
| `nominaflex-Script` | `docker-compose.yml`, `.env.example` y script de inicialización |

## Cómo lo levantamos

Necesitamos Docker con Docker Compose. Los tres repositorios van en la misma carpeta, porque el compose construye las imágenes desde `../nominaflex-api` y `../nominaflex-webapp-`.

```bash
git clone <URL de nominaflex-api>
git clone <URL de nominaflex-webapp->
git clone <URL de nominaflex-Script>
cd nominaflex-Script

cp .env.example .env        # en PowerShell: Copy-Item .env.example .env
# en .env ponemos nuestras propias contraseñas (este archivo no se sube al repositorio)

docker compose up -d --build
docker compose ps
```

Luego entramos a http://localhost con el usuario administrador definido en `.env`.

## Usuario administrador inicial

La primera vez que arranca `webapp-db`, el script `initdb/webapp-db/01-init-admin.sh` crea la tabla de usuarios y el administrador inicial. La contraseña se guarda cifrada con bcrypt.

Las cuentas que se registran desde la pantalla de registro quedan inactivas hasta que el administrador las activa.

## Comandos útiles

```bash
docker compose logs -f api-service     # ver los registros de la API
docker compose down                    # detener los contenedores
docker compose down -v                 # detener y borrar los datos
```

## Seguridad

- El archivo `.env` tiene nuestras contraseñas reales, por eso lo dejamos fuera del repositorio con `.gitignore`. En el repositorio solo subimos `.env.example`, con valores de ejemplo.
- Solo publicamos el puerto 80 de la WebApp. La API y las dos bases de datos no son accesibles desde fuera de Docker.
- En las contraseñas de las bases de datos usamos solo letras y números, porque van dentro de la URL de conexión y algunos símbolos la rompen.
- El sistema funciona con HTTP en un entorno local. Si se llevara a producción, habría que agregar HTTPS delante del puerto 80.