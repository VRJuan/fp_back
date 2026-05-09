# App Financiera – Backend (FastAPI)

API REST para la gestión de finanzas personales. Permite registrar usuarios, autenticarse con JWT, registrar movimientos de ingresos y gastos, y consultar informes financieros.

**Stack:** Python 3 · FastAPI · SQLAlchemy · MySQL · Alembic

---

Requerimientos para desarrollo:
Python 3

## 1️⃣ Crear y activar el entorno virtual de python

## Crear

#### Windows en la carpeta donde clonamos el proyecto

```bash
  python -m virtualenv env
```

## Activar

## Git Bash (en widnows)

```bash
  source env/Scripts/activate
```

## 2️⃣ Instalar dependencias

```bash
  pip freeze > requirements.txt
```

## 3️⃣ Guardar y mantener dependencias

Cada vez que instales un paquete nuevo, actualiza requirements.txt:

```bash
  pip freeze > requirements.txt
```

## 5️⃣ Enecender el entorno virtual

Para encender el entorno virtual en localhost empleamos:

```bash
  uvicorn app.main:app --host 0.0.0.0 --port 80 --reload
```

## 4️⃣ Desactivar el entorno virtual (opcional)

Descativar el entorno virtual

```bash
  deactivate
```

## 5️⃣ Validar estado de las migraciones y ver historico

Ver historico

```bash
  alembic history
```

Ver estado actual

```bash
  alembic current
```

## 6️⃣ Correr migraciones

Aplicar las migraciones existentes

```bash
  alembic upgrade head
```

## 7️⃣ En caso de que se Modifican los Modelos

Generar una nueva migración

```bash
  alembic revision --autogenerate -m "mensaje del cambio"
```

Ejemplo

```bash
  alembic revision --autogenerate -m "Añadir campo nuevo en api_users"

```

## ignorar

Para editar el readme:

Creado en:
[Readme.so](https://readme.so/es/editor)

1️⃣ 2️⃣ 3️⃣ 4️⃣ 5️⃣ 6️⃣ 7️⃣ 8️⃣ 9️⃣ 🔟
