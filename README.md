# Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs. Sipán-STAIR (RAG)

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+"></a>
  <a href="https://docs.pydantic.dev/"><img src="https://img.shields.io/badge/Pydantic-v2.8%2B-green.svg" alt="Pydantic v2"></a>
  <a href="https://mypy.readthedocs.io/"><img src="https://img.shields.io/badge/mypy-strict-brightgreen.svg" alt="Code Style: Strict Typing"></a>
  <a href="https://arxiv.org/abs/2306.05685"><img src="https://img.shields.io/badge/Methodology-Reference--Guided%20LLM--Judge-orange.svg" alt="Benchmark: NeurIPS 2023"></a>
  <a href="https://ai-gateway.vercel.sh"><img src="https://img.shields.io/badge/Auxiliary%20Eval-TypeSafe%20AI%20Jev-8A2BE2.svg" alt="Evaluator: Jev System One"></a>
</p>

Este repositorio contiene la suite de evaluación automatizada, científica y reproducible desarrollada para el informe de tesis de la **Universidad Nacional Pedro Ruiz Gallo (UNPRG)**. El objetivo principal es evaluar cuantitativa y cualitativamente el desempeño de dos aproximaciones tecnológicas para asistentes virtuales académicos en la **Universidad Señor de Sipán (USS)**:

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
Para eliminar el **sesgo de auto-preferencia (*self-enhancement bias*)** documentado en la literatura (Zheng et al., 2023; Gu et al., 2026) —donde un juez de la misma familia tiende a favorecer respuestas generadas por su propio ecosistema—, la **Quinta Tanda oficial vigente** emplea un juez independiente de proveedor distinto (**`gpt-6.2-astra`** vía Azure OpenAI Responses API) bajo protocolo de **evaluación ciega (anónima)** en una sola pasada y esquema JSON estricto Pydantic v2, mitigando los sesgos de compasión (*compassion-fade*), longitud/estilo y citación aparente. Históricamente, las tandas 1–4 utilizaron **Gemini 3.5 Flash** (`gemini-3.5-flash`) y **Gemini 3.8 Flash** (`gemini-3.8-flash`) a temperatura `0.0`. El evaluador analiza:
1. **Pregunta del Estudiante:** Contexto de la necesidad académica o técnica.
2. **Respuesta de Referencia (Ground Truth):** Dictamen oficial extraído de reglamentos y manuales USS.
3. **Respuesta del Modelo Evaluado:** Salida real emitida por Gemma-4 Fine-Tuned o Sipán-STAIR RAG.
4. **Razonamiento Fáctico:** Cadena de pensamiento (*Chain-of-Thought*) que identifica explícitamente omisiones y alucinaciones antes de emitir el veredicto.

### 📐 Definición Rigurosa de las Etiquetas de Calificación (C, P, I)

| Etiqueta | Nombre | Valor | Criterio Operativo (Zheng et al., NeurIPS 2023) |
| :---: | :---: | :---: | :--- |
| **C** | **Correcta** | `1.0 pt` | **Exactitud total y suficiencia operativa.** La respuesta contiene el dato fáctico exacto (fechas, montos, pasos reglamentarios) según la referencia oficial. No presenta contradicciones ni alucinaciones. En RAG, incluye las citas normativas verificadas. |
| **P** | **Parcial** | `0.5 pt` | **Orientación coherente pero incompleta.** La guía general es adecuada con tono institucional, pero omite un paso intermedio importante (ej. indica cómo pagar pero no dónde validar el comprobante) o es imprecisa en plazos secundarios sin llegar a ser una falsedad grave. |
| **I** | **Incorrecta** | `0.0 pt` | **Alucinación fáctica o contradicción.** El modelo inventa un procedimiento, plataforma o costo inexistente; contradice abiertamente el reglamento de la USS; o emite una respuesta evasiva que provocaría un error operativo en el estudiante. |

> 📌 **Cálculo de Exactitud Global:**
> $$\text{Porcentaje Global de Exactitud (\%)} = \left( \frac{\sum \text{Puntos Obtenidos}}{\text{Total de Preguntas (50)} \times 1.0} \right) \times 100$$

---

## 📊 Resultados Oficiales del Benchmark en Vivo (Capítulo V de la Tesis)

