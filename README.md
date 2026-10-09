# 🚀 Smart Product Backlog

Bienvenido a **Smart Product Backlog**, una plataforma inteligente para la gestión y optimización de backlogs de productos de software. Este proyecto combina una interfaz web moderna y dinámica con un motor de backend potente y escalable.

---

## 📌 ¿Qué es este Proyecto?

**Smart Product Backlog** es una solución web integral diseñada para ayudar a equipos de desarrollo, Product Owners y Scrum Masters a organizar, priorizar y gestionar las historias de usuario y tareas de un producto de software de forma clara, ágil e inteligente.

El proyecto está dividido en varios componentes independientes que trabajan juntos de manera coordinada:

- **Frontend (Web):** La interfaz visual donde los usuarios interactúan, ven tableros, organizan tareas y gestionan el backlog.
- **Backend (API):** El cerebro del sistema, encargado del procesamiento de datos, la lógica de negocio y la seguridad.
- **Base de Datos (Database):** El almacén seguro donde se guardan las historias de usuario, productos, usuarios y configuraciones.
- **Contenedores (Docker):** El empaquetado que permite ejecutar todo el sistema de manera sencilla y unificada en cualquier equipo.

---

## 🏗️ Estructura General del Proyecto

El repositorio está organizado en carpetas independientes para mantener el código limpio y fácil de mantener:

```text
smart-product-backlog/
├── 🌐 web/         # Aplicación visual (Frontend en React / Next.js)
├── ⚙️ api/         # Servicio de datos y lógica de negocio (Backend en FastAPI)
├── 🗄️ database/    # Esquemas, datos y migraciones de la base de datos
├── 🐳 docker/      # Archivos de configuración para ejecutar en contenedores
└── 📄 README.md    # Guía principal del proyecto (este archivo)
```

---

## 🧩 Arquitectura del Sistema (Explicación para Usuarios No Técnicos)

### 🎨 Arquitectura del Frontend (`web/`)
El frontend está construido utilizando **React 19** y **Next.js (App Router)**.
- **¿Qué significa esto?** Imagina el frontend como una casa moderna. React proporciona los bloques de construcción (las ventanas, puertas y muebles interactivos), mientras que Next.js proporciona los cimientos y pasillos optimizados para que la navegación entre páginas sea ultrarrápida y agradable.
- **Diseño Modular:** Cada elemento de la pantalla (un botón, una tarjeta de historia de usuario, una barra de navegación) es un componente independiente que se puede reutilizar sin duplicar trabajo.

### 🧠 Arquitectura del Backend (`api/`)
El backend utiliza **FastAPI** con **Python 3.12** y sigue los principios de **Clean Architecture (Arquitectura Limpia)** y **Clean Code**.
- **¿Qué es Clean Architecture?** Es una forma de organizar el código en capas (como las capas de una cebolla). La lógica de negocio más importante se encuentra en el centro y no depende de la base de datos ni de la web. Si en el futuro cambiamos la base de datos o el marco de trabajo, el núcleo de la aplicación permanece intacto.
- **Las 4 Capas Principales:**
  1. **Dominio (Domain):** Define qué es un Producto o una Historia de Usuario y sus reglas fundamentales.
  2. **Aplicación (Application):** Los casos de uso (ejemplo: "Crear una nueva historia", "Asignar prioridad").
  3. **Infraestructura (Infrastructure):** La conexión real con la base de datos y servicios externos.
  4. **Presentación (Presentation):** Las rutas de comunicación HTTP (API) que reciben y responden las peticiones del frontend.

---

## 📥 ¿Qué Necesitas Instalar y Descargar antes de Empezar?

Para ejecutar el proyecto en tu computadora local, necesitarás descargar e instalar las siguientes herramientas según tu sistema operativo (Windows, macOS o Linux):

| Herramienta | ¿Para qué sirve? | Enlace de Descarga Oficial |
| :--- | :--- | :--- |
| **Node.js** (v18 o superior) | Entorno para ejecutar el Frontend (`web`) | [Descargar Node.js](https://nodejs.org/) |
| **Python** (v3.12 o superior) | Lenguaje de programación del Backend (`api`) | [Descargar Python](https://www.python.org/downloads/) |
| **uv** | Gestor ultrarrápido de paquetes de Python | [Instrucciones de uv](https://docs.astral.sh/uv/) |
| **Git** | Control de versiones para descargar el código | [Descargar Git](https://git-scm.com/) |
| **Docker Desktop** *(Opcional)* | Para ejecutar todo el proyecto empaquetado | [Descargar Docker Desktop](https://www.docker.com/products/docker-desktop/) |

> 💡 **Nota de Instalación de `uv`:**  
> En Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`  
> En macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh` o usando Homebrew: `brew install uv`

---

## ⚡ Guía de Inicio Rápido (Paso a Paso)

Sigue estos sencillos pasos para poner en marcha el proyecto en tu computadora:

### Paso 1: Clonar el Repositorio
Abre tu terminal o consola de comandos y descarga el código:
```bash
git clone https://github.com/maicolanders/smart-product-backlog.git
cd smart-product-backlog
```

---

### Paso 2 (alternativa recomendada): Levantar todo con Docker
Si tienes Docker Desktop, un solo comando prepara el `.env` (generando los
secretos requeridos) y levanta base de datos, backend y frontend:

```bash
make up
```

Luego salta al final: la web queda en `http://localhost:3000` y la API en
`http://localhost:8000/docs`. Detalles en [`docker/README.md`](./docker/README.md).

---

### Paso 2: Iniciar el Backend (`api/`)
Abre una ventana de terminal y ejecuta los siguientes comandos:

```bash
# Entrar a la carpeta del backend
cd api

# Instalar dependencias automáticamente
uv sync

# Iniciar el servidor backend
uv run fastapi dev src/main.py
```
El servidor backend estará listo en: **`http://127.0.0.1:8000`**  
Puedes ver la documentación interactiva de la API en: **`http://127.0.0.1:8000/docs`**

---

### Paso 3: Iniciar el Frontend (`web/`)
Abre una **segunda ventana de terminal** (sin cerrar la del backend) y ejecuta:

```bash
# Entrar a la carpeta del frontend
cd web

# Instalar los paquetes visuales
npm install

# Iniciar la aplicación web
npm run dev
```
La aplicación web estará disponible en tu navegador en: **`http://localhost:3000`**

---

## 📚 Documentación Técnica Detallada

Para desarrolladores y usuarios técnicos que deseen profundizar en cada módulo, revisa los README específicos:

- [📄 README Técnico del Frontend (`web/README.md`)](file:///Users/dreamcode/Documents/Personal/smart-product-backlog/web/README.md)
- [📄 README Técnico del Backend (`api/README.md`)](file:///Users/dreamcode/Documents/Personal/smart-product-backlog/api/README.md)
- [📄 README Técnico de Base de Datos (`database/README.md`)](file:///Users/dreamcode/Documents/Personal/smart-product-backlog/database/README.md)
- [📄 README Técnico de Docker (`docker/README.md`)](file:///Users/dreamcode/Documents/Personal/smart-product-backlog/docker/README.md)

---

## 🤝 Contribución y Soporte

Si tienes dudas sobre el funcionamiento o la instalación, revisa la sección de problemas frecuentes en la documentación técnica de cada módulo o abre un reporte de incidencia (Issue).
