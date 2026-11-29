# Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs. Sipán-STAIR (RAG)

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+"></a>
  <a href="https://docs.pydantic.dev/"><img src="https://img.shields.io/badge/Pydantic-v2.8%2B-green.svg" alt="Pydantic v2"></a>
  <a href="https://mypy.readthedocs.io/"><img src="https://img.shields.io/badge/mypy-strict-brightgreen.svg" alt="Code Style: Strict Typing"></a>
  <a href="https://arxiv.org/abs/2306.05685"><img src="https://img.shields.io/badge/Methodology-Reference--Guided%20LLM--Judge-orange.svg" alt="Benchmark: NeurIPS 2023"></a>
  <a href="https://ai-gateway.vercel.sh"><img src="https://img.shields.io/badge/Auxiliary%20Eval-TypeSafe%20AI%20Jev-8A2BE2.svg" alt="Evaluator: Jev System One"></a>
</p>

Este repositorio contiene la suite de evaluación automatizada, científica y reproducible desarrollada para el informe de tesis de la **Universidad Nacional Pedro Ruiz Gallo (UNPRG)**. El objetivo principal es evaluar cuantitativa y cualitativamente el desempeño de dos aproximaciones tecnológicas para asistentes virtuales académicos en **la institución bajo estudio**:

1. **Gemma-4 Fine-Tuned (LoRA):** Modelo de lenguaje adaptado localmente mediante cuantización GGUF Q4_K_M ejecutado en Apple Silicon.
2. **Sipán-STAIR (RAG Architecture):** Sistema de Generación Aumentada por Recuperación con citación contextual, reranking y verificación fáctica sobre Next.js y PostgreSQL.

---

## 🏛️ Metodología Principal: Reference-Guided LLM-as-a-Judge (NeurIPS 2023)

Siguiendo el estándar de oro de evaluación presentado en **NeurIPS 2023** (*"Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena"* por Lianmin Zheng et al., UC Berkeley / LMSYS), se sustituyó la coincidencia superficial de palabras clave (*keyword matching* / BLEU / ROUGE) por una **Evaluación Guiada por Referencia (*Reference-Guided Grading*)**.

### ¿Por qué falla la coincidencia tradicional de palabras clave?
Si un estudiante consulta:
> *«¿Puedo pagar con tarjeta mi derecho de matrícula en línea?»*

Y un modelo responde:
> *«No puedes pagar con tarjeta tu derecho de matrícula en línea.»*

La superposición léxica (*word matching*) superaría el **90%**, pero semántica y reglamentariamente la respuesta es **100% incorrecta e inversa**, lo que perjudicaría al estudiante.

### Implementación del Juez Evaluador
Para eliminar el **sesgo de auto-preferencia (*self-enhancement bias*)** documentado en la literatura (Zheng et al., 2023; Gu et al., 2026) —donde un juez de la misma familia tiende a favorecer respuestas generadas por su propio ecosistema—, las tandas oficiales bajo evaluación cross-provider (**Tandas 5 a 10**, con la **Décima Tanda** como resultado oficial vigente) emplean un juez independiente de proveedor distinto (**`gpt-6.2-astra`** vía Azure OpenAI Responses API) bajo protocolo de **evaluación ciega (anónima)** en una sola pasada y esquema JSON estricto Pydantic v2, mitigando los sesgos de compasión (*compassion-fade*), longitud/estilo y citación aparente. Históricamente, las tandas 1–4 utilizaron **Gemini 3.5 Flash** (`gemini-3.5-flash`) y **Gemini 3.8 Flash** (`gemini-3.8-flash`) a temperatura `0.0`. El evaluador analiza:
1. **Pregunta del Estudiante:** Contexto de la necesidad académica o técnica.
2. **Respuesta de Referencia (Ground Truth):** Dictamen oficial extraído de los reglamentos oficiales vigentes y manuales institucionales.
3. **Respuesta del Modelo Evaluado:** Salida real emitida por Gemma-4 Fine-Tuned o Sipán-STAIR RAG.
4. **Razonamiento Fáctico:** Cadena de pensamiento (*Chain-of-Thought*) que identifica explícitamente omisiones y alucinaciones antes de emitir el veredicto.

### 📐 Definición Rigurosa de las Etiquetas de Calificación (C, P, I)

| Etiqueta | Nombre | Valor | Criterio Operativo (Zheng et al., NeurIPS 2023) |
| :---: | :---: | :---: | :--- |
| **C** | **Correcta** | `1.0 pt` | **Exactitud total y suficiencia operativa.** La respuesta contiene el dato fáctico exacto (fechas, montos, pasos reglamentarios) según la referencia oficial. No presenta contradicciones ni alucinaciones. En RAG, incluye las citas normativas verificadas. |
| **P** | **Parcial** | `0.5 pt` | **Orientación coherente pero incompleta.** La guía general es adecuada con tono institucional, pero omite un paso intermedio importante (ej. indica cómo pagar pero no dónde validar el comprobante) o es imprecisa en plazos secundarios sin llegar a ser una falsedad grave. |
| **I** | **Incorrecta** | `0.0 pt` | **Alucinación fáctica o contradicción.** El modelo inventa un procedimiento, plataforma o costo inexistente; contradice abiertamente los reglamentos oficiales vigentes; o emite una respuesta evasiva que provocaría un error operativo en el estudiante. |

> 📌 **Cálculo de Exactitud Global:**
> $$\text{Porcentaje Global de Exactitud (\%)} = \left( \frac{\sum \text{Puntos Obtenidos}}{\text{Total de Preguntas (50)} \times 1.0} \right) \times 100$$

---

## 📊 Resultados Oficiales del Benchmark en Vivo (Capítulo V de la Tesis)

Para evaluar el impacto de los modelos fundacionales, la optimización progresiva del motor Sipán-STAIR y del corpus OCR, la mitigación de sesgos de evaluación entre proveedores, la infraestructura de red y el protocolo multiturno, el benchmark se ha consolidado en seis hitos experimentales principales (complementados por iteraciones diagnósticas intermedias):
1. **Décima Tanda (`tanda_10` — Sipán-STAIR Optimizado con Auditoría Ética OCR + Prompt Anti-Contaminación + Juez Independiente `gpt-6.2-astra` — Resultados Oficiales Vigentes)**: Evaluación ciega libre de sesgo de auto-preferencia (Gu et al., 2026) con **`50/50` salidas RAG reales sin truncamiento ni fallbacks** (`gemini-4-hydrogen` con `thinking_level='low'`, búsqueda híbrida exacta en RAM `Float32Array` KNN + BM25 + RRF, expansión de vecinos `chunkIndex ± 1`, OCR visual de capturas, penalización de resoluciones de directorio, diversidad documental, prompt anti-contaminación entre manuales y curación ética OCR contrastada contra los PDFs originales sin fabricación de datos, `8` citas/caso) frente a las **`50/50` respuestas reales de Gemma-4 Fine-Tuned** (`ai-desa.sipangpt.com`, protocolo multiturno normalizado). Exactitud RAG: **`77.00%`** (`32 C`, `13 P`, `5 I`; **`90.0%` de respuestas útiles**, solo **`4/50` = `8.0%`** de alucinaciones explícitas; **`100.00%`** en *Normativa y Trámites* y **`90.62%`** en diálogos multiturno con `0` fallos `I`; latencia media **`12.46 s`**) vs. Fine-Tuned: **`2.00%`** (`0 C`, `2 P`, `48 I`, `96.0%` de alucinaciones explícitas, `11.28 s`) → ventaja neta **`+75.00%` (38.5× superior)**.
2. **Quinta Tanda (`gemini-4-hydrogen` inicial en SipánGPT RAG con `thinking_level='low'` + Juez Independiente `gpt-6.2-astra` — Baseline Cross-Provider Histórico)**: Auditoría ciega inicial con **50/50 respuestas RAG reales sin truncamiento** (`0` fallbacks) frente a **50/50 respuestas reales de Gemma-4 Fine-Tuned** (`ai-desa.sipangpt.com`). Exactitud RAG: **38.00%** (`5 C`, `28 P`, `17 I`, solo `16.0%` de alucinaciones explícitas) vs Fine-Tuned: **2.00%** (`1 C`, `0 P`, `49 I`, `92.0%` de alucinaciones explícitas), con RAG **11.4% más rápido** (`12.09 s` vs `13.64 s`).
3. **Cuarta Tanda (`gemini-3.8-flash` en SipánGPT RAG + Fine-Tuned Remoto en `ai-desa.sipangpt.com` — Histórico Auditado)**: Inferencia con Gemma-4 Fine-Tuned remoto (50/50 reales, **5.00%**) y Sipán-STAIR RAG con `gemini-3.8-flash`, evaluada por el mismo proveedor `gemini-3.8-flash` (**99.00%**). La auditoría posterior reveló que solo `5/50` respuestas RAG fueron generadas en vivo y `45/50` activaron el fallback del cliente por errores `503`/timeouts del modelo, motivo por el cual se deshabilitó el fallback silencioso y se ejecutó la Quinta Tanda.
4. **Tercera Tanda (`gemini-3.8-flash` en SipánGPT y Juez LLM)**: Inferencia completa `50/50` real del asistente RAG impulsada por `gemini-3.8-flash` (afectada por truncamiento de salida, promedio `407` chars) y evaluación con el Juez LLM `gemini-3.8-flash` (20.00% RAG vs 13.00% FT).
5. **Segunda Tanda (Conexión de Alta Velocidad y Calentamiento de Memoria)**: Ejecutada con `50/50` respuestas reales en red optimizada, `gemini-3.5-flash` como Juez y precarga en memoria (`45.00%` RAG en `7.47 s` vs `6.00%` FT en `12.15 s`).
6. **Primera Tanda (Conexión Limitada y Apoyo Experimental Jev - Histórico)**: Ejecutada con `50/50` respuestas reales bajo alta latencia de red (`91.76 s` RAG) y con validación cruzada tipada de System One (`55.00%` RAG vs `14.00%` FT).

> **Progresión diagnóstica intermedia (`tanda_6 → tanda_7 → tanda_8 → tanda_9 → tanda_10`)**: Tras normalizar el protocolo multiturno en el benchmark (`tanda_6`: **45.00%** RAG con `topK = 8` vs `2.00%` FT), se incorporó la re-ingesta anti-pereza de tarifarios e índice exacto en RAM (`Float32Array` KNN + BM25 + RRF + vecinos `chunkIndex ± 1`, `tanda_7`: **57.00%**), la transcripción exhaustiva de capturas de interfaz y regla anti-recitación (`tanda_8`: **67.00%**, *Normativa* al `100.00%`), la penalización de resoluciones de directorio, diversidad documental y curación de 4 errores OCR (`tanda_9`: **72.00%**, `90.0%` útiles), hasta consolidar **`tanda_10` (`77.00%`)** tras reforzar el aislamiento entre trámites/clics iniciales (`#37`, `#21`) y completar la auditoría ética OCR contra los PDFs nativos (`#23`).

---

### 🌟 1. Décima Tanda de Evaluación: Sipán-STAIR Optimizado, Auditoría Ética OCR y Juez Independiente `gpt-6.2-astra` (Resultados Oficiales Vigentes)