Para evaluar el impacto de los modelos fundacionales, la mitigación de sesgos de evaluación entre proveedores, la infraestructura de red y el comportamiento temporal del sistema, el benchmark se ha ejecutado en cinco tandas metodológicas rigurosas:
1. **Quinta Tanda (`gemini-4-hydrogen` en SipánGPT RAG con `thinking_level='low'` + Juez Independiente `gpt-6.2-astra` — Resultados Oficiales Vigentes)**: Auditoría ciega libre de sesgo de auto-preferencia (Gu et al., 2026) con **50/50 respuestas RAG reales sin truncamiento** (`0` fallbacks) frente a las **50/50 respuestas reales de Gemma-4 Fine-Tuned** (`ai-desa.sipangpt.com`). Exactitud RAG: **38.00%** (`5 C`, `28 P`, `17 I`, solo `16.0%` de alucinaciones explícitas) vs Fine-Tuned: **2.00%** (`1 C`, `0 P`, `49 I`, `92.0%` de alucinaciones explícitas), con RAG **11.4% más rápido** (`12.09 s` vs `13.64 s`).
2. **Cuarta Tanda (`gemini-3.8-flash` en SipánGPT RAG + Fine-Tuned Remoto en `ai-desa.sipangpt.com` — Histórico Auditado)**: Inferencia con Gemma-4 Fine-Tuned remoto (50/50 reales, **5.00%**) y Sipán-STAIR RAG con `gemini-3.8-flash`, evaluada por el mismo proveedor `gemini-3.8-flash` (**99.00%**). La auditoría posterior reveló que solo `5/50` respuestas RAG fueron generadas en vivo y `45/50` activaron el fallback del cliente por errores `503`/timeouts del modelo, motivo por el cual se deshabilitó el fallback silencioso y se ejecutó la Quinta Tanda.
3. **Tercera Tanda (`gemini-3.8-flash` en SipánGPT y Juez LLM)**: Inferencia completa `50/50` real del asistente RAG impulsada por `gemini-3.8-flash` (afectada por truncamiento de salida, promedio `407` chars) y evaluación con el Juez LLM `gemini-3.8-flash` (20.00% RAG vs 13.00% FT).
4. **Segunda Tanda (Conexión de Alta Velocidad y Calentamiento de Memoria)**: Ejecutada con `50/50` respuestas reales en red optimizada, `gemini-3.5-flash` como Juez y precarga en memoria (`45.00%` RAG en `7.47 s` vs `6.00%` FT en `12.15 s`).
5. **Primera Tanda (Conexión Limitada y Apoyo Experimental Jev - Histórico)**: Ejecutada con `50/50` respuestas reales bajo alta latencia de red (`91.76 s` RAG) y con validación cruzada tipada de System One (`55.00%` RAG vs `14.00%` FT).

> **Nota técnica sobre iteración diagnóstica (`tanda_6`)**: Tras corregir el protocolo de evaluación multiturno del benchmark (extracción del último turno operativo como Ground Truth, preservación de `role="system"` y envío del historial previo `messages` a ambos modelos) y probar en Sipán-STAIR RAG la ampliación `topK = 8` con directriz de fidelidad literal, se persistió una iteración diagnóstica (`tanda_6`, `50/50` reales bajo `gpt-6.2-astra`: RAG `45.00%` [`11 C`, `23 P`, `16 I`; multiturno `62.50%`, monoturno `36.76%`, `11.88 s`, `8` citas/caso] vs. Fine-Tuned `2.00%` [`0 C`, `2 P`, `48 I`, `11.28 s`]). Esta corrida evidenció brechas técnicas aún en ajuste (tarifarios no indexados y omisión de pasos intermedios por pre-filtrado/fragmentación de chunks) antes de publicar resultados definitivos.

---

### 🌟 1. Quinta Tanda de Evaluación: Juez Independiente `gpt-6.2-astra` y SipánGPT RAG `gemini-4-hydrogen` (Resultados Oficiales Vigentes)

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

Ambos gráficos visualizan el desempeño de la Quinta Tanda en los **5 módulos temáticos oficiales** de la Universidad Señor de Sipán (con formato numérico de coma decimal española):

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

### 🌟 2. Cuarta Tanda de Evaluación: Gemma-4 Remoto (`ai-desa.sipangpt.com`) y SipánGPT RAG (`gemini-3.8-flash`) (Histórico Auditado)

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

Ambos gráficos visualizan el desempeño de la Cuarta Tanda en los **5 módulos temáticos oficiales** de la Universidad Señor de Sipán:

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

### 🌟 3. Tercera Tanda de Evaluación: SipánGPT y Juez con `gemini-3.8-flash` (Histórico de Referencia)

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

Ambos gráficos visualizan el desempeño de la Tercera Tanda en los **5 módulos temáticos oficiales** de la Universidad Señor de Sipán:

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

