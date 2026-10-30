# Etapa 3 — Estimación de esfuerzo: fórmula y calibración

## 1. Por qué la incertidumbre multiplica en vez de sumar

Los cinco factores no miden lo mismo:

- **Complejidad, Datos, Experimentación y Validación** miden **cuánto trabajo** hay.
- **Incertidumbre** mide **qué tan seguros estamos** de esa cantidad de trabajo.

La incertidumbre no es "un trabajo más". Es un riesgo sobre el trabajo que ya existe, y ese riesgo crece con el tamaño de la tarea: no saber si algo funcionará cuesta poco en una tarea pequeña y mucho en una grande, porque hay más trabajo que rehacer si sale mal.

Con suma simple, la incertidumbre siempre agrega lo mismo, sea la HU grande o pequeña. Con multiplicador, su efecto es proporcional al tamaño.

### Cómo funciona la fórmula

```
base          = Complejidad + Datos + Experimentación + Validación    (entre 4 y 20)
multiplicador = 1 + 0.15 × (Incertidumbre − 1)
puntaje       = base × multiplicador
```

| Incertidumbre | Multiplicador | Efecto |
|:-:|:-:|---|
| 1 | 1.00 | Sin recargo |
| 2 | 1.15 | +15 % |
| 3 | 1.30 | +30 % |
| 4 | 1.45 | +45 % |
| 5 | 1.60 | +60 % (y además se marca como spike) |

El puntaje va de **4** (todo en 1) a **32** (todo en 5: 20 × 1.6).

> Para HU de tipo Tradicional se usa la misma fórmula, con su propia rúbrica:
> Complejidad técnica, Integraciones, UI/UX, Pruebas e Incertidumbre.

### Ejemplo comparativo

**Caso A: dos HU pequeñas que difieren solo en la incertidumbre**

| HU | Factores | Suma simple | Fórmula nueva |
|---|---|:-:|:-:|
| A1 | 2,2,2,2 · inc 1 | 9 | 8 × 1.00 = **8** |
| A2 | 2,2,2,2 · inc 4 | 12 | 8 × 1.45 = **11.6** |
| | Diferencia | +3 | **+3.6** |

**Caso B: dos HU grandes que difieren igual en la incertidumbre**

| HU | Factores | Suma simple | Fórmula nueva |
|---|---|:-:|:-:|
| B1 | 4,4,4,4 · inc 1 | 17 | 16 × 1.00 = **16** |
| B2 | 4,4,4,4 · inc 4 | 20 | 16 × 1.45 = **23.2** |
| | Diferencia | +3 | **+7.2** |

Con suma simple, la misma incertidumbre agrega +3 en los dos casos. Con la fórmula nueva agrega el doble en la HU grande, porque el riesgo afecta a más trabajo.

> **Nota:** el 0.15 (15 % por punto) es un valor inicial razonable, no un estándar de la industria. Se puede ajustar.

---

## 2. Las bandas Fibonacci

El puntaje (4–32) **no son Story Points**. Hay que traducirlo a la escala que usa el equipo (1, 2, 3, 5, 8, 13…), y eso hacen las bandas:

| Puntaje | Story Points | Ejemplo típico |
|:-:|:-:|---|
| 4 – 6 | **1** | Todo en 1, quizá un factor en 2 o 3 |
| 6.01 – 9 | **2** | Factores entre 1 y 2 |
| 9.01 – 12 | **3** | Factores medios, poca incertidumbre |
| 12.01 – 16 | **5** | Factores en 3–4 |
| 16.01 – 21 | **8** | Factores altos o medios con incertidumbre |
| 21.01 – 27 | **13** | Factores altos con incertidumbre |
| > 27 | **Spike** | Demasiado grande o incierta para estimarla en SP |

Además, si **Experimentación** o **Incertidumbre** valen 5, la HU se marca como **spike** sin importar su puntaje: no se sabe si es viable, así que conviene investigarla antes de comprometer Story Points.