Evaluación integral de las **50 preguntas institucionales** bajo el **Juez Independiente Ciego `gpt-6.2-astra`** (Azure OpenAI Responses API, protocolo multiturno normalizado con preservación de `role="system"` y envío del historial previo `messages`), comparando **Sipán-STAIR (RAG)** optimizado (`gemini-4-hydrogen`, `thinking_level='low'`, índice exacto `Float32Array` KNN + BM25 + RRF en RAM, vecinos `chunkIndex ± 1`, OCR visual, filtro de resoluciones de directorio, diversidad documental, prompt anti-contaminación entre manuales y curación ética OCR verificada contra PDFs originales; **`50/50` salidas reales**, `0` fallbacks, `0` truncamientos, `8` citas por caso, longitud media `1,730.4` caracteres, rango `509–3,294`) frente a **Gemma-4 Fine-Tuned (`sipangpt` en `ai-desa.sipangpt.com`, `50/50` salidas reales)**:

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Preguntas Evaluadas** | **50** (`50/50` reales) | **50** (`50/50` reales, `0` fallbacks, `0` truncamientos) | - |
| **Respuestas Correctas (C - 1.0 pt)** | 0 (0.0%) | **32 (64.0%)** | **+64.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 2 (4.0%) | 13 (26.0%) | **+22.0%** cobertura operativa válida |
| **Respuestas Incorrectas / Fallos (I - 0.0 pt)** | 48 (96.0%) | **5 (10.0%)** | **-86.0%** reducción de fallos totales |
| **Respuestas Útiles (`C + P`)** | 2 (4.0%) | **45 (90.0%)** | **+86.0%** de orientación válida |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 48 (96.0%) | **4 (8.0%)** | **-88.0% reducción de alucinaciones fácticas** |
| **Porcentaje Global de Exactitud (%)** | **2.00%** | **77.00%** | **+75.00% exactitud fáctica (38.5× superior)** |
| **Latencia Media por Consulta** | **11.28 s** (`11,277.12 ms`; mediana `11.39 s`) | **12.46 s** (`12,455.59 ms`; mediana `12.74 s`) | `+1.18 s` por recuperación híbrida + `8` citas |

#### Desglose por Módulo Académico y Tipo de Turno (`tanda_10`)

| Dimensión Evaluada | N° Casos | Gemma-4 Fine-Tuned | Sipán-STAIR (RAG) | Desglose RAG (`C / P / I`) |
| :--- | :---: | :---: | :---: | :---: |
| **Normativa y Trámites** | 6 | 0.00% | **100.00%** | `6 C / 0 P / 0 I` |
| **Pagos y Cobranzas** | 12 | 4.17% | **79.17%** | `8 C / 3 P / 1 I` |
| **Campus Virtual y Aprendizaje** | 14 | 0.00% | **75.00%** | `9 C / 3 P / 2 I` |
| **Matrícula y Registros** | 10 | 5.00% | **75.00%** | `6 C / 3 P / 1 I` |
| **Biblioteca Virtual** | 8 | 0.00% | **62.50%** | `3 C / 4 P / 1 I` |
| **Turno: Monoturno** | 34 | 1.47% | **70.59%** | `19 C / 10 P / 5 I` |
| **Turno: Multiturno** | 16 | 3.12% | **90.62%** | **`13 C / 3 P / 0 I`** *(0 fallos)* |

#### 📈 Gráficos de Alta Resolución — Décima Tanda (300 DPI)

Ambos gráficos visualizan el desempeño de la Décima Tanda en los **5 módulos temáticos oficiales** de la institución bajo estudio (con formato numérico de coma decimal española y leyenda horizontal superior sin solapamientos):

| Exactitud Fáctica Comparada por Módulo (Décima Tanda) | Latencia Media de Inferencia por Módulo (Décima Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 10](reports/figures/tanda_10/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 10](reports/figures/tanda_10/latencia_boxplots.png) |

#### Evolución Incremental Bajo el Juez Independiente Ciego `gpt-6.2-astra` (`tanda_5 → tanda_10`)

| Tanda | Hito Técnico Principal en Sipán-STAIR (RAG) | Exactitud RAG | `C / P / I` | Útiles (`C + P`) | Alucinaciones Explícitas | Latencia Media RAG |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `tanda_5` | Baseline inicial `gemini-4-hydrogen` (`4` citas) | 38.00% | `5 / 28 / 17` | 66.0% | 8 (`16.0%`) | 12.09 s |
| `tanda_6` | Protocolo multiturno normalizado + `topK = 8` | 45.00% | `11 / 23 / 16` | 68.0% | 8 (`16.0%`) | 11.88 s |
| `tanda_7` | Re-OCR tarifarios + KNN `Float32Array` + BM25 + RRF + vecinos | 57.00% | `17 / 23 / 10` | 80.0% | 8 (`16.0%`) | 10.42 s |
| `tanda_8` | OCR visual de capturas + rewriter multiturno + anti-recitación | 67.00% | `27 / 13 / 10` | 80.0% | 10 (`20.0%`) | 11.18 s |
| `tanda_9` | Filtro resoluciones + diversidad + curación de 4 errores OCR | 72.00% | `27 / 18 / 5` | 90.0% | 4 (`8.0%`) | 13.43 s |
| **`tanda_10`** | **Prompt anti-contaminación + auditoría ética OCR vs. PDF nativo** | **77.00%** | **`32 / 13 / 5`** | **90.0%** | **4 (`8.0%`)** | **12.46 s** |

#### 💡 Hallazgos Principales de la Décima Tanda:

1. **Salto de 38.5× en Exactitud (`77.00%` vs `2.00%`) con `64.0%` de Respuestas Totalmente Exactas:**
   Bajo el mismo evaluador ciego `gpt-6.2-astra` y manteniendo fija la línea base de Gemma-4 Fine-Tuned (**2.00%**), **Sipán-STAIR (RAG)** acumuló una ganancia neta de **`+39.00 pp`** respecto a su baseline inicial (`38.00%` en `tanda_5` → **`77.00%`** en `tanda_10`), con **`32/50`** respuestas calificadas `C`, **`90.0%` (`45/50`)** de respuestas útiles y una latencia promedio más rápida (`12.46 s`).
2. **Excelencia en Multiturno (`90.62%`, `0` Fallos `I`) y Cobertura Uniforme en los 5 Módulos:**
   En los `16` diálogos de seguimiento continuo (*Campus Virtual*, *Matrícula*, *Pagos*, *Biblioteca* y *Normativa*), Sipán-STAIR logró **`90.62%` (`13 C / 3 P / 0 I`)** —cero fallos incorrectos—. Por módulos: **`Normativa y Trámites` `100.00%`** (`6/6 C`), **`Pagos y Cobranzas` `79.17%`**, **`Campus Virtual` `75.00%`**, **`Matrícula` `75.00%`** y **`Biblioteca Virtual` `62.50%`**.
3. **Eliminación de Contaminación Cruzada entre Manuales (`#37`, `#21`):**
   El refuerzo de la Directriz 6 resolvió las dos regresiones de procedimiento de `tanda_9`: **`#37` (`I → C`)** dejó de mezclar el plazo de `48 h` de *Procesos en Línea* en reembolsos del Art. 24° (exigiendo el pago previo), y **`#21` (`I → C`)** inició desde el clic exacto `SERVICIOS EN LÍNEA → Catálogo online`, junto con avances `P → C` en `#13`, `#32`, `#39` y `#46`.
4. **Evidencia Empírica sobre Gobernanza de Datos y Techo Real del Benchmark (`4/5` Fallos `I` por Divergencia GT vs. PDF):**
   La auditoría ética píxel a píxel contra los PDFs nativos demostró que **`4` de los `5` únicos casos `I` restantes (`#9`, `#22`, `#23`, `#34`)** se producen porque Sipán-STAIR obedeció fielmente a los reglamentos oficiales vigentes en PDF frente a divergencias del Ground Truth sintético del conjunto de pruebas, mientras solo **`#3`** (`P → I`, `alucinacion_detectada: False`) correspondió a una omisión procedimental real de los clics finales de importación en Zoom.

#### 🧩 Dificultades Técnicas Encontradas, Soluciones Aplicadas y Auditoría Ética de Datos

Durante la evolución experimental desde `tanda_4` hasta `tanda_10` se identificaron, aislaron y resolvieron nueve dificultades reales de ingeniería, evaluación y calidad documental:

##### Tabla 1 — Registro de Dificultades Técnicas y Metodológicas Resueltas

| # | Dificultad Encontrada (Tanda) | Causa Raíz Identificada | Solución Implementada y Verificada | Impacto Medido |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Fallback silencioso y errores `503`/timeouts** (`tanda_4`) | 45/50 consultas RAG activaron fallback local silencioso ante errores HTTP 503/SSE de `gemini-3.8-flash`. | Eliminación del fallback en `sipan_rag.py`, parser explícito de errores SSE, backoff exponencial `429/503` y migración a `gemini-4-hydrogen` (`tanda_5`). | `50/50` salidas reales (`0` fallbacks). |
| **2** | **Sesgo de auto-preferencia (*self-enhancement bias*)** (`tanda_4 → tanda_5`) | Evaluar respuestas de Gemini con jueces Gemini distorsionaba las métricas (Zheng et al., 2023; Gu et al., 2026). | Protocolo cross-provider ciego con **`gpt-6.2-astra`** vía Azure OpenAI Responses API en `openai_scorer.py` (`94.00%` concordancia en FT, $\kappa = 0.3878$). | Evaluación imparcial sin sesgo de familia. |
| **3** | **Contaminación de roles ShareGPT y pérdida de historial multiturno** (`tanda_5 → tanda_6`) | Los `16` casos multiturno incluían prompts de sistema etiquetados como `gpt` y omitían el historial previo al inferir/juzgar. | Normalización `role="system"`, `get_inference_messages()`, `format_for_judge()` con contexto completo y extracción de `gpt_turns[-1]` como Ground Truth. | `+7.00 pp` (`38% → 45%`); multiturno `62.50%`. |
| **4** | **OCR perezoso en tarifarios y pre-filtrado ciego por palabras clave** (`tanda_6 → tanda_7`) | El OCR resumía tablas extensas con *"(Extracto)"*, y PostgreSQL recortaba candidatos (`take: 40/30/25`) antes de medir similitud coseno. | Guardrail `detectTranscriptionLaziness` + re-OCR completo de *Reglamento de Cobranza* + índice exacto `Float32Array` KNN en RAM + BM25 + RRF + vecinos `chunkIndex ± 1`. | `+12.00 pp` (`45% → 57%`; *Pagos* `41.7% → 75.0%`). |
| **5** | **Truncamientos por `maxOutputTokens: 2048` (`tanda_7`) y filtro `RECITATION` (`tanda_8`)** | Pensamiento + texto excedían `2048` tokens (`#5, #37`), y la cita textual disparaba `finishReason: "content-filter"` en reglamentos públicos (`#17, #30, #48`). | Ampliación de `maxOutputTokens`, bloques `[Captura de pantalla - Interfaz]`, query rewriter multiturno e instrucción anti-recitación conservando literalidad operativa. | `+10.00 pp` (`57% → 67%`; *Normativa* `100.00%`). |
| **6** | **Artefactos OCR de demo (`GEEK SQUAD`), ruido de resoluciones y sesgo espacial** (`tanda_8 → tanda_9`) | Una captura demo de pasarela contenía `GEEK SQUAD` (`#50/#1`); hojas de `RESOLUCIÓN DE DIRECTORIO` ocupaban el Top 8 (`#41`); ubicación invertida de impresora/panel (`#43/#40`) y concentración de un solo manual (`#9/#47`). | `RAG_APPROVAL_RESOLUTION_PENALTY = 0.22`, refinamiento `hasCostSignals`, `RAG_COST_TABLE_BOOST = 0.11`, límite `RAG_MAX_CHUNKS_PER_DOC = 3`, cobertura multi-plataforma y curación de 4 errores objetivos OCR. | `+5.00 pp` (`67% → 72%`; `90.0%` útiles; aluc. `20% → 8%`). |
| **7** | **Contaminación cruzada entre manuales y salto de clics** (`tanda_9 → tanda_10`) | El LLM trasladó el plazo de `48 h` de *Procesos en Línea* al Art. 24° (`#37`), omitió el paso inicial desde Campus Virtual (`#21`) y heredó un error de imagen recortada en rúbrica PA1 (`#23`). | Regla explícita anti-contaminación y punto de partida exacto en `prompts.ts`, más corrección fiel de `#23` tras auditoría píxel a píxel de los PDFs originales. | `+5.00 pp` (`72% → 77%`; multiturno `90.62%` con `0 I`). |
| **8** | **Indisponibilidad del servidor remoto Fine-Tuned (`ai-desa.sipangpt.com`)** (`tanda_7..tanda_10`) | El endpoint remoto devolvió error Cloudflare `HTTP 530` impidiendo nuevas inferencias paramétricas. | Reutilización íntegra y auditable de las `50/50` salidas reales normalizadas de `tanda_6` y sus `50` evaluaciones FT en `gpt-6.2-astra` (`2.00%`, `11.28 s`). | Comparabilidad justa y reproducibilidad sin alteración. |
| **9** | **Solapamiento de leyenda automática en figuras 300 DPI** (`tanda_10`) | `loc="best"` ubicó la leyenda sobre `75,0%` (*Matrícula y Registros*) en `curva_exactitud_comparada.png`. | Extracción de `_place_top_legend` en `src/sipangpt_eval/reporting/charts.py` (leyenda horizontal superior centrada + `bbox_inches="tight"`, `0 Any`). | Figuras limpias a 300 DPI sin recortes. |

