# 🌐 Frontend Web Service (`web`)

El módulo `web` representa la capa de presentación visual de **Smart Product Backlog**. Está desarrollado con tecnologías de vanguardia para ofrecer una experiencia de usuario fluida, reactiva y optimizada.

---

## 🛠️ Tecnologías Utilizadas

- **Framework Principal:** [Next.js 16](https://nextjs.org/) (App Router Architecture)
- **Biblioteca UI:** [React 19](https://react.dev/)
- **Lenguaje:** [TypeScript 5](https://www.typescriptlang.org/)
- **Estilos:** [Tailwind CSS v4](https://tailwindcss.com/)
- **Gestor de Paquetes:** `npm`

---

## 📁 Estructura del Proyecto

La estructura del código sigue el estándar moderno de Next.js App Router:

```text
web/
├── app/                  # Directorio principal de rutas y componentes
│   ├── globals.css       # Estilos globales y configuración de Tailwind CSS
│   ├── layout.tsx        # Layout raíz de la aplicación (fuentes, metadatos, proveedores)
│   ├── page.tsx          # Página de inicio / Dashboard principal
│   └── favicon.ico       # Icono de la aplicación
├── public/               # Archivos estáticos (imágenes, fuentes, iconos)
├── next.config.ts        # Configuración del compilador y servidor de Next.js
├── package.json          # Lista de dependencias y scripts de ejecución
├── postcss.config.mjs    # Configuración del procesador CSS (Tailwind)
├── tsconfig.json         # Configuración de compilación de TypeScript
└── README.md             # Documentación técnica del frontend
```

---

## 🎨 Diseño UI

La paleta de color, tipografía, espaciado, iconografía y patrones de
componentes (sidebar, cards con paso numerado, badges de categoría,
dropzone, botones) están documentados en
[`DESIGN_SYSTEM.md`](./DESIGN_SYSTEM.md), extraídos del diseño de
referencia. Los tokens ejecutables en CSS están en
[`app/styles/design-tokens.css`](./app/styles/design-tokens.css) —
importarlos desde `globals.css` al construir UI y no hardcodear colores
nuevos sin agregarlos ahí primero.

---

## 🏛️ Arquitectura del Frontend (React + Next.js App Router)

La arquitectura está diseñada para maximizar el rendimiento, la reutilización de código y la separación de responsabilidades:

1. **Server Components vs Client Components:**
   - Por defecto, los componentes en `app/` son **React Server Components (RSC)**, lo que permite renderizar HTML estático en el servidor y reducir el código JS enviado al navegador.
   - Los componentes interactivos (formularios, modales, selectores) utilizan la directiva `'use client'`.

2. **Capa de Comunicación con la API (Services/Fetchers):**
   - Las solicitudes HTTP hacia el backend de FastAPI (`api/`) se realizan utilizando `fetch` nativo optimizado por Next.js o librerías de estado como React Query / Axios.
   - Las llamadas a la API se centralizan en funciones de servicio tipadas con TypeScript.

3. **Diseño y Estilos Modular:**
   - Estilizado atómico utilizando las clases utilitarias de Tailwind CSS v4.
   - Paleta de colores consistente, modo oscuro/claro y componentes adaptables (responsive design).

---

## 🚀 Guía de Desarrollo e Instalación

### Prerrequisitos
- Node.js v18.0.0 o superior
- npm v9.0.0 o superior

### 1. Instalación de Dependencias
```bash
cd web
npm install
```

### 2. Ejecutar Servidor de Desarrollo
```bash
npm run dev
```
La aplicación estará disponible en [http://localhost:3000](http://localhost:3000).

### 3. Compilación para Producción (Build)
```bash
npm run build
npm run start
```

### 4. Linter y Control de Calidad
```bash
npm run lint
```

---

## 📦 Gestión de Dependencias (`npm`)

- **Agregar una nueva librería:**
  ```bash
  npm install <package-name>
  ```
- **Agregar una dependencia de desarrollo:**
  ```bash
  npm install -D <package-name>
  ```
- **Eliminar una librería:**
  ```bash
  npm uninstall <package-name>
  ```
