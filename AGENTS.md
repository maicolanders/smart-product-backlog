# 🤖 Agent Directives & Repository Index (`AGENTS.md`)

Este documento establece las reglas generales, guías de arquitectura y mejores prácticas para todos los **agentes de Inteligencia Artificial** y desarrolladores que trabajen en este repositorio (`smart-product-backlog`).

---

## 📚 Índice de Documentación y Referencias Principales

Antes de comenzar cualquier tarea de desarrollo o refactorización, los agentes **deben consultar** los archivos de documentación correspondientes para comprender las especificaciones y reglas del área afectada:

| Área | Documento Principal | Descripción / Contenido Clave |
| :--- | :--- | :--- |
| **Proyecto Raíz** | [`README.md`](./README.md) | Visión general del proyecto, conceptos de arquitectura, prerrequisitos e instalación básica. |
| **Frontend Web** | [`web/README.md`](./web/README.md) | Especificaciones de Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4 y estructura `app/`. |
| **Diseño UI** | [`web/DESIGN_SYSTEM.md`](./web/DESIGN_SYSTEM.md) | Paleta de color, tipografía, espaciado, iconografía y patrones de componentes extraídos del diseño de referencia. Tokens ejecutables en [`web/app/styles/design-tokens.css`](./web/app/styles/design-tokens.css). **Obligatorio consultar antes de construir cualquier UI.** |
| **Backend API** | [`api/README.md`](./api/README.md) | Especificaciones de FastAPI, Python 3.12+, `uv`, y Clean Architecture (4 capas). |
| **Backend Rules** | [`api/AGENTS.md`](./api/AGENTS.md) | Reglas estrictas de Clean Code, inversión de dependencias y patrones de diseño para la API. |
| **Base de Datos** | [`database/README.md`](./database/README.md) | Modelo relacional, SQLAlchemy 2.0, esquemas SQL y flujo de migraciones con Alembic. |
| **Contenedores** | [`docker/README.md`](./docker/README.md) | Orquestación con `docker-compose`, Dockerfiles multi-stage y variables de entorno. |

---

## ⚡ Reglas de Eficiencia de Tokens (Token Saving Directives)

Para mantener las conversaciones ágiles, reducir costos de cómputo y evitar la saturación del contexto de trabajo, todos los agentes deben cumplir estrictamente las siguientes reglas:

### 1. Lectura Focalizada de Código (No Snippet Bloat)
- **NO** leas archivos masivos completos si solo necesitas modificar una función o un componente.
- Utiliza la herramienta `grep_search` para ubicar el símbolo o función exacta.
- Al usar `view_file`, especifica un rango acotado de líneas (`StartLine` y `EndLine`).
- **NUNCA** leas ni inspecciones carpetas de dependencias o archivos autogenerados como `node_modules/`, `.next/`, `.venv/` o `uv.lock`.

### 2. Respuestas Concisas y Basadas en Evidencia
- Responde de forma clara y directa. Omite explicaciones extensas sobre código no modificado.
- Presenta resúmenes ejecutivos del trabajo realizado y muestra solo los diffs o snippets de código relevantes.

### 3. Reutilización de Patrones Existentes
- Antes de escribir nuevas utilidades o componentes desde cero, verifica si ya existe una abstracción similar en el código.
- Sigue las convenciones existentes para DTOs, Use Cases, servicios de fetch y componentes visuales.

### 4. Ejecución Directa de Comandos
- No ejecutes comandos repetitivos en bucle para polling de estado. Deja que los procesos asíncronos finalicen o ejecuta verificaciones puntuales.

### 5. Codigo simple
- No escribas codigo complejo si no es necesario ni redundante.


---

## 🎯 Flujo de Trabajo Full-Stack (Backend, Frontend y Base de Datos)

Al desarrollar o ampliar funcionalidades en la aplicación, sigue este flujo sistemático, aunque no siempre es necesario:

```text
  1. Base de Datos (ORM / Migration) ➔ 2. Dominio (Entity / Interface) ➔ 3. Aplicación (Use Case / DTO)
                                                                                  │
  5. UI Frontend (Component / Page)   4. Presentación API (Router / Dep) ◄───────┘
```

### 🗄️ 1. Base de Datos (`database/` & `api/src/infrastructure/database/`)
- Los archivos de la base de datos estan en `database/` y `api/src/infrastructure/database/`. 
- Define o modifica el modelo ORM en `api/src/infrastructure/database/models/`.
- Genera la migración correspondiente con Alembic:
  ```bash
  cd api && uv run alembic revision --autogenerate -m "nombre_cambio"
  ```
- Aplica la migración:
  ```bash
  uv run alembic upgrade head
  ```

### ⚙️ 2. Backend API (`api/src/`)
Respeta la regla de dependencia de **Clean Architecture**:
1. **Dominio (`src/domain/`):** Crea o actualiza la entidad pura y la interfaz abstracta del repositorio (`repositories/`).
2. **Aplicación (`src/application/`):** Crea el Caso de Uso (`use_cases/`) y los esquemas Pydantic (`dtos/`).
3. **Infraestructura (`src/infrastructure/`):** Implementa el repositorio concreto que interactúa con la base de datos.
4. **Presentación (`src/presentation/`):** Crea el endpoint en FastAPI (`api/v1/`), añade la inyección de dependencias en `dependencies.py` y expón la ruta.

### 🌐 3. Frontend Web (`web/app/`)
1. **Servicio API:** Agrega la función de petición HTTP tipada en TypeScript para consumir el nuevo endpoint de la API.
2. **Componente React:** Crea componentes pequeños, reutilizables e interactivos (marca `'use client'` solo si requieren estado local o eventos).
3. **Página Next.js:** Ensambla la vista en `app/` aprovechando Server Components siempre que sea posible.
4. **NUNCA** dejes credenciales en el frontend. El usuario debe estar logueado en el frontend para consumir los servicios del backend.
5. **Diseña las vistas pensando en mobile first y luego escala a desktop.**
6. **Usa shadcn/ui para los componentes, con Tailwind CSS para el estilizado.**
7. **Ten presente reutilizar componentes, antes de crear uno nuevo, verifica si ya existe uno similar en el código.**
8. **Ten presente que el frontend no debe conocer la estructura de la base de datos.**
9. **Ten presente que el frontend no debe conocer la estructura del backend.**
10. **Ten presente usar TypeScript para tipar las peticiones HTTP y las respuestas.**
11. ** Header, Footer, Sidebar, Navbar u Similares deben ser componentes globales y reutilizables.**
12. **Todo tipo de dato en el frontend debe estar tipado.**
13. **Los componentes deben ser lo mas simples y reutilizables posible.**


### 🔐 4. Security
- No expongas información sensible en el código.
- No dejes contraseñas en el código.
- No dejes claves en el código.
- Siempre que trabajes con la base de datos, asegurate de que la información sensible este encriptada.
- En el archivo .env.example, no dejes claves reales, deja claves de ejemplo.
- No dejes contraseñas ni claves en el historial de conversaciones.
- Ten presente las reglas de seguridad que define OWASP para aplicaciones web y APIs.
- JWT y Bcrypt deben ser usados para la autenticación y autorización de los usuarios.
-

## 🛠️ Comandos Rápidos de Referencia

| Tarea | Comando | Directorio |
| :--- | :--- | :--- |
| **Iniciar Backend API** | `uv run fastapi dev src/main.py` | `api/` |
| **Ejecutar Tests Backend** | `uv run pytest` | `api/` |
| **Agregar Paquete Python** | `uv add <paquete>` | `api/` |
| **Iniciar Frontend Web** | `npm run dev` | `web/` |
| **Compilar Frontend** | `npm run build` | `web/` |
| **Agregar Paquete Node** | `npm install <paquete>` | `web/` |
| **Levantar con Docker** | `docker compose up -d --build` | Raíz (`./`) |