##### Tabla 2 — Resumen de Auditoría Ética de Datos (OCR vs. PDFs Originales, Principio de Cero Fabricación)

Para explicar los fallos residuales sin incurrir en sobreajuste al banco de pruebas, se auditaron los **11 puntos no-`C`** de `tanda_9` directamente contra las imágenes y páginas nativas de los 4 manuales PDF cargados en PostgreSQL, prohibiendo insertar cualquier dato ausente del documento oficial:

* **1 error objetivo de OCR corregido (`#23`):** en el *Manual del Aula Virtual – Docente* (pág. 29, chunk `cmwstasoh0112gowio4nk1gx1`), la imagen JPEG nativa de la rúbrica imprime literalmente `1.5 puntos` en Nivel 1 de *«Orden y organización del trabajo»* y **recorta en su borde inferior los puntajes de los Niveles 2 y 3**; el OCR previo había alucinado `1` y `0.5 puntos`. Se corrigió el chunk dejando constancia explícita del recorte visual y recalculando su embedding (`3072` dims).
* **7 divergencias verificadas entre el Ground Truth sintético del conjunto de pruebas y el PDF oficial vigente (NO alteradas éticamente):**
  - `#23`: PDF real pág. 29 imprime `1.5` (y recorta niveles 2–3), mientras el GT asume `6 puntos` para cuadrar suma `20`.
  - `#9`: PDF *Pagos Virtuales* pág. 12 muestra `CANCELADO`, `Monto`, `NroCuota` y `Fecha de Pago` en la pestaña blanca activa **`INFORMACIÓN ECONÓMICA`** (`CRONOGRAMA` figura inactiva), mientras el GT exige abrir `CRONOGRAMA`.
  - `#34`: PDF *Biblioteca* pág. 14 solo muestra **`Buscar editorial`** con check azul y logotipos; el GT solicita `Buscar en libros` y lupa.
  - `#1`: PDF *Pagos Virtuales* págs. 10–11 solo muestra placeholder `XXXXX` para Yape sin indicar `"5 o 6 dígitos"`.
  - `#16`: PDF *Pagos Virtuales* pág. 5 numera el bloque completo del formulario (`2` arriba, `1` al costado) y no campos individuales `Usuario #2`/`Contraseña #1`.
  - `#44`: en *Matrícula en Línea*, `S/ 50.00` figura únicamente en `4.3.3` *Emprendimiento* (pág. 17) y no en `4.3.2` *Computación* (pág. 15).
  - `#22`: en *Matrícula en Línea* págs. 30–33, el flujo parte de **`LISTAR CURSOS` → `Rectificar Matrícula`** y `RECTIFICACIÓN DE MATRÍCULA` es un encabezado de pantalla, no un botón inicial previo.
* **4 casos cuyo dato ya existe íntegro en la base de conocimientos (`#3`, `#10/#27/#28`, `#15`, `#42`):** el contenido real consta ya en chunks vecinos o secciones alternas (`18.2` disponibilidad semestral en pág. 53, `1. INTRODUCCIÓN` pág. 3 con `e-Library` y 5 funciones, pág. 7 `Solicitar → Para Sala → SALA 1 → 1 día`, y `8.5` pág. 24 con casillas de tarea), confirmando que **`4` de los `5` fallos `I` de `tanda_10` (`#9`, `#22`, `#23`, `#34`)** provienen de discrepancias verificadas entre el Ground Truth sintético y el manual oficial, y demostrando empíricamente que **la calidad y vigencia de los datos fuente condicionan tanto como la arquitectura RAG el desempeño final**.

---

### 🌟 2. Quinta Tanda de Evaluación: Juez Independiente `gpt-6.2-astra` y SipánGPT RAG `gemini-4-hydrogen` (Baseline Cross-Provider Histórico)

Con el objetivo de eliminar tanto el sesgo de auto-preferencia (*self-enhancement bias*, Gu et al., 2026) como los errores `503`/timeouts observados en `gemini-3.8-flash`, se ejecutaron las **50 preguntas reales sin truncamiento** en **Sipán-STAIR (RAG)** mediante **`gemini-4-hydrogen`** (`thinking_level='low'`, promedio `2,068.5` caracteres y `4` citas por caso, `0` fallbacks) manteniendo las **50 respuestas reales** de **Gemma-4 Fine-Tuned (`sipangpt` en `ai-desa.sipangpt.com`)**. Ambos sistemas fueron sometidos a **evaluación ciega en una sola pasada** por un juez de proveedor independiente (**`gpt-6.2-astra`** vía Azure OpenAI Responses API, modelo de razonamiento sin parámetro `temperature` expuesto y salida JSON estricta):

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Preguntas Evaluadas** | **50** (`50/50` reales) | **50** (`50/50` reales, `0` fallbacks) | - |
| **Respuestas Correctas (C - 1.0 pt)** | 1 (2.0%) | 5 (10.0%) | **+8.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 0 (0.0%) | 28 (56.0%) | **+56.0%** cobertura operativa válida |
| **Respuestas Incorrectas (I - 0.0 pt)** | 49 (98.0%) | 17 (34.0%) | **-64.0%** reducción de fallos totales |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 46 (92.0%) | 8 (16.0%) | **-76.0% reducción de alucinaciones fácticas** |
| **Porcentaje Global de Exactitud (%)** | **2.00%** | **38.00%** | **+36.00% exactitud fáctica (19× superior)** |
| **Latencia Media por Consulta** | **13.64 s** (~13,638 ms) | **12.09 s** (~12,086 ms; búsqueda `3.58 s`) | **-1.55 s (RAG 11.4% más rápido)** |

#### 📈 Gráficos de Alta Resolución — Quinta Tanda (300 DPI)

Ambos gráficos visualizan el desempeño de la Quinta Tanda en los **5 módulos temáticos oficiales** de la institución bajo estudio (con formato numérico de coma decimal española):

| Exactitud Fáctica Comparada por Módulo (Quinta Tanda) | Latencia Media de Inferencia por Módulo (Quinta Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 5](reports/figures/tanda_5/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 5](reports/figures/tanda_5/latencia_boxplots.png) |

#### 💡 Hallazgos Principales de la Quinta Tanda (Auditoría Cross-Provider):

1. **Superioridad Fáctica Categórica Bajo Juez Independiente (`38.00%` vs `2.00%`):**
   Al evaluar con un juez de otra familia (**`gpt-6.2-astra`**) y ocultar la identidad de ambos sistemas, **Sipán-STAIR (RAG)** multiplicó por **19×** la exactitud de **Gemma-4 Fine-Tuned** (`+36.00%` netos), alcanzando un **66.0%** de respuestas útiles (`5 C + 28 P`) frente a apenas **2.0%** (`1 C + 0 P`) de Fine-Tuned.
2. **Reducción Drástica de Alucinaciones Fácticas (`16.0%` vs `92.0%`):**
   Mientras Gemma-4 Fine-Tuned alucinó en el **92.0%** de las consultas (`46/50`), Sipán-STAIR redujo las alucinaciones explícitas al **16.0%** (`8/50`, con **`0` alucinaciones/errores `I`** en *Biblioteca Virtual*, donde alcanzó `50.0%` de exactitud, seguida por *Matrícula y Registros* con `45.0%`, *Normativa y Trámites* con `41.7%`, *Campus Virtual y Aprendizaje* con `39.3%` y *Pagos y Cobranzas* con `20.8%`).
3. **Velocidad Superior de RAG con `thinking_level='low'`:**
   Manteniendo respuestas extensas y completas (`913` a `4,306` caracteres, media `2,068.5` caracteres y `4` citas por respuesta), Sipán-STAIR promedió **`12.09 s`** (incluyendo `3.58 s` de búsqueda en pgvector), superando en velocidad a Gemma-4 remoto (`13.64 s`).
