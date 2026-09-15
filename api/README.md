# ⚙️ Backend API Service (`api`)

El módulo `api` es el servicio de backend de **Smart Product Backlog**. Está construido con **Python 3.12+** y **FastAPI**, estructurado bajo los principios de **Clean Architecture (Arquitectura Limpia)** y **Clean Code**.

---

## 🛠️ Tecnologías Utilizadas

- **Framework Web:** [FastAPI](https://fastapi.tiangolo.com/) (Asincrónico, OpenAPI integrado)
- **Lenguaje:** [Python 3.12+](https://www.python.org/)
- **Gestor de Paquetes y Entorno:** [`uv`](https://docs.astral.sh/uv/) (Astral)
- **Validación de Datos:** [Pydantic v2](https://docs.pydantic.dev/)
- **Testing:** [Pytest](https://docs.pytest.org/)

---

## 🏛️ Arquitectura Limpia (Clean Architecture & Clean Code)

El proyecto sigue estrictamente el patrón de **Clean Architecture**, dividiendo el código en 4 capas concéntricas. La regla fundamental es la **Regla de Dependencia**: *Las dependencias solo pueden apuntar hacia adentro (hacia el Dominio).*

```text
       +---------------------------------------------------+
       |                 PRESENTATION                      |
       |             (FastAPI Routers, HTTP)               |
       |   +-------------------------------------------+   |
       |   |               INFRASTRUCTURE              |   |
       |   |      (Database, Repositories, Config)     |   |
       |   |   +-----------------------------------+   |   |
       |   |   |            APPLICATION            |   |   |
       |   |   |        (Use Cases, DTOs)          |   |   |
       |   |   |   +---------------------------+   |   |   |
       |   |   |   |          DOMAIN           |   |   |   |
       |   |   |   |   (Entities, Interfaces)  |   |   |   |
       |   |   |   +---------------------------+   |   |   |
       |   +---|---------------------------------------+   |
       +-------|-------------------------------------------+
```

### 📐 Responsabilidad de cada Capa

1. **Capa de Dominio (`src/domain`):**
   - El núcleo del sistema. Contiene entidades puras de Python y reglas de negocio fundamentales.
   - **Regla Estricta:** Cero dependencias externas (no importa FastAPI, SQLAlchemy ni librerías web).
   - Contiene las interfaces abstractas de repositorios (`domain/repositories/`) y excepciones de dominio (`domain/exceptions.py`).

2. **Capa de Aplicación (`src/application`):**
   - Orquesta el flujo de datos desde y hacia las entidades de dominio para ejecutar casos de uso.
   - Contiene los **Casos de Uso (Use Cases)** y los **DTOs (Data Transfer Objects)**.
   - Depende únicamente de la capa de Dominio.

3. **Capa de Infraestructura (`src/infrastructure`):**
   - Implementa los detalles técnicos: conexiones a bases de datos (ORM), repositorios concretos y llamadas a servicios externos.
   - Carga variables de entorno utilizando `pydantic-settings`.

4. **Capa de Presentación (`src/presentation`):**
   - Maneja las peticiones HTTP, rutas de FastAPI (`src/presentation/api/`), validación de parámetros y respuestas JSON.
   - Utiliza inyección de dependencias (`src/presentation/dependencies.py`) para conectar la infraestructura con los casos de uso.

---

## 📁 Estructura del Código Fuente (`src/`)

```text
api/
├── pyproject.toml             # Configuración del proyecto Python y dependencias
├── uv.lock                    # Árbol de dependencias bloqueado
├── src/
│   ├── main.py                # Punto de entrada e inicialización de FastAPI
│   ├── domain/                # Capa 1: Entidades e Interfaces de Dominio
│   │   ├── models/            # Objetos de dominio
│   │   ├── exceptions.py      # Excepciones de negocio
│   │   └── repositories/      # Interfaces abstractas (Protocol / ABC)
│   ├── application/           # Capa 2: Casos de Uso y DTOs
│   │   ├── use_cases/         # Flujos y lógica de la aplicación
│   │   └── dtos/              # Schemas Pydantic de entrada/salida
│   ├── infrastructure/        # Capa 3: Persistencia y Adaptadores
│   │   ├── database/          # Modelos ORM y conexión a BD
│   │   ├── repositories/      # Implementaciones concretas de Repositorios
│   │   └── config.py          # Configuración global
│   └── presentation/          # Capa 4: Entrega HTTP / Web
│       ├── api/               # Controladores y rutas (v1, v2)
│       ├── dependencies.py    # Proveedores de inyección de dependencias
│       └── middleware/        # Middlewares y manejadores de excepciones
└── tests/                     # Pruebas unitarias e integración
    ├── unit/                  # Tests de Dominio y Casos de Uso
    └── integration/           # Tests de rutas de API e Infraestructura
```

---

## 🚀 Guía de Desarrollo e Instalación

### Prerrequisitos
- Python v3.12 o superior
- `uv` (Gestor de paquetes de Python)

### 1. Sincronizar e Instalar Entorno
```bash
cd api
uv sync
```

### 2. Ejecutar Servidor de Desarrollo
```bash
uv run fastapi dev src/main.py
```
El servidor backend se iniciará en `http://127.0.0.1:8000`.
- Documentación Swagger/OpenAPI interactiva: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Documentación ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 3. Ejecutar Pruebas (Testing)
```bash
uv run pytest
```

---

## 📦 Gestión de Paquetes con `uv`

- **Instalar un nuevo paquete de tiempo de ejecución:**
  ```bash
  uv add <nombre-paquete>
  # Ejemplo:
  uv add pydantic
  ```
- **Instalar un paquete de desarrollo:**
  ```bash
  uv add --dev <nombre-paquete>
  # Ejemplo:
  uv add --dev pytest
  ```
- **Actualizar dependencias:**
  ```bash
  uv lock --upgrade
  uv sync
  ```
- **Eliminar un paquete:**
  ```bash
  uv remove <nombre-paquete>
  ```