Si algún factor quedó sin valorar (el agente no tuvo información suficiente), la HU no recibe puntaje hasta que el equipo responda las preguntas del agente o complete el valor a mano.

### Por qué estos cortes

- **Fibonacci** porque los SP no son lineales: entre 8 y 13 hay más distancia que entre 1 y 2. Esto refleja que cuanto más grande la tarea, menos precisa es la estimación.
- **Las bandas se ensanchan** a medida que sube el puntaje (3, 3, 4, 5, 6 puntos de ancho), por la misma razón.
- **Por encima de 27 es spike:** una HU así debería dividirse o investigarse primero. Comprometer 21 o más SP a algo tan incierto no es útil.

> **Nota:** estos cortes son una **suposición inicial**. Ningún equipo tiene la misma noción de qué es "1 SP", así que hay que ajustarlos con datos propios.

### Cómo calibrarlas

1. **Elegir 5–10 HU de referencia** ya terminadas (o que el equipo conozca bien) y pedir al equipo su estimación en SP, por ejemplo con Planning Poker.
2. **Calcular el puntaje** de esas mismas HU con la rúbrica.
3. **Comparar:**

   | HU | Puntaje calculado | SP del sistema | SP del equipo |
   |---|:-:|:-:|:-:|
   | Login con OAuth | 7.5 | 2 | 2 ✅ |
   | Clasificador de tickets | 14.3 | 5 | 8 ❌ |
   | Resumen con LLM | 10.4 | 3 | 5 ❌ |
   | Exportar CSV | 5 | 1 | 1 ✅ |

4. **Ajustar los cortes:** si el sistema se queda corto de forma sistemática (como en las filas ❌), se bajan los límites. Por ejemplo, ≤13 → 5 en vez de ≤16. Si un tipo de HU se desvía siempre, puede que haga falta ajustar el 0.15 o tener bandas separadas para IA y Tradicional.
5. **Repetir** cada pocos sprints con nuevas HU terminadas.

Como el sistema guarda los factores originales, al cambiar las bandas se pueden recalcular los SP de todas las HU sin volver a llamar al agente.

---

## 3. Dónde se configura

- [`api/src/domain/services/effort_calculator.py`](../api/src/domain/services/effort_calculator.py):
  - `UNCERTAINTY_STEP = 0.15`: el recargo por cada punto de incertidumbre.
  - `FIBONACCI_BANDS = ((6, 1), (9, 2), (12, 3), (16, 5), (21, 8), (27, 13))`: los cortes (puntaje máximo de la banda → Story Points).
  - `SPIKE_FACTORS`: los factores que, con valor 5, marcan la HU como spike.
- [`api/src/domain/services/estimation_rubric.py`](../api/src/domain/services/estimation_rubric.py): la rúbrica de cada tipo de HU (etiqueta y anclas 1 / 3 / 5 de cada factor).

Estos valores son la única fuente de verdad: el prompt del agente se genera a partir de la rúbrica, y la API los envía a la interfaz (`reference` en `GET /projects/{id}/estimation`). Así, el modal **«¿Cómo se calculó?»** de cada HU siempre muestra la rúbrica y la calibración vigentes.

## 4. En la aplicación

En la vista **Estimación**, cada HU estimada tiene el botón **«¿Cómo se calculó?»**, que abre un modal con:

1. **Valoración de cada factor:** el valor (1–5), lo que significa según la rúbrica, la justificación del agente y las tres anclas de la escala. La incertidumbre aparece marcada como *Modificador*.
2. **Cálculo del puntaje:** la base, el multiplicador de incertidumbre y el puntaje final con los números de esa HU, más la tabla de multiplicadores con el valor actual resaltado.
3. **Conversión a Story Points:** la tabla de bandas con la fila que corresponde resaltada y, si aplica, por qué se recomienda un spike.

Al ajustar una estimación, cada selector de factor muestra también qué significa el valor elegido.