4. **Consistencia Inter-Juez en Fine-Tuned (`tanda_4` vs `tanda_5`):**
   Sobre exactamente las mismas `50` respuestas de Gemma-4 Fine-Tuned, Gemini 3.8 Flash (`tanda_4`) y `gpt-6.2-astra` (`tanda_5`) coincidieron en **`47/50` casos (`94.00%` de concordancia**, Cohen's $\kappa = 0.3878$), confirmando la incompetencia fáctica estructural del enfoque puramente paramétrico sin recuperación documental.

---

### 🌟 3. Cuarta Tanda de Evaluación: Gemma-4 Remoto (`ai-desa.sipangpt.com`) y SipánGPT RAG (`gemini-3.8-flash`) (Histórico Auditado)

En esta tanda oficial, el modelo ajustado **Gemma-4 Fine-Tuned (`sipangpt`)** se ejecutó alojado en el clúster de inferencia remoto (`https://ai-desa.sipangpt.com`), mientras que la arquitectura **Sipán-STAIR (RAG)** operó de forma local con la suite completa de recuperación semántica multietapa, reranking y generación aumentada impulsada por **`gemini-3.8-flash`**. Ambas soluciones fueron sometidas al veredicto imparcial del Juez LLM **`gemini-3.8-flash`** (Zheng et al., NeurIPS 2023) sobre las 50 preguntas institucionales del banco oficial:

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Preguntas Evaluadas** | **50** | **50** | - |
| **Respuestas Correctas (C - 1.0 pt)** | 1 (2.0%) | 49 (98.0%) | **+96.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 3 (6.0%) | 1 (2.0%) | -4.0% |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 46 (92.0%) | 0 (0.0%) | **-92.0% reducción de alucinaciones (Cero alucinaciones)** |
| **Porcentaje Global de Exactitud (%)** | **5.00%** | **99.00%** | **+94.00% exactitud fáctica** |
| **Latencia Media por Consulta** | **13.64 s** (~13,638 ms) | **45.00 s** (~44,998 ms) | RAG con recuperación exhaustiva y reranking completo |

#### 📈 Gráficos de Alta Resolución — Cuarta Tanda (300 DPI)

Ambos gráficos visualizan el desempeño de la Cuarta Tanda en los **5 módulos temáticos oficiales** de la institución bajo estudio:

| Exactitud Fáctica Comparada por Módulo (Cuarta Tanda) | Latencia Media de Inferencia por Módulo (Cuarta Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 4](reports/figures/tanda_4/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 4](reports/figures/tanda_4/latencia_boxplots.png) |

#### 💡 Hallazgos Principales de la Cuarta Tanda:

1. **Eliminación Total de Alucinaciones Fácticas en RAG:**
   Sipán-STAIR alcanzó un récord histórico de **0 alucinaciones (0.0% de error)** en las 50 consultas evaluadas, logrando **49 respuestas totalmente correctas (C)** y solo **1 respuesta parcial (P)**, lo que consolida un **99.00% de exactitud fáctica global**.
2. **Incompetencia Fáctica Crítica del Modelo Fine-Tuned sin Retrieval:**
   Al responder de manera estrictamente paramétrica desde el clúster remoto (`ai-desa.sipangpt.com`), Gemma-4 Fine-Tuned incurrió en un **92.0% de alucinaciones (46 respuestas incorrectas)**, inventando portales, enlaces desactualizados y procedimientos erróneos para trámites críticos (grados, pagos y rectificaciones).
3. **Costo Temporal Justificado por Máxima Precisión:**
   Aunque la latencia media de Sipán-STAIR se situó en **45.00 s** debido a la verificación exhaustiva de fragmentos y el análisis profundo con *thinking process* de `gemini-3.8-flash`, la fiabilidad fáctica del 99.00% garantiza una experiencia estudiantil segura sin riesgos de desinformación institucional.

---

### 🌟 4. Tercera Tanda de Evaluación: SipánGPT y Juez con `gemini-3.8-flash` (Histórico de Referencia)

En esta tanda, la arquitectura **Sipán-STAIR (RAG)** operó con el modelo más reciente de Google DeepMind (**`gemini-3.8-flash`**), el cual integra capacidades nativas de razonamiento (*medium thinking*) y análisis multimodal, siendo evaluado de forma imparcial por el Juez LLM configurado también con **`gemini-3.8-flash`**:

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Preguntas Evaluadas** | **50** | **50** | - |
| **Respuestas Correctas (C - 1.0 pt)** | 5 (10.0%) | 7 (14.0%) | **+4.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 3 (6.0%) | 6 (12.0%) | +6.0% respuestas parciales |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 42 (84.0%) | 37 (74.0%) | **-10.0%** reducción de alucinaciones |
| **Porcentaje Global de Exactitud (%)** | **13.00%** | **20.00%** | **+7.00% exactitud fáctica** |
| **Latencia Media por Consulta** | **11.47 s** (~11,465 ms) | **8.43 s** (~8,435 ms) | **-3.03 s (RAG 26.4% más rápido)** |

#### 📈 Gráficos de Alta Resolución — Tercera Tanda (300 DPI)

Ambos gráficos visualizan el desempeño de la Tercera Tanda en los **5 módulos temáticos oficiales** de la institución bajo estudio:

| Exactitud Fáctica Comparada por Módulo (Tercera Tanda) | Latencia Media de Inferencia por Módulo (Tercera Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 3](reports/figures/tanda_3/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 3](reports/figures/tanda_3/latencia_boxplots.png) |

#### 💡 Hallazgos Principales de la Tercera Tanda (`gemini-3.8-flash`):

1. **Mayor Exigencia y Rigor del Juez `gemini-3.8-flash`:**
   Al incorporar capacidades nativas de razonamiento medium, el evaluador `gemini-3.8-flash` aplica un estándar de auditoría procedimental más estricto frente al Ground Truth, penalizando omisiones de requisitos menores y recompensando la precisión fáctica literal y las citas reglamentarias completas.
2. **Eficiencia de Inferencia con Razonamiento Integrado:**
   A pesar de procesar tokens de pensamiento interno (*thinking process*), Sipán-STAIR con `gemini-3.8-flash` logró una latencia promedio de **8.43 s**, manteniéndose **26.4% más rápido** que la inferencia local de parámetros completos de Gemma-4 (**11.47 s**).
3. **Consistencia de la Ventaja RAG:**
   En las tres tandas experimentales evaluadas, la arquitectura Sipán-STAIR superó categóricamente a Gemma-4 Fine-Tuned en fidelidad fáctica, reducción de alucinaciones e idoneidad institucional.

---

### 🚀 5. Segunda Tanda de Evaluación: Entorno de Alta Velocidad (`gemini-3.5-flash`)

Bajo condiciones de conexión estables y precarga en memoria (*warm-up*), la arquitectura **Sipán-STAIR (RAG)** demostró no solo una superioridad fáctica categórica, sino también una **eficiencia temporal superior a la inferencia local de Gemma-4**:

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Preguntas Evaluadas** | **50** | **50** | - |
| **Respuestas Correctas (C - 1.0 pt)** | 1 (2.0%) | 19 (38.0%) | **+36.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 4 (8.0%) | 7 (14.0%) | +6.0% respuestas parciales |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 45 (90.0%) | 24 (48.0%) | **-42.0%** reducción de alucinaciones |
| **Porcentaje Global de Exactitud (%)** | **6.00%** | **45.00%** | **+39.00% exactitud fáctica** |
| **Latencia Media por Consulta** | **12.15 s** (~12,145 ms) | **7.47 s** (~7,472 ms) | **-4.67 s (RAG 38.5% más rápido)** |

#### 📈 Gráficos de Alta Resolución — Segunda Tanda (300 DPI)

Ambos gráficos visualizan el desempeño de la Segunda Tanda en los **5 módulos temáticos oficiales** de la institución bajo estudio:

| Exactitud Fáctica Comparada por Módulo (Segunda Tanda) | Latencia Media de Inferencia por Módulo (Segunda Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 2](reports/figures/tanda_2/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 2](reports/figures/tanda_2/latencia_boxplots.png) |

#### 💡 Hallazgos Principales de la Segunda Tanda:

1. **Reversión Radical de Latencia (RAG supera en velocidad a Fine-Tuned):**
   Con una conexión estable y el motor Next.js en memoria caliente, Sipán-STAIR promedió **7.47 s** por consulta, superando a la inferencia local de Gemma-4 (**12.15 s**). Esto demuestra que el flujo RAG con streaming SSE y recuperación vectorial en pgvector es altamente competitivo y viable para la atención en tiempo real de miles de estudiantes.
2. **Dominio en Trámites Normativos Complejos:**
   En el módulo de **Normativa y Trámites**, Sipán-STAIR alcanzó un impresionante **91.7% de exactitud**, demostrando que para procesos de titulación, grados y carné universitario, el anclaje documental fáctico es insustituible frente a un modelo de pesos fijos (Gemma-4 obtuvo 0.0% en este módulo).
3. **Control Riguroso de Alucinaciones:**
   Gemma-4 Fine-Tuned presentó un **90.0% de respuestas incorrectas** al carecer de acceso dinámico a los manuales vigentes, mientras que Sipán-STAIR redujo las alucinaciones a casi la mitad (**48.0%**), aportando siempre citas directas de reglamentos oficiales.

---

### 🏛️ 6. Primera Tanda de Evaluación: Entorno de Red Limitada (Histórico de Contraste)

En la tanda inicial, ejecutada bajo condiciones de latencia de red elevada (conexión inestable de subida/bajada):

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) / Impacto Fáctico |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | **50** | **50** | - |
| **Respuestas Correctas (C - 1.0 pt)** | 3 (6.0%) | 22 (44.0%) | **+38.0%** en respuestas exactas |
| **Respuestas Parciales (P - 0.5 pt)** | 8 (16.0%) | 11 (22.0%) | +6.0% respuestas parciales |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 39 (78.0%) | 17 (34.0%) | **-44.0%** reducción de alucinaciones |
| **Porcentaje Global de Exactitud (%)** | **14.00%** | **55.00%** | **+41.00% exactitud fáctica** |
| **Latencia Media por Consulta** | **11.89 s** (~11,893 ms) | **91.76 s** (~91,756 ms) | RAG penalizado por lentitud de red |

#### 📈 Gráficos Comparativos — Primera Tanda (300 DPI)

| Exactitud Fáctica Comparada (Primera Tanda) | Latencia Media de Inferencia (Primera Tanda) |
| :---: | :---: |
| ![Exactitud Comparada Tanda 1](reports/figures/tanda_1/curva_exactitud_comparada.png) | ![Latencia de Inferencia Tanda 1](reports/figures/tanda_1/latencia_boxplots.png) |

---

### 🔄 7. Comparativa Transversal entre las Tandas Experimentales

| Dimensión Analizada | Primera Tanda (Red Lenta / Jev) | Segunda Tanda (Red Rápida / Gemini 3.5) | Tercera Tanda (Gemini 3.8 Flash RAG y Juez) | Cuarta Tanda (Auditada: 45/50 Fallback RAG) | Quinta Tanda (Baseline Cross-Provider: `gemini-4-hydrogen` / `gpt-6.2-astra`) | Décima Tanda (Vigente: RAG Optimizado + Auditoría Ética / Juez `gpt-6.2-astra`) | Impacto / Conclusión Técnica |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Modelo Generativo RAG** | Gemini Base | Gemini Base | **Gemini 3.8 Flash** | **Gemini 3.8 Flash** | **Gemini 4 Hydrogen** (`thinking: low`) | **Gemini 4 Hydrogen** (`Float32Array` KNN + BM25 + RRF + OCR visual + anti-contaminación) | `50/50` salidas reales sin truncamiento (`0` fallbacks) |
| **Modelo Juez Evaluador** | Gemini 3.5 Flash | Gemini 3.5 Flash | **Gemini 3.8 Flash** | **Gemini 3.8 Flash** | **`gpt-6.2-astra`** (Azure OpenAI, ciego) | **`gpt-6.2-astra`** (Azure OpenAI, ciego) | Eliminación de sesgo de auto-preferencia (Gu et al., 2026) |
| **Endpoint Fine-Tuning** | Localhost (LM Studio) | Localhost (LM Studio) | Localhost (Ollama) | **ai-desa.sipangpt.com** (Ollama Remoto) | **ai-desa.sipangpt.com** (`50/50` reales) | **ai-desa.sipangpt.com** (`50/50` reales multiturno) | Misma línea base paramétrica comparada de forma justa |
| **Latencia Sipán-STAIR (RAG)** | 91.76 s | **7.47 s** | **8.43 s** | 45.00 s *(parcial)* | **12.09 s** (búsqueda `3.58 s`) | **12.46 s** (`8` citas/caso, vecinos `chunkIndex ± 1`) | Inferencia completa con recuperación híbrida en tiempo interactivo |
| **Latencia Gemma-4** | 11.89 s | 12.15 s | **11.47 s** | **13.64 s** | **13.64 s** | **11.28 s** | Inferencia sobre servidor remoto HTTP |
| **Exactitud Fáctica RAG** | 55.00% | 45.00% | 20.00% | 99.00% *(con 45/50 fallback)* | **38.00%** (`5 C`, `28 P`, `17 I`) | **77.00%** (`32 C`, `13 P`, `5 I`) | **`90.0%` útiles**; `8.0%` aluc. explícitas (`+39.00 pp` vs `tanda_5`; `90.62%` multiturno) |
| **Exactitud Fáctica Gemma-4** | 14.00% | 6.00% | 13.00% | **5.00%** | **2.00%** (`1 C`, `0 P`, `49 I`) | **2.00%** (`0 C`, `2 P`, `48 I`) | `96.0%` de alucinaciones explícitas bajo protocolo multiturno |
| **Ventaja Fáctica RAG vs FT** | **+41.00%** | **+39.00%** | **+7.00%** | +94.00% *(no válida por fallback)* | **+36.00%** (**19× superior**) | **+75.00%** (**38.5× superior**) | Superioridad fáctica categórica validada sin sesgo entre proveedores |