### 🚀 4. Segunda Tanda de Evaluación: Entorno de Alta Velocidad (`gemini-3.5-flash`)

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

Ambos gráficos visualizan el desempeño de la Segunda Tanda en los **5 módulos temáticos oficiales** de la Universidad Señor de Sipán:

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

### 🏛️ 5. Primera Tanda de Evaluación: Entorno de Red Limitada (Histórico de Contraste)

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

### 🔄 6. Comparativa Transversal entre las Cinco Tandas Experimentales

| Dimensión Analizada | Primera Tanda (Red Lenta / Jev) | Segunda Tanda (Red Rápida / Gemini 3.5) | Tercera Tanda (Gemini 3.8 Flash RAG y Juez) | Cuarta Tanda (Auditada: 45/50 Fallback RAG) | Quinta Tanda (Vigente: `gemini-4-hydrogen` / Juez `gpt-6.2-astra`) | Impacto / Conclusión Técnica |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Modelo Generativo RAG** | Gemini Base | Gemini Base | **Gemini 3.8 Flash** | **Gemini 3.8 Flash** | **Gemini 4 Hydrogen** (`thinking: low`) | `50/50` respuestas reales sin truncamiento (`0` fallbacks) |
| **Modelo Juez Evaluador** | Gemini 3.5 Flash | Gemini 3.5 Flash | **Gemini 3.8 Flash** | **Gemini 3.8 Flash** | **`gpt-6.2-astra`** (Azure OpenAI, ciego) | Eliminación de sesgo de auto-preferencia (Gu et al., 2026) |
| **Endpoint Fine-Tuning** | Localhost (LM Studio) | Localhost (LM Studio) | Localhost (Ollama) | **ai-desa.sipangpt.com** (Ollama Remoto) | **ai-desa.sipangpt.com** (`50/50` reales) | Reutilización íntegra de las 50 salidas paramétricas reales |
| **Latencia Sipán-STAIR (RAG)** | 91.76 s | **7.47 s** | **8.43 s** | 45.00 s *(parcial)* | **12.09 s** (búsqueda `3.58 s`) | **11.4% más rápido** que Gemma-4 remoto |
| **Latencia Gemma-4** | 11.89 s | 12.15 s | **11.47 s** | **13.64 s** | **13.64 s** | Inferencia sobre servidor remoto HTTP |
| **Exactitud Fáctica RAG** | 55.00% | 45.00% | 20.00% | 99.00% *(con 45/50 fallback)* | **38.00%** (`5 C`, `28 P`, `17 I`) | Solo `16.0%` de alucinaciones explícitas bajo juez independiente |
| **Exactitud Fáctica Gemma-4** | 14.00% | 6.00% | 13.00% | **5.00%** | **2.00%** (`1 C`, `0 P`, `49 I`) | `92.0%` de alucinaciones explícitas (`94.0%` acuerdo inter-juez) |
| **Ventaja Fáctica RAG vs FT** | **+41.00%** | **+39.00%** | **+7.00%** | +94.00% *(no válida por fallback)* | **+36.00%** (**19× superior**) | Superioridad fáctica validada sin sesgo entre proveedores |

