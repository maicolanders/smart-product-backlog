# 🎨 Design System — ReQubo (`web/DESIGN_SYSTEM.md`)

Guía de estilo extraída del primer diseño de referencia entregado (pantalla
"Nuevo proyecto"). Es la **fuente de verdad visual** para cualquier UI que se
construya en `web/`. Los tokens ejecutables (CSS) viven en
[`web/app/styles/design-tokens.css`](./app/styles/design-tokens.css) — este
documento explica qué significan y cómo se usan.

> ⚠️ Los colores se estimaron visualmente a partir de una captura (no de un
> archivo Figma con specs exactas), así que son aproximados. Si llega el
> archivo fuente, actualizar `design-tokens.css` y esta tabla — no
> hardcodear hex nuevos en componentes sueltos.

---

## 1. Identidad de marca

- **Producto:** ReQubo — "Ideas que se convierten en software"
- **Logo:** isotipo geométrico oscuro (forma tipo rombo/bandera partida) + wordmark en fuente serif, tagline en sans-serif gris debajo.
- **Tono visual:** editorial / cálido / "papel", no un SaaS azul genérico. Fondo marfil, tinta casi negra con matiz verde, tipografía serif para títulos que le da un aire "estudio de diseño".

---

## 2. Paleta de color

| Token | Hex aprox. | Uso |
| :--- | :--- | :--- |
| `--background` | `#F7F5EF` | Fondo general de la app y del sidebar (crema/marfil cálido) |
| `--card` | `#FFFFFF` | Fondo de tarjetas y paneles |
| `--card-border` / `--border` | `#E6E1D6` | Bordes sutiles de tarjetas, sidebar, inputs |
| `--foreground` | `#1D211D` | Texto principal (casi negro, matiz verde) |
| `--muted-foreground` | `#767267` | Texto secundario: párrafos descriptivos, tagline, hints, contador de caracteres |
| `--primary` | `#1B2420` | Tinta oscura: botón CTA principal, ítem activo del menú lateral, avatar de usuario, círculos numerados de pasos |
| `--primary-foreground` | `#FFFFFF` | Texto/iconos sobre `--primary` |

**Colores de categoría** (badges de tipo de fuente en el paso 2):

| Categoría | Fondo | Icono/texto |
| :--- | :--- | :--- |
| Audio | `#F5EAFB` (lavanda) | `#9B4FD1` (violeta) |
| Documentos | `#E3F5E9` (verde menta) | `#1F9254` (verde) |
| Imágenes | `#E4EEFC` (azul claro) | `#2F6FE4` (azul) |
| Texto adicional | `#E6E9FC` (azul-índigo claro) | `#4C56D6` (índigo) |

**Estados semánticos** (alertas, badges, validaciones) y **tipo de historia**
(etapa 2). Cada par fondo/texto cumple contraste AA para texto pequeño:

| Token | Fondo | Texto/icono | Uso |
| :--- | :--- | :--- | :--- |
| `--success-*` | `#E3F5E9` | `#1F9254` | Etapa aprobada, criterio cumplido, paso completado |
| `--warning-*` | `#FBF1DC` | `#96620B` | Pendientes: sin clasificar, sin responsable |
| `--danger-*` | `#FBECEB` | `#B3261E` | Errores, acciones destructivas (rechazar, eliminar) |
| `--info-*` | `#E4EEFC` | `#2F6FE4` | Información neutra, contadores destacados |
| `--accent-ia-*` | `#F5EAFB` | `#8A3FC0` | Historia de tipo **IA** |
| `--accent-trad-*` | `#E0F1F0` | `#1D7A78` | Historia de tipo **Tradicional** |

`--border-strong` (`#D3CCBB`) es el borde en hover de inputs y botones
outline. Sombras: `--shadow-card` (tarjetas, casi imperceptible) y
`--shadow-float` (barras fijas como la validación HITL).

El estado "seleccionado" de una card de categoría (ver "Documentos" en la
referencia) usa borde discontinuo (`border-dashed`) en el color de tinta
primaria o el color de la categoría, sobre el mismo fondo pastel.

---

## 3. Tipografía