> *Registro técnico de iteraciones diagnósticas*: se encuentran archivadas las iteraciones intermedias `tanda_6` (normalización multiturno + `topK = 8`, **45.00%** RAG en `11.88 s`), `tanda_7` (re-OCR tarifario + KNN exacto en RAM + BM25 + RRF, **57.00%** RAG en `10.42 s`), `tanda_8` (OCR visual de capturas + anti-recitación, **67.00%** RAG en `11.18 s`, con `100.00%` en *Normativa y Trámites*) y `tanda_9` (filtro de resoluciones de directorio + diversidad documental + curación de 4 errores OCR, **72.00%** RAG en `13.43 s`), todas frente a `2.00%` de Gemma-4 FT (`11.28 s`) bajo el mismo juez `gpt-6.2-astra`.

---

## 🛡️ Validación Metodológica Complementaria (Validez Interna, Externa y Meta-evaluación — Rama `feature/V1.1`)

Para blindar la tesis frente a tres amenazas metodológicas clásicas —confusión de capacidad entre modelo base compacto y modelo comercial de frontera, riesgo de sobreajuste iterativo al banco de desarrollo (*test-set overfitting*) y ausencia de meta-evaluación humana sobre el sistema protagonista—, la rama `feature/V1.1` incorpora tres estudios complementarios auditados bajo el mismo juez independiente ciego **`gpt-6.2-astra`**:

### 1. Control de Ablación *Ceteris Paribus* (Validez Interna H2, $N = 50$)

Para aislar el aporte causal puro del motor **Sipán-STAIR RAG** manteniendo constante exactamente el mismo modelo generador base (**`gemini-4-hydrogen`**, `thinking_level='low'`, `max_output_tokens=8192`), se evaluó un brazo de control **Zero-Shot puro (sin recuperación documental ni acceso a los manuales institucionales)** sobre los mismos `50` casos de `tanda_10`:

| Métrica / Dimensión ($N = 50$) | Rama A: Gemma-4 2B FT (`ai-desa`) | Control: `gemini-4-hydrogen` Sin RAG (Zero-Shot) | Rama B: Sipán-STAIR RAG (`gemini-4-hydrogen`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Respuestas Correctas (`C` — 1.0 pt)** | 0 (0.0%) | 1 (2.0%) | **32 (64.0%)** | **+62.0%** |
| **Respuestas Parciales (`P` — 0.5 pt)** | 2 (4.0%) | 9 (18.0%) | 13 (26.0%) | +8.0% |
| **Respuestas Incorrectas (`I` — 0.0 pt)** | 48 (96.0%) | 40 (80.0%) | **5 (10.0%)** | **-70.0%** |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 48 / 50 (96.0%) | 30 / 50 (60.0%) | **4 / 50 (8.0%)** | **-26 casos (-86.7%)** |
| **Exactitud Global Ponderada (%)** | **2.00%** | **11.00%** | **77.00%** | **+66.00 pp** (**7×** exactitud) |
| **Latencia Media por Consulta** | 11.28 s | 6.29 s | 12.46 s | +6.16 s por recuperación híbrida |

* **Descomposición matemática de la brecha total (`+75.00 pp`):** solo **`+9.00 pp`** provienen de la diferencia de capacidad paramétrica del modelo base sin RAG (`11.00%` vs. `2.00%`), mientras **`+66.00 pp`** (**88.0%** de la ganancia total) corresponden al **aporte causal neto aislado de Sipán-STAIR** sobre exactamente el mismo modelo base (`42/50` victorias RAG frente a Zero-Shot, `6/50` empates y `2/50` retrocesos explicados por divergencias GT vs. PDF en `#22` y `#34`).

| Exactitud Comparada 3 Vías — Ablación (300 DPI) | Latencia Media 3 Vías — Ablación (300 DPI) |
| :---: | :---: |
| ![Exactitud Comparada Ablación 3 Vías](reports/figures/ablacion_zeroshot/ablacion_exactitud_comparada.png) | ![Latencia Media Ablación 3 Vías](reports/figures/ablacion_zeroshot/ablacion_latencia_boxplots.png) |

* **Documentación técnica completa:** [INFORME_ABLACION_CETERIS_PARIBUS.md](reports/tables/ablacion_zeroshot/INFORME_ABLACION_CETERIS_PARIBUS.md) y matriz detallada en [matriz_ablacion_zeroshot.xlsx](data/results/ablacion_zeroshot/matriz_ablacion_zeroshot.xlsx).

### 2. Evaluación Ciega Final *Held-Out* (Validez Externa CRISP-ML(Q), $N = 25$ Casos Vírgenes)

Conforme a **CRISP-ML(Q)** (Studer et al., 2021), el banco de `50` preguntas (`benchmark_test_50.jsonl`) se reclasifica formalmente como **Conjunto de Validación y Calibración Iterativa (*Dev/Validation Set*)** para Sipán-STAIR (mientras permaneció estrictamente ciego para Gemma-4 FT). Con Sipán-STAIR congelado en `tanda_10`, se construyó un **Conjunto de Prueba Ciego Final (*Held-Out Blind Test Set*) de `25` preguntas 100% vírgenes** (`benchmark_heldout_25.jsonl`: `5` por módulo, `17` monoturno + `8` multiturno, similitud léxica máxima de Jaccard `0.238` frente a los `450` casos históricos y Ground Truth *verbatim* de los `13` documentos oficiales vigentes), ejecutando **una única corrida ciega de 3 vías**:

| Métrica / Dimensión (*Held-Out*, $N = 25$) | Rama A: Gemma-4 2B FT (`ai-desa`) | Control: `gemini-4-hydrogen` Sin RAG (Zero-Shot) | Rama B: Sipán-STAIR RAG (congelado `tanda_10`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Respuestas Correctas (`C` — 1.0 pt)** | 0 (0.0%) | 1 (4.0%) | **13 (52.0%)** | **+48.0%** |
| **Respuestas Parciales (`P` — 0.5 pt)** | 1 (4.0%) | 2 (8.0%) | 8 (32.0%) | +24.0% |
| **Respuestas Incorrectas (`I` — 0.0 pt)** | 24 (96.0%) | 22 (88.0%) | **4 (16.0%)** | **-72.0%** |
| **Respuestas Útiles (`C + P`)** | 1 / 25 (4.0%) | 3 / 25 (12.0%) | **21 / 25 (84.0%)** | **+72.0%** |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 24 / 25 (96.0%) | 11 / 25 (44.0%) | **4 / 25 (16.0%)** | **-7 casos (-63.6%)** |
| **Exactitud Monoturno (17 casos) / Multiturno (8 casos)** | 0.00% / 6.25% | 11.76% / 0.00% | **61.76% / 81.25%** | **+50.00 pp / +81.25 pp** |
| **Exactitud Global Ponderada (%)** | **2.00%** | **8.00%** | **68.00%** | **+60.00 pp** (**8.5×** exactitud) |
| **Latencia Media por Consulta** | 12.06 s | 5.96 s | 12.63 s | +6.68 s |

* **Generalización fuera de muestra:** Frente al *Dev Set* (`77.00%`), el sesgo optimista queda acotado a **`-9.00 pp`**, sosteniendo una brecha total de **`+66.00 pp` (`34×`)** donde **`+60.00 pp`** (**90.9%** de la ventaja total) provienen del aporte causal aislado de Sipán-STAIR (`19/25` victorias sobre Zero-Shot, `6/25` empates y **`0/25` derrotas**).
* **Auditoría de fuga semántica (`gemini-embedding-2`, `3072` dims) y disyunción estructural:** Complementando la cota léxica de Jaccard (`<= 0.238`), la similitud de coseno máxima frente al *Dev Set* ($N = 50$) arrojó mediana **`0.7621`** y máximo **`0.8259`** (`0` casos $\ge 0.85$), y frente a los `400` diálogos históricos (`350` *Train* + `50` *Dev*) mediana **`0.8236`** y máximo **`0.8975`** (`0` casos $\ge 0.90$; los `4` casos $\ge 0.85$ solo ocurren en *Train* y obtuvieron `P` en RAG). Además, **`80.00%` (`20/25`)** de los casos pertenecen a capítulos o secciones normativas completamente disjuntos de *Dev* (`20.00%` de documentos inéditos en *Dev*; **`75.00%`–`80.00%`** de exactitud RAG en los subconjuntos estrictamente disjuntos y **`100.00%`** de disyunción en sub-procedimientos). Ver [INFORME_AUDITORIA_FUGA_SEMANTICA_HELDOUT.md](reports/tables/heldout_ciego/INFORME_AUDITORIA_FUGA_SEMANTICA_HELDOUT.md).

| Exactitud Comparada 3 Vías — *Held-Out* (300 DPI) | Latencia Media 3 Vías — *Held-Out* (300 DPI) |
| :---: | :---: |
| ![Exactitud Comparada Held-Out 3 Vías](reports/figures/heldout_ciego/heldout_exactitud_comparada.png) | ![Latencia Media Held-Out 3 Vías](reports/figures/heldout_ciego/heldout_latencia_boxplots.png) |

* **Documentación técnica completa:** [INFORME_HELDOUT_CIEGO.md](reports/tables/heldout_ciego/INFORME_HELDOUT_CIEGO.md) y matriz detallada en [matriz_heldout_ciego.xlsx](data/results/heldout_ciego/matriz_heldout_ciego.xlsx).

### 3. Meta-evaluación Humana vs. Juez LLM `gpt-6.2-astra` (*Held-Out* RAG, $N = 25$)

Para validar la confiabilidad del juez automático directamente sobre **Sipán-STAIR RAG** con distribución balanceada (`13 C / 8 P / 4 I`) conforme a Zheng et al. (2023) y Gu et al. (2026), los dos evaluadores humanos (`tesista_1` y `tesista_2`) calificaron ciegamente las **`25` respuestas RAG del *Held-Out*** frente al *Ground Truth verbatim*. Ambos anotadores registraron exactamente el mismo perfil (**`20 C / 5 P / 0 I`**, exactitud humana **`90.00%`**, acuerdo entre sí `25/25 = 100.00%`), reportado transparentemente como **consenso del equipo tesista** (con la incorporación de un 3.er evaluador externo como mejora futura):

| Métrica de Meta-evaluación ($N = 25$) | Resultado | Lectura Científica |
| :--- | :---: | :--- |
| **Exactitud Consenso Humano (`20 C / 5 P / 0 I`)** | **90.00%** | `25/25` respuestas valoradas como operativamente útiles |
| **Exactitud Juez LLM `gpt-6.2-astra` (`13 C / 8 P / 4 I`)** | **68.00%** | `21/25` respuestas útiles (`84.0%`), **`−22.00 pp`** más severo |
| **Acuerdo exacto (`C=C`, `P=P`, `I=I`)** | **15 / 25 (60.00%)** | `10` discrepancias totales (`#2, #3, #9, #12, #13, #14, #15, #16, #20, #22`) |
| **Acuerdo ordinal adyacente ($\|\Delta\| \le 1$ escalón)** | **24 / 25 (96.00%)** | Solo `#12` difiere en 2 escalones (`C` humano vs. `I` LLM por cifra de recargo no confirmada) |
| **Acuerdo binario Útil (`C`/`P`) vs. Fallida (`I`)** | **21 / 25 (84.00%)** | Sólida consistencia operativa |
| **Kappa de Cohen ($\kappa$ / $\kappa_{\text{lin}}$ / $\kappa_{\text{quad}}$)** | **0.2308 / 0.3210 / 0.4248** | Acuerdo ordinal **Moderado** en $\kappa_{\text{quad}}$ (Landis & Koch, 1977) |
| **Sesgo de indulgencia del LLM (`LLM > Humano`)** | **0 / 25 (0.00%)** | **Cero inflación:** en **10/10 discrepancias (100%)** `gpt-6.2-astra` penalizó más fuerte |

* **Conclusión clave:** Queda refutada empíricamente cualquier sospecha de inflación por el árbitro automático: `gpt-6.2-astra` actúa como un **juez estrictamente conservador** (`0/25` sobrecalificaciones respecto al criterio humano), por lo que el **`68.00%`** en *Held-Out* (y el **`77.00%`** en *Dev Set*) constituyen **cotas inferiores conservadoras**.
* **Informe y planillas auditadas:** [INFORME_METAEVALUACION_HUMANA.md](reports/tables/heldout_ciego/INFORME_METAEVALUACION_HUMANA.md), [PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md](reports/tables/heldout_ciego/PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md) y [PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md](reports/tables/heldout_ciego/PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md).

### 4. Auditoría de Recuperación Documental de Sipán-STAIR (`Recall@K`, `Precision@K`, `MRR` y `nDCG@8`)

Para validar cuantitativamente la etapa de recuperación previa a la generación (a costo `$0` sobre las `8` citas ordenadas persistidas en `run_sipan_stair_rag.json`), se reconstruyó el documento fuente esperado para el **100%** de los casos de *Dev* (`50/50`) y *Held-Out* (`25/25`):

| Métrica de Recuperación Documental | *Dev Set* (`tanda_10`, $N = 50$) | *Held-Out* ($N = 25$) | Observación Técnica |
| :--- | :---: | :---: | :--- |
| **Document HitRate@1 / Chunk-P@1** | **80.00%** (`40/50`) | **84.00%** (`21/25`) | Fuente esperada en el primer lugar en > 4 de cada 5 consultas |
| **Document HitRate@3** | **92.00%** (`46/50`) | **96.00%** (`24/25`) | Cobertura casi total en el Top-3 |
| **Document HitRate@5 / HitRate@8** | **98.00% / 100.00%** | **100.00% / 100.00%** | **`DocRecall@8 = 100.00%`** en ambos bancos (`0` fallos documentales) |
| **Document MRR@8** | **0.8708** | **0.9033** | Rango medio del primer acierto cercano a la posición `1.1` |
| **Document nDCG@8** | **0.9026** | **0.9284** | Ordenamiento concentrado en las primeras posiciones |
| **Chunk Precision@3 / Precision@8** | **0.7133 / 0.4025** | **0.7867 / 0.5200** | Consistente con la regla de diversidad `RAG_MAX_CHUNKS_PER_DOC = 3` |
| **Article-Level Hit@8 (*Held-Out*)** | N/A | **92.86%** (`13/14`) | En `#12`, `#13` y `#15`, la ponderación tarifaria desplazó cláusulas específicas |

* **Naturaleza heurística de `routeQueryToToCBranches`:** Enrutador determinista en RAM (`< 1 ms`, Top-6 ramas) diseñado para evitar el sobrecosto y la latencia de una llamada LLM adicional sobre el árbol ToC; la ablación aislada con/sin poda ToC queda declarada como trabajo futuro.
* **Informe técnico completo:** [INFORME_METRICAS_RECUPERACION_STAIR.md](reports/tables/recuperacion_stair/INFORME_METRICAS_RECUPERACION_STAIR.md).

### 5. Costos Operativos Reales de Producción y Balance *Green AI*

A partir de la factura anual real de infraestructura (**OVH US LLC**, VPS Essential `2 vCores / 4 GB RAM / 40 GB SSD`: **`$78.66 USD/año`** tras descuento de compromiso anual sobre `$131.10`, equivalente a **`$6.56 USD/mes`** o **`$26.22 USD/ciclo`**) y los precios vigentes en *Paid Tier* (garantizando política de privacidad *"Used to improve our products: No"*: `gemini-4-hydrogen` `$1.50/$7.50`, `gemini-3.1-flash-lite` `$0.25/$1.50`, `gemini-embedding-2` `$0.20` por `1M` tokens), se proyecta el costo operativo para **`1500` consultas/ciclo** (ingesta única inicial de `13` manuales = `$0.03 USD`):

| Horizonte Operativo | Infraestructura Fija (VPS) | Consumo APIs (Base – Cota Alta) | Costo Total (TCO) | Costo Unitario / Mensual |
| :--- | :---: | :---: | :---: | :---: |
| **Por consulta (*Paid Tier*)** | — | `$0.01495 – $0.01922 USD` | **`$0.032 – $0.037 USD`** *(incl. VPS)* | ~S/ 0.12–0.14 por atención 24/7 |
| **Por ciclo (`4` meses, `1500` consultas)** | `$26.22 USD` | `$22.42 – $28.83 USD` | **`$48.64 – $55.05 USD/ciclo`** | Cobertura continua institucional |
| **Anual (`12` meses, `3500` consultas)** | `$78.66 USD` | `$52.32 – $67.28 USD` | **`$130.98 – $145.94 USD/año`** | **`$10.92 – $12.16 USD/mes`** totales |

* **Balance *Green AI / Edge* vs. Fidelidad Normativa:** Aunque `Gemma-4 2B Q4_K_M` en Edge consumió `~37.8 Wh` totales en entrenamiento, su `2.00%` de exactitud (`96.0%` de alucinaciones) impide su uso autónomo en trámites críticos. Sipán-STAIR prioriza la seguridad del usuario preservando principios de *Green Software* (VPS `2 vCores` sin GPU 24/7, poda sub-milisegundo, índice RAM y modelos ligeros `hydrogen`/`flash-lite`), declarando la opacidad energética en la nube como limitación y `Gemma-4 local + Sipán-STAIR RAG` como evolución futura.
* **Informe técnico completo:** [INFORME_COSTOS_PRODUCCION_Y_GREEN_AI.md](reports/tables/costos_green_ai/INFORME_COSTOS_PRODUCCION_Y_GREEN_AI.md).

---

## 🖥️ Condiciones y Entorno Experimental de la Prueba

Para garantizar la **reproducibilidad científica** exigida en la sustentación de tesis:

### 1. Entorno de Hardware
- **Equipo de Prueba:** Mac Mini M4 (Apple Silicon, memoria unificada, arquitectura ARM64).
- **Aceleración:** Inferencia local con soporte Metal / Neural Engine.

### 2. Configuración del Modelo Gemma-4 Fine-Tuned (LoRA)
- **Motor de Inferencia:** Servidor local **Ollama** (`http://localhost:11434/api/generate`).
- **Modelo Compilado:** Modelo `sipangpt` derivado de `unsloth_gemma-4-E2B-it_1789791679-GGUF` (cuantización `gemma-4-E2B-it.Q4_K_M.gguf` exportada vía Unsloth).
- **System Prompt Oficial:** Inyectado de manera fija en todas las inferencias para estandarizar la personalidad del asistente.

### 3. Configuración de Sipán-STAIR (RAG Architecture)
- **Plataforma Web:** Aplicación **Next.js** en puerto local 3000 (`/api/chat`).
- **Autenticación:** Cabecera `x-api-key: sipangpt-local-perf-key` asociada al usuario de rendimiento `benchmark-agent@sipangpt.local`.
- **Vector Store:** PostgreSQL con extensión pgvector, consultas vía Prisma ORM y reranking contextual.

### 4. Banco de Pruebas (Ground Truth)
- **Origen del Banco de Pruebas:** Las 50 preguntas de prueba fueron extraídas directamente del split `test` del conjunto de datos público de evaluación alojado en Hugging Face Hub (configurado técnicamente mediante `HF_DATASET_NAME` en `.env` y listado en la sección de recursos técnicos), garantizando un muestreo representativo de las consultas estudiantiles reales.
- **Distribución y Protocolo Multiturno:** **68% Monoturno (34 preguntas)** y **32% Multiturno (16 diálogos de soporte continuo)**. Tras la normalización de formato, los prompts de sistema ShareGPT se preservan como `role="system"`, ambos clientes (`SipanRAGClient` y `LocalGemmaClient`) envían el historial conversacional real previo (`get_inference_messages()`), y los jueces evalúan en contexto completo (`format_for_judge()`) frente a la respuesta operativa final (`gpt_turns[-1]`), cubriendo los 5 módulos:
  - Campus Virtual y Aprendizaje (14 casos)
  - Pagos y Cobranzas (12 casos)
  - Matrícula y Registros (10 casos)
  - Biblioteca Virtual (8 casos)
  - Normativa y Trámites (6 casos)

---

## 🔬 Apoyo Experimental Adicional: Validación con TypeSafe AI Jev (System One)

Como apoyo experimental complementario y validación cruzada independiente al Juez LLM principal, se incorporó una evaluación utilizando el modelo de arquitectura System One **TypeSafe AI Jev** vía **Vercel AI Gateway** (`typesafe-ai/jev`).

A diferencia de los LLMs conversacionales que generan texto libre token a token, Jev analiza el estado completo del caso y emite **decisiones tipadas y calibradas directas**:
- `choice`: Clasificación categórica de veredicto (`C`, `P`, `I`) con distribución de probabilidades y nivel de confianza.
- `boolean`: Detección probabilística binaria de alucinación fáctica.
- `score`: Calificación numérica de consistencia y calidad técnica (escala de 0 a 3).

### Resultados de la Validación Experimental Jev:

| Métrica Experimental Jev (System One) | Gemma-4 Fine-Tuned | Sipán-STAIR (RAG) | Diferencia / Tendencia |
| :--- | :---: | :---: | :---: |
| **Veredicto Jev Correcto ('C')** | 0 (0.0%) | 5 (10.0%) | +10.0% respuestas óptimas |
| **Veredicto Jev Parcial ('P')** | 1 (2.0%) | 16 (32.0%) | +30.0% respuestas parciales |
| **Veredicto Jev Incorrecto ('I')** | 49 (98.0%) | 29 (58.0%) | -40.0% respuestas incorrectas |
| **Exactitud Calibrada Jev (%)** | **1.00%** | **26.00%** | **+25.00% a favor de RAG** |
| **Alucinaciones Detectadas (Prob >= 0.50)** | 49 (98.0%) | 41 (82.0%) | -16.0% alucinaciones detectadas |
| **Calidad Técnica Media (Escala 0 a 3)** | 0.33 | 1.06 | +0.73 puntos de fidelidad |
| **Latencia Media del Evaluador Jev** | 1,167.89 ms | 1,167.89 ms | Inferencia tipada ultra-rápida |

### 📈 Gráficos de Evaluación Experimental con Jev (300 DPI)

Ambos gráficos analizan las decisiones tipadas del modelo Jev para los 5 módulos temáticos institucionales:

| Exactitud Calibrada por Módulo (Jev System One) | Calidad Técnica Media por Módulo (Escala 0 a 3 - Jev) |
| :---: | :---: |
| ![Exactitud Calibrada Jev](reports/figures/jev_exactitud_comparada.png) | ![Calidad Técnica Jev](reports/figures/jev_calidad_tecnica.png) |

### 💡 Hallazgos Principales de la Evaluación Experimental con Jev:

1. **Severidad y Calibración Estricta de la Evaluación System One:**
   A diferencia del Juez conversacional LLM (Gemini), que evalúa el discurso y la estructura sintáctica, el modelo **Jev** analiza directamente el estado lógico tipado del caso. Como resultado, penalizó drásticamente a **Gemma-4 Fine-Tuned (1.00% de exactitud calibrada)** debido a su incapacidad para reproducir con exactitud parámetros normativos (montos, fechas y requisitos oficiales) sin memoria documental en tiempo real, detectando un **98.0%** de tasa de alucinación fáctica en sus respuestas.

2. **Superioridad y Resiliencia Fáctica de Sipán-STAIR (RAG):**
   Sipán-STAIR alcanzó un **26.00%** de exactitud calibrada estricta bajo Jev, superando por **+25.00%** al modelo Fine-Tuned. Asimismo, la calidad técnica media asignada por Jev fue de **1.06 sobre 3.00** para RAG frente a apenas **0.33 sobre 3.00** para Fine-Tuned (más de 3.2 veces mayor solidez procedimental). Los módulos con requerimientos de trámite más estrictos (*Normativa y Trámites* con 41.7% y *Pagos y Cobranzas* con 33.3%) demostraron el mayor beneficio del anclaje documental y las citas normativas.

3. **Detección Fina de Desviaciones Fácticas:**
   Jev identificó un 82.0% de advertencia de alucinación en Sipán-STAIR y 98.0% en Fine-Tuned. Este análisis probabilístico reveló que, si bien Sipán-STAIR extrae las normativas correctas, omisiones menores en pasos secundarios o resúmenes no literales son catalogados por un evaluador System One como desvíos de la referencia, proveyendo una auditoría complementaria invaluable para robustecer el grounding fáctico.

4. **Eficiencia Computacional y Latencia de Decisión Tipada:**
   Mientras que el arbitraje con el Juez LLM conversacional requiere generación secuencial token a token de razonamientos en lenguaje natural (~5 a 10 segundos por evaluación), Jev resolvió cada decisión tipada (`choice`, `boolean`, `score`) en una latencia media de **1,167.89 ms** (~1.17 s), demostrando su utilidad como guardián de calidad (*guardrail*) en tiempo real para aplicaciones de producción.

> **Conclusión del apoyo experimental:** Jev ratifica de forma independiente la misma tendencia fáctica del Juez principal: la arquitectura RAG supera ampliamente al modelo Fine-Tuned en veracidad, control de alucinaciones y calidad técnica reglamentaria.

---

## 📁 Estructura del Proyecto (`src-layout`)

```text
codigo_para_evaluar_sipangpt_benchmark/
├── .env.example                     # Plantilla segura de variables de entorno (sin credenciales)
├── .gitignore                       # Ignora archivos sensibles (.env, caches, venv)
├── pyproject.toml                   # Configuración del paquete y dependencias (mypy, pytest)
├── README.md                        # Informe metodológico y resultados oficiales
├── AGENTS.md                        # Guía de arquitectura para agentes e IA
│
├── data/
│   ├── ground_truth/                # Bancos de pruebas oficiales (Dev 50 + Held-Out virgen 25)
│   │   ├── benchmark_test_50.jsonl
│   │   └── benchmark_heldout_25.jsonl
│   └── results/                     # Resultados persistidos (organizados por tandas de evaluación)
│       ├── tanda_1/                 # Primera Tanda (Histórico con red lenta y soporte Jev)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── jev_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   ├── matriz_evaluacion_jev.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_2/                 # Segunda Tanda (Red optimizada con Gemini 3.5 Flash)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_3/                 # Tercera Tanda (Gemini 3.8 Flash en SipánGPT y Juez LLM)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_4/                 # Cuarta Tanda (Histórico auditado con 45/50 fallback RAG)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_5/                 # Quinta Tanda (gemini-4-hydrogen RAG + Juez ciego gpt-6.2-astra)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_6/                 # Sexta Tanda (Iteración diagnóstica multiturno corregido + RAG topK=8)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_7/                 # Séptima Tanda (Re-OCR tarifarios + KNN exacto Float32Array + BM25 + RRF)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_8/                 # Octava Tanda (OCR visual de capturas + anti-recitación)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_9/                 # Novena Tanda (Filtro resoluciones + diversidad + curación OCR: 72.00%)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── tanda_10/                # Décima Tanda Oficial Vigente (77.00% RAG vs 2.00% FT | gpt-6.2-astra)
│       │   ├── run_gemma4_finetuned.json
│       │   ├── run_sipan_stair_rag.json
│       │   ├── judge_evaluations_cache.json
│       │   ├── matriz_comparativa_final.xlsx
│       │   └── banco_pruebas_50.xlsx
│       ├── ablacion_zeroshot/       # Control de Ablación Ceteris Paribus (gemini-4-hydrogen Sin RAG | feature/V1.1)
│       │   ├── run_gemini_zeroshot.json
│       │   ├── ablation_judge_cache.json
│       │   └── matriz_ablacion_zeroshot.xlsx
│       └── heldout_ciego/           # Evaluación Ciega Final Held-Out (25 casos vírgenes, 3 vías | feature/V1.1)
│           ├── banco_pruebas_heldout_25.xlsx
│           ├── run_gemma4_finetuned.json
│           ├── run_gemini_zeroshot.json
│           ├── run_sipan_stair_rag.json
│           ├── heldout_judge_cache.json
│           └── matriz_heldout_ciego.xlsx
│
├── reports/
│   ├── figures/                     # Figuras en alta resolución (300 DPI)
│   │   ├── tanda_1/                 # Gráficos Primera Tanda (Juez LLM y Jev)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   ├── latencia_boxplots.png
│   │   │   ├── jev_exactitud_comparada.png
│   │   │   └── jev_calidad_tecnica.png
│   │   ├── tanda_2/                 # Gráficos Segunda Tanda (Red optimizada, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_3/                 # Gráficos Tercera Tanda (Gemini 3.8 Flash, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_4/                 # Gráficos Cuarta Tanda (Histórico auditado, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_5/                 # Gráficos Quinta Tanda (gpt-6.2-astra, 5 módulos, coma española)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_6/                 # Gráficos Sexta Tanda (Iteración diagnóstica, 5 módulos, coma española)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_7/                 # Gráficos Séptima Tanda (KNN Float32Array + BM25 + RRF)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_8/                 # Gráficos Octava Tanda (OCR visual + anti-recitación)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_9/                 # Gráficos Novena Tanda (Filtro resoluciones + diversidad)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_10/                # Gráficos Décima Tanda Vigente (gpt-6.2-astra, 5 módulos, leyenda superior)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── ablacion_zeroshot/       # Gráficos de Ablación Ceteris Paribus 3 vías (feature/V1.1)
│   │   │   ├── ablacion_exactitud_comparada.png
│   │   │   └── ablacion_latencia_boxplots.png
│   │   └── heldout_ciego/           # Gráficos Held-Out Ciego 3 vías (25 casos vírgenes | feature/V1.1)
│   │       ├── heldout_exactitud_comparada.png
│   │       └── heldout_latencia_boxplots.png
│   └── tables/                      # Tablas Markdown para el documento de tesis
│       ├── tanda_1/                 # Tabla de exactitud Primera Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_2/                 # Tabla de exactitud Segunda Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_3/                 # Tabla de exactitud Tercera Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_4/                 # Tabla de exactitud Cuarta Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_5/                 # Tabla de exactitud Quinta Tanda (gpt-6.2-astra)
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_6/                 # Tabla de exactitud Sexta Tanda (Iteración diagnóstica)
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_7/                 # Tabla de exactitud Séptima Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_8/                 # Tabla de exactitud Octava Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_9/                 # Tabla de exactitud Novena Tanda
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_10/                # Tabla de exactitud Décima Tanda Vigente (gpt-6.2-astra)
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── ablacion_zeroshot/       # Defensa de validez interna H2 (Ceteris Paribus | feature/V1.1)
│       │   ├── tabla_ablacion_ceteris_paribus.md
│       │   └── INFORME_ABLACION_CETERIS_PARIBUS.md
│       ├── costos_green_ai/         # Análisis de costos reales VPS/API y trade-off Green AI (feature/V1.1)
│       │   └── INFORME_COSTOS_PRODUCCION_Y_GREEN_AI.md
│       ├── heldout_ciego/           # Defensa de validez externa Held-Out, Fuga Semántica y Meta-evaluación (feature/V1.1)
│       │   ├── tabla_heldout_ciego.md
│       │   ├── INFORME_HELDOUT_CIEGO.md
│       │   ├── INFORME_AUDITORIA_FUGA_SEMANTICA_HELDOUT.md
│       │   ├── PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md
│       │   ├── PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md
│       │   └── INFORME_METAEVALUACION_HUMANA.md
│       └── recuperacion_stair/      # Métricas de recuperación IR Recall@K/MRR/nDCG (feature/V1.1)
│           └── INFORME_METRICAS_RECUPERACION_STAIR.md
│
├── src/
│   └── sipangpt_eval/
│       ├── config.py                # Configuración centralizada vía Pydantic Settings
│       ├── schemas/                 # Data contracts con tipado estricto (0 Any)
│       │   ├── benchmark.py         # Modelos de turnos, módulos, historial multiturno y format_for_judge()
│       │   ├── inference.py         # Modelos de respuestas, tiempos y citas
│       │   ├── evaluation.py        # Rúbrica C/P/I, métricas y pares evaluados
│       │   └── jev.py               # Schemas de decisiones choice, boolean y score
│       ├── extraction/              # Carga y normalización del banco de 50 preguntas
│       │   └── hf_loader.py         # Extracción HuggingFace, carga local y normalización multiturno idempotente
│       ├── clients/                 # Conectores desacoplados para inferencia
│       │   ├── base.py              # Interfaz abstracta BaseLLMClient
│       │   ├── gemini_zeroshot.py   # Conector Zero-Shot puro (gemini-4-hydrogen Sin RAG) para ablación
│       │   ├── local_gemma.py       # Conector para Gemma-4 Fine-Tuned con historial multiturno
│       │   └── sipan_rag.py         # Conector HTTP Next.js con mensajes multiturno, backoff 429/503 y error SSE
│       ├── core/                    # Lógica central del benchmark
│       │   ├── runner.py            # BenchmarkRunner (--only-rag, --allow-missing-gemma) y SingleModelRunner
│       │   ├── scorer.py            # Reference-Guided LLM Judge (Google Gemini) con contexto multiturno
│       │   ├── openai_scorer.py     # Juez Independiente Ciego (2 vías, evaluate_single_arm, evaluate_heldout)
│       │   └── jev_scorer.py        # Evaluador experimental TypeSafe AI Jev
│       └── reporting/               # Exportadores a Excel y generadores de figuras 300 DPI
│           ├── excel_generator.py   # Generador de matrices Excel (.xlsx)
│           └── charts.py            # Gráficos estadísticos con Matplotlib y Seaborn
│
├── tests/                           # Suite de pruebas automatizadas (pytest)
│   ├── test_schemas.py
│   └── test_pipeline.py
│
└── main.py                          # CLI principal de ejecución
```

---

## 🛠️ Instalación y Configuración

```bash
# 1. Crear y activar entorno virtual Python 3.11+
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependencias en modo editable
pip install -e .
```

Configurar las variables de entorno en `.env` (a partir de `.env.example`):

```env
# Endpoints de Inferencia
GEMMA_API_URL=http://localhost:11434/api/generate
GEMMA_MODEL_NAME=unsloth_gemma-4-E2B-it_1789791679-GGUF

SIPAN_RAG_API_URL=http://localhost:3000/api/chat
SIPAN_RAG_API_KEY="sipangpt-local-perf-key"
SIPAN_RAG_MODEL_CODE="gemini-4-hydrogen"
SIPAN_RAG_THINKING_LEVEL="low"

# Control de Ablación Zero-Shot (modelo base SIN RAG)
GEMINI_ZEROSHOT_MODEL_NAME="gemini-4-hydrogen"
GEMINI_ZEROSHOT_THINKING_LEVEL="low"
GEMINI_ZEROSHOT_MAX_OUTPUT_TOKENS=8192

# Hugging Face Hub
HF_DATASET_NAME=ussipan/sipangpt-V2

# Juez Principal: Gemini (NeurIPS 2023)
GEMINI_API_KEY="tu_clave_de_gemini_aqui"
JUDGE_MODEL_NAME=gemini-3.8-flash

# Juez Independiente Cross-Provider (Azure OpenAI / OpenAI Responses API)
JUDGE_PROVIDER="openai"
OPENAI_JUDGE_BASE_URL="https://tu-recurso.services.ai.azure.com/openai/v1"
OPENAI_JUDGE_API_KEY="tu_azure_openai_api_key_aqui"
OPENAI_JUDGE_MODEL_NAME="gpt-6.2-astra"

# Apoyo Experimental: TypeSafe AI Jev (Vercel AI Gateway)
VERCEL_AI_GATEWAY_KEY="tu_clave_de_vercel_ai_gateway_aqui"
VERCEL_AI_GATEWAY_URL="https://ai-gateway.vercel.sh/v1/evaluate"
```

---

## 🚀 Uso del CLI (`main.py`)

```bash
# 1. Extraer el conjunto de prueba oficial de 50 preguntas
python main.py extract

# 2. Ejecutar inferencia en ambos modelos (soporta --output-dir y --refresh-multiturno)
python main.py run --output-dir tanda_10 --delay 2.5

# 2b. [Opcional] Ejecutar únicamente Sipán-STAIR RAG reutilizando Gemma-4 persistido
python main.py run --only-rag --fresh-rag --output-dir tanda_10 --delay 2.5

# 3. Evaluar con Gemini (Juez LLM Reference-Guided)
python main.py evaluate

# 4. Evaluar de forma ciega e independiente con OpenAI / Azure OpenAI (sin re-inferencia)
python main.py evaluate-openai --source-dir tanda_10 --output-dir tanda_10

# 5. Generar figuras a 300 DPI y tablas Markdown para la Tesis
python main.py report --output-dir tanda_10

# 6. [Opcional] Ejecutar evaluación experimental de apoyo con TypeSafe AI Jev
python main.py evaluate-jev

# 6b. Control de Ablación Zero-Shot (mismo modelo base SIN RAG + contraste 3 vías contra tanda_10)
python main.py run-ablation --output-dir ablacion_zeroshot --delay 1.5
python main.py evaluate-ablation --ablation-dir ablacion_zeroshot --baseline-dir tanda_10 --output-dir ablacion_zeroshot

# 6c. Evaluación Ciega Final Held-Out (25 casos vírgenes en 3 vías)
python main.py run --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 2.0
python main.py run-ablation --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 1.5
python main.py evaluate-heldout --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --results-dir heldout_ciego --output-dir heldout_ciego

# 7. Pipeline completo automatizado
python main.py all
```

---

## 🔍 Verificación de Tipos y Suite de Pruebas

```bash
# Verificación estricta de tipos con Mypy (0 Any en todo el código)
mypy src/

# Ejecución de la suite completa de pruebas unitarias e integración
pytest -v
```

---

## 📚 Referencias Bibliográficas y Fuentes de Información (Normas APA 7ma Edición)

### 1. Literatura Científica y Metodología de Evaluación

* Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). QLoRA: Efficient finetuning of quantized LLMs. *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36, 10088–10115. https://doi.org/10.48550/arXiv.2305.14314
* Gemma Team, Mesnard, T., Hardin, C., Dadashi, R., Bhupatiraju, S., Pathak, S., Sifre, L., Rivière, M., Kale, M. S., Love, J., Tafti, P., Léonard, L., & Google DeepMind. (2024). Gemma: Open models based on Gemini research and technology. *arXiv preprint arXiv:2403.08295*. https://doi.org/10.48550/arXiv.2403.08295
* Gu, J., Jiang, X., Shi, Z., Tan, H., Zhai, X., Xu, C., Li, W., Shen, Y., Ma, S., Liu, H., Wang, S., Zhang, K., Lin, Z., Zhang, B., Ni, L., Gao, W., Wang, Y., & Guo, J. (2026). A survey on LLM-as-a-judge. *The Innovation*, 7(6), 101253. https://doi.org/10.1016/j.xinn.2025.101253
* Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., & Chen, W. (2021). LoRA: Low-rank adaptation of large language models. *arXiv preprint arXiv:2106.09685*. https://doi.org/10.48550/arXiv.2106.09685
* Kahneman, D. (2011). *Thinking, fast and slow*. Farrar, Straus and Giroux. *(Fundamento cognitivo de la dualidad de arquitecturas System One vs. System Two en modelos de evaluación).*
* Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 33(1), 159–174. https://doi.org/10.2307/2529310
* Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems (NeurIPS 2020)*, 33, 9459–9474. https://doi.org/10.48550/arXiv.2005.11401
* Schwartz, R., Dodge, J., Smith, N. A., & Etzioni, O. (2020). Green AI. *Communications of the ACM*, 63(12), 54–63. https://doi.org/10.1145/3381831
* Studer, S., Bui, T. B., Drescher, C., Hanuschkin, A., Ludwig, L., Peters, S., & Müller, K.-R. (2021). Towards CRISP-ML(Q): A machine learning process model with quality assurance methodology. *Machine Learning and Knowledge Extraction*, 3(2), 392–413. https://doi.org/10.3390/make3020020
* Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36, 46595–46623. https://doi.org/10.48550/arXiv.2306.05685

### 2. Normativas, Reglamentos y Manuales Oficiales Vigentes (Institución bajo Estudio)

* Institución bajo estudio. (2022). *Reglamento de Grados y Títulos*. Vicerrectorado de Investigación, Dirección de Grados y Títulos.
* Institución bajo estudio. (2023). *Manual de Usuario de la Plataforma Aula Virtual y Campus Virtual*. Dirección de Tecnologías de Información y Comunicaciones (DTI).
* Institución bajo estudio. (2023). *Reglamento de Cobranzas y Derechos Académicos*. Dirección General de Administración y Finanzas.
* Institución bajo estudio. (2023). *Reglamento General de Matrícula y Registros Académicos*. Vicerrectorado Académico, Dirección de Registros Académicos.
* Institución bajo estudio. (2023). *Tarifario Oficial de Tasas y Servicios Administrativos de Pregrado y Posgrado*.
* Institución bajo estudio. (2024). *Guía de Acceso al Sistema de Catálogo en Línea y Recursos Bibliográficos Digitales (Scopus, EBSCO, e-Library)*. Dirección del Centro de Información y Biblioteca Central.

### 3. Datasets y Repositorios Oficiales del Proyecto

* Gomez, J. (2026). *SipánGPT Benchmark Test Dataset* [Conjunto de datos]. Hugging Face Hub. https://huggingface.co/datasets/ussipan/sipangpt-V2
* Gomez, J. (2026). *Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs. Sipán-STAIR (RAG)* [Código fuente]. GitHub (rama main). https://github.com/jhangmez/codigo_para_evaluar_sipangpt_benchmark/tree/main
* Gomez, J. (2026). *Pipeline de Síntesis y Transformación de Dataset Multiturno en Formato ShareGPT* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_sintesis_dataset_sharegpt
* Gomez, J. (2026). *Generador y Validador de Dataset para Fine-Tuning de Modelos Gemma* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_generar_dataset_finetuning
* Gomez, J. (2026). *SipánGPT: Asistente Virtual Inteligente para Soporte Académico basado en RAG y Next.js* [Código fuente]. GitHub (rama feature/V2). https://github.com/jhangmez/sipangpt/tree/feature/V2

### 4. Especificaciones Tecnológicas, APIs y Frameworks

* Google AI. (2024). *Gemini API: Structured outputs and developer guide*. Google DeepMind. https://ai.google.dev/
* OpenAI. (2025). *OpenAI Responses API & Structured Outputs developer reference*. https://platform.openai.com/docs/api-reference/responses
* TypeSafe AI. (2024). *Jev: The first System One decision model for typed software evaluations*. TypeSafe AI Inc. https://jevtypesafeai.com/
* Unsloth AI. (2024). *Unsloth: Fast and memory-efficient LLM fine-tuning with 4-bit LoRA and GGUF export*. https://github.com/unslothai/unsloth
* Vercel. (2024). *Vercel AI SDK & AI Gateway: Unified specification for model inference and evaluation routing*. Vercel Inc. https://ai-gateway.vercel.sh/

---

## SipánGPT

<div style="display: flex; align-items: center; height: fit-content;">
  <img src="https://avatars.githubusercontent.com/u/60937214?v=4" width="40" style="margin-right: 10px;"/>
  <span>Hecho con ❤️ por Jhan Gómez P.</span>
</div>