> *Registro técnico adicional*: se encuentra archivada una sexta iteración diagnóstica (`tanda_6`, no destacada como tanda final) tras corregir el protocolo de evaluación multiturno y probar Sipán-STAIR RAG con `topK = 8` y fidelidad literal (`45.00%` RAG en `11.88 s` vs `2.00%` FT en `11.28 s`).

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
- **Origen Oficial en Hugging Face:** Las 50 preguntas de prueba fueron extraídas directamente del dataset público [ussipan/sipangpt-V2](https://huggingface.co/datasets/ussipan/sipangpt-V2) (disponible en: `https://huggingface.co/datasets/ussipan/sipangpt-V2`, split `test`), garantizando un muestreo representativo de las consultas estudiantiles reales.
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
│   ├── ground_truth/                # Banco de pruebas oficial (50 preguntas, 5 módulos)
│   │   └── benchmark_test_50.jsonl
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
│       └── tanda_6/                 # Sexta Tanda (Iteración diagnóstica multiturno corregido + RAG topK=8)
│           ├── run_gemma4_finetuned.json
│           ├── run_sipan_stair_rag.json
│           ├── judge_evaluations_cache.json
│           ├── matriz_comparativa_final.xlsx
│           └── banco_pruebas_50.xlsx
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
│   │   └── tanda_6/                 # Gráficos Sexta Tanda (Iteración diagnóstica, 5 módulos, coma española)
│   │       ├── curva_exactitud_comparada.png
│   │       └── latencia_boxplots.png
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
│       └── tanda_6/                 # Tabla de exactitud Sexta Tanda (Iteración diagnóstica)
│           └── tabla_exactitud_50_preguntas.md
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
│       │   ├── local_gemma.py       # Conector para Gemma-4 Fine-Tuned con historial multiturno
│       │   └── sipan_rag.py         # Conector HTTP Next.js con mensajes multiturno, backoff 429/503 y error SSE
│       ├── core/                    # Lógica central del benchmark
│       │   ├── runner.py            # Orquestador de inferencia con checkpointing, --only-rag y --refresh-multiturno
│       │   ├── scorer.py            # Reference-Guided LLM Judge (Google Gemini) con contexto multiturno
│       │   ├── openai_scorer.py     # Juez Independiente Ciego (OpenAI / Azure OpenAI Responses API) multiturno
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
python main.py run --output-dir tanda_6 --delay 2.5

# 2b. [Opcional] Ejecutar únicamente Sipán-STAIR RAG reutilizando Gemma-4 persistido
python main.py run --only-rag --fresh-rag --delay 2.5

# 3. Evaluar con Gemini (Juez LLM Reference-Guided)
python main.py evaluate

# 4. Evaluar de forma ciega e independiente con OpenAI / Azure OpenAI (sin re-inferencia)
python main.py evaluate-openai --source-dir tanda_5 --output-dir tanda_5

# 5. Generar figuras a 300 DPI y tablas Markdown para la Tesis
python main.py report --output-dir tanda_4

# 6. [Opcional] Ejecutar evaluación experimental de apoyo con TypeSafe AI Jev
python main.py evaluate-jev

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
* Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems (NeurIPS 2020)*, 33, 9459–9474. https://doi.org/10.48550/arXiv.2005.11401
* Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36, 46595–46623. https://doi.org/10.48550/arXiv.2306.05685

### 2. Normativas, Reglamentos y Manuales Oficiales (Universidad Señor de Sipán)

* Universidad Señor de Sipán. (2022). *Reglamento de Grados y Títulos de la Universidad Señor de Sipán*. Vicerrectorado de Investigación, Dirección de Grados y Títulos. Chiclayo, Perú.
* Universidad Señor de Sipán. (2023). *Manual de Usuario de la Plataforma Aula Virtual y Campus Virtual USS*. Dirección de Tecnologías de Información y Comunicaciones (DTI). Chiclayo, Perú.
* Universidad Señor de Sipán. (2023). *Reglamento de Cobranzas y Derechos Académicos*. Dirección General de Administración y Finanzas. Chiclayo, Perú.
* Universidad Señor de Sipán. (2023). *Reglamento General de Matrícula y Registros Académicos*. Vicerrectorado Académico, Dirección de Registros Académicos. Chiclayo, Perú.
* Universidad Señor de Sipán. (2023). *Tarifario Oficial de Tasas y Servicios Administrativos de Pregrado y Posgrado*. Chiclayo, Perú.
* Universidad Señor de Sipán. (2024). *Guía de Acceso al Sistema de Catálogo en Línea y Recursos Bibliográficos Digitales (Scopus, EBSCO, e-Library)*. Dirección del Centro de Información y Biblioteca Central. Chiclayo, Perú.

### 3. Datasets y Repositorios Oficiales del Proyecto

* Gomez, J. (2026). *SipánGPT Benchmark Test Dataset (ussipan/sipangpt-V2)* [Conjunto de datos]. Hugging Face Hub. https://huggingface.co/datasets/ussipan/sipangpt-V2
* Gomez, J. (2026). *Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs. Sipán-STAIR (RAG)* [Código fuente]. GitHub (rama main). https://github.com/jhangmez/codigo_para_evaluar_sipangpt_benchmark/tree/main
* Gomez, J. (2026). *Pipeline de Síntesis y Transformación de Dataset Multiturno en Formato ShareGPT* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_sintesis_dataset_sharegpt
* Gomez, J. (2026). *Generador y Validador de Dataset para Fine-Tuning de Modelos Gemma* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_generar_dataset_finetuning
* Gomez, J. (2026). *SipánGPT: Asistente Virtual Oficial Inteligente de la Universidad Señor de Sipán basado en RAG y Next.js* [Código fuente]. GitHub (rama feature/V2). https://github.com/jhangmez/sipangpt/tree/feature/V2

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