Dos familias, roles claramente separados:

- **`--font-display` (serif)** — logo, título H1 de página, títulos de
  sección dentro de tarjetas ("Información general", "Agrega tus fuentes de
  información"), y el texto en cursiva del cuadro de cita del sidebar.
  Referencia visual: serif clásica con contraste medio-alto (tipo **Lora**,
  **Playfair Display** o **Fraunces**). Se recomienda `Lora` como primera
  opción por disponibilidad en `next/font/google` y buena legibilidad en
  tamaños de párrafo si se necesitara.
- **`--font-sans`** — todo lo demás: navegación, labels de formulario,
  placeholders, botones, texto de ayuda, eyebrow labels en mayúsculas. El
  proyecto ya trae `Geist Sans` vía `next/font/google` en `layout.tsx`; es
  intercambiable con `Inter` sin romper el estilo (ambas son geométricas/neutras).

### Escala tipográfica

| Elemento | Tamaño aprox. | Peso | Familia |
| :--- | :--- | :--- | :--- |
| Eyebrow label (`NUEVO PROYECTO`) | 12px, uppercase, tracking amplio | Medium | sans |
| H1 de página | 40–44px, line-height ajustado | Regular/Medium | display (serif) |
| Título de sección (dentro de card) | 22–24px | Regular/Medium | display (serif) |
| Párrafo descriptivo | 15–16px | Regular | sans |
| Label de campo | 14px | Medium | sans |
| Input / placeholder | 15px | Regular | sans |
| Botón | 15px | Medium | sans |
| Texto de ayuda / contador | 12–13px | Regular | sans |
| Nombre de usuario (topbar) | 13–14px | Regular | sans |

---

## 4. Espaciado, radios y bordes

| Token | Valor aprox. | Uso |
| :--- | :--- | :--- |
| `--radius-lg` | 20px | Tarjetas contenedoras principales |
| `--radius` | 16px | Tarjetas internas (badges de tipo de fuente) |
| `--radius-sm` | 8–10px | Inputs, textarea, select |
| `--radius-pill` | 9999px | Botón primario CTA, botón "Seleccionar archivos", ítem activo del menú lateral |
| Padding de tarjeta | 28–32px | Interior de `Información general` / `Agrega tus fuentes` |
| Gap entre tarjetas | 24–32px | Separación vertical entre secciones |
| Ancho de sidebar | ~280px | Fijo, altura completa |

Bordes: 1px, color `--border`, sin sombras marcadas — el diseño usa
separación por espacio/color más que por `box-shadow` (a lo sumo una sombra
muy suave en tarjetas, opcional).

---

## 5. Iconografía

Set de línea fina, 1.5–2px de trazo, estilo consistente con **Lucide**
(la librería de iconos que trae `shadcn/ui` por defecto — usarla para no
mezclar sets):

| Elemento | Icono sugerido (lucide-react) |
| :--- | :--- |
| Nuevo proyecto | `Plus` |
| Mis proyectos | `Folder` |
| Dashboard | `LayoutDashboard` |
| Historial | `History` |
| Plantillas | `LayoutTemplate` |
| Configuración | `Settings` |
| Notificaciones (topbar) | `Bell` |
| Audio | `Mic` |
| Documentos | `FileText` |
| Imágenes | `Image` |
| Texto adicional | `AlignLeft` o `Text` |
| Zona de carga | `UploadCloud` |
| CTA "Analizar con IA" | `Sparkles` (icono) + `ArrowRight` (flecha final del botón) |
| "Ver formatos admitidos" | `ArrowRight` (flecha final del link) |

---

## 6. Layout general

```
┌─────────────┬───────────────────────────────────────────────┐
│  Sidebar     │  Topbar (a la derecha): 🔔  ⚫JS  "Hola, Juan" │
│  ~280px      ├───────────────────────────────────────────────┤
│  fijo,       │  Eyebrow label                                 │
│  full-height │  H1 (serif)                                    │
│              │  Párrafo descriptivo                           │
│  - Logo      │                                                 │
│  - Nav       │  ┌─ Card: paso 1 ───────────────────────────┐  │
│    (5 ítems) │  │ ① Título sección         texto ayuda →   │  │
│              │  │ [input] [select]                          │  │
│  - Quote box │  │ [textarea .......................]        │  │
│    (bottom)  │  └────────────────────────────────────────────┘  │
│              │                                                 │
│              │  ┌─ Card: paso 2 ───────────────────────────┐  │
│              │  │ ② Título sección    Ver formatos admitidos →│
│              │  │ [4 badges de categoría en fila]           │  │
│              │  │ [dropzone drag&drop con botón]            │  │
│              │  └────────────────────────────────────────────┘  │
│              │                                    [CTA pill →]  │
│              │                          texto de ayuda debajo   │
└─────────────┴───────────────────────────────────────────────┘
```

### Sidebar
- Sin borde duro respecto al contenido, se distingue por el fondo (mismo
  tono crema) — o borde derecho de 1px `--border` si se necesita separación.
- Logo arriba: isotipo + wordmark serif + tagline sans gris de 2 líneas.
- Navegación: lista vertical, ícono + label, gap ~12px entre ítems.
  - **Activo:** fondo `--primary` (pill, `--radius-pill` o `--radius`), texto/ícono blanco.
  - **Inactivo:** texto/ícono `--muted-foreground`, hover con fondo `--secondary`.
- Caja de cita al fondo del sidebar: fondo ligeramente distinto (o mismo
  bg con borde), texto en itálica serif, y una línea en mayúsculas/tracking
  amplio debajo a modo de eslogan secundario.

### Topbar
- No es una barra completa; son controles alineados a la derecha del área
  de contenido: icono de campana (ghost button circular), avatar circular
  con iniciales sobre `--primary`, saludo en texto sans de dos líneas
  ("Hola," / nombre).

### Cards con paso numerado
- Círculo `--primary` de ~28px con número blanco centrado, seguido del
  título de sección en serif. A la derecha del header, texto de ayuda
  pequeño en `--muted-foreground` (ej. "Todos los campos son opcionales").

### Inputs / Select / Textarea
- Fondo blanco, borde 1px `--border`, radio `--radius-sm`, padding cómodo
  (~12px vertical). Placeholder en `--muted-foreground`.
- Textarea incluye contador `0/500` alineado abajo a la derecha.

### Badges de categoría (selector de fuente)
- Grid de 4 columnas (colapsa a 2/1 en mobile). Cada card: badge de icono
  cuadrado/redondeado con el color de categoría de fondo pastel + icono en
  el color fuerte correspondiente, título en sans medium, descripción en
  `--muted-foreground`, y una línea de formatos soportados en tamaño más
  pequeño/gris. Estado seleccionado: borde discontinuo.

### Dropzone
- Card de ancho completo, borde discontinuo `--border`, contenido
  centrado: icono `UploadCloud`, texto principal + texto secundario, botón
  pill oscuro "Seleccionar archivos".

### Botones
- **Primario:** fondo `--primary`, texto blanco, `--radius-pill`, icono
  opcional a la izquierda + flecha a la derecha. Usado para la acción
  principal de cada pantalla (ej. "Analizar fuentes con IA").
- **Secundario/ghost:** sin relleno o fondo `--secondary`, texto
  `--foreground`, mismo radio pill para botones de acción menor
  ("Seleccionar archivos" es la excepción: pill oscuro también, por ser una
  acción de intención alta dentro de la dropzone).
- **Link con flecha:** texto `--foreground`/`--muted-foreground` + `ArrowRight`
  pequeño al final (ej. "Ver formatos admitidos →").

---

### Primitivos (`components/ui/`)
- **`Button`**: variantes `default` (CTA), `secondary`, `outline`, `ghost`,
  `destructive` (rechazar/eliminar con confirmación) y `link`. Tamaños
  `sm` (32px), `default` (40px), `lg` (44px), `icon` e `icon-sm` para
  acciones de fila (editar, eliminar). No usar `<button>` sueltos.
- **`Input` / `Textarea` / `Select`**: misma altura (40px), borde y foco.
  `Select` envuelve el `<select>` nativo; no estilizar selects a mano.
- **`Badge`**: `default`, `outline`, `success`, `warning`, `danger`, `info`,
  `ia`, `tradicional`.
- **`Alert`**: mensajes de error/aviso/éxito/información en línea.
- **`PageHeader`**: eyebrow + H1 + descripción + acción principal; todas
  las páginas de la app lo usan con contenedor `max-w-4xl py-6`.

### Listas y tablas
- Listas dentro de tarjeta: filas separadas por `divide-y`, sin cajas
  anidadas; cabecera de la tarjeta con fondo `secondary/35`.
- Tablas: cabecera en mayúsculas pequeñas sobre `secondary/40`, cifras
  alineadas a la derecha con `tabular-nums`; en móvil se sustituyen por una
  lista apilada.

### Validación HITL
- `components/pipeline/hitl-validation-bar.tsx`: barra fija al pie
  (`sticky bottom-4`, `--shadow-float`) con Rechazar (`destructive`) y
  Aprobar (`default`). Reutilizarla en cada etapa del pipeline.

---

## 6.1 Capa moderna e interacción

- **Acento de marca** `--brand` (`#2E7D5B`, oscuro `#5FC08F`) y `--brand-soft`:
  foco (`--ring`), indicador activo del menú, línea del eyebrow, gráficas y
  tonos de KPI. La acción principal sigue siendo la tinta `--primary`.
- **Degradados**: `--gradient-primary` (botón primario, ítem activo, avatar,
  `StepBadge`) vía la utilidad `bg-gradient-primary`; `--gradient-glow`
  (fondo decorativo de la app) vía `bg-glow`.
- **Elevación**: `--shadow-hover` para el hover de tarjetas y botones.
  `Card interactive` sube 2px y refuerza el borde; úsalo en tarjetas que son
  enlace o abren algo.
- **Modo oscuro**: `data-theme="dark"` en `<html>` redefine todos los tokens.
  El script en línea de `app/layout.tsx` lo fija antes de pintar (preferencia
  guardada o la del sistema); `ThemeToggle` / `useTheme` lo cambian. La
  variante `dark:` de Tailwind sigue a ese atributo. No usar hex ni
  `bg-white`/`text-black` en componentes: rompen el modo oscuro.
- **Movimiento** (`app/globals.css`): `animate-fade-up` (entrada), `stagger`
  (hijos en cascada), `animate-grow-x/y` (barras), `skeleton` (carga). Cada
  página entra con `app/(app)/template.tsx` y muestra `PageSkeleton` desde
  `loading.tsx`. Todo se desactiva con `prefers-reduced-motion`.
- **Superficies fijas**: utilidad `glass` (fondo translúcido + blur) para la
  topbar y barras sticky.
- **Paleta de comandos** (`components/app-shell/command-palette.tsx`):
  `Ctrl/⌘ K` navega a secciones, busca proyectos y cambia el tema.
- **KPIs**: `StatTile` acepta `icon` y `tone` (`brand`, `success`, `warning`,
  `danger`, `info`) y anima los valores numéricos con `AnimatedNumber`.
  `BarSeries` muestra el valor al pasar el cursor.

---

## 7. Cómo lo deben usar los agentes

1. Cuando arranque el desarrollo del frontend, importar
   `web/app/styles/design-tokens.css` desde `app/globals.css` y mapear los
   componentes de `shadcn/ui` a estas variables (ya siguen la convención de
   nombres de shadcn, así que el mapeo es directo en `components.json` /
   tema de Tailwind).
2. No introducir colores nuevos sin agregarlos primero a
   `design-tokens.css` y a la tabla de este documento.
3. Reutilizar los patrones de componente descritos en la sección 6 (Card
   con paso numerado, badge de categoría, dropzone, botón pill) en vez de
   crear variantes ad-hoc — así lo pide `AGENTS.md` (regla de reutilización
   de patrones).
4. Este documento parte de la pantalla "Nuevo proyecto" y se amplió con
   los patrones de listado, etapas, validación HITL, modo oscuro y la capa
   de interacción (sección 6.1). Si
   llegan más pantallas o un modo oscuro, ampliar aquí antes de
   implementar, no inventar valores en el componente.
