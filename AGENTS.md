# AGENTS.md — Guía Maestra para Agentes de Inteligencia Artificial y Desarrolladores

> **Propósito de este archivo**: Proveer el contexto arquitectónico, metodológico, técnico y operativo completo de este repositorio para cualquier agente autónomo de IA (o desarrollador) que continúe, extienda o audite el proyecto.

---

## 1. Identidad y Contexto del Proyecto

* **Repositorio**: `codigo_para_evaluar_sipangpt_benchmark`
* **Autor / Investigador**: **Gomez, J.**
* **Contexto de Investigación**: Proyecto de Tesis de Ingeniería de Sistemas para la evaluación científica y cuantitativa de asistentes virtuales universitarios en la **Universidad Señor de Sipán (USS)**.
* **Problema Científico Central**: Comparar rigurosamente el desempeño de dos arquitecturas de Inteligencia Artificial Generativa para soporte y trámites académicos universitarios:
  1. **Modelo Generativo Fine-Tuned (Pesos Paramétricos)**: `Gemma-4` ajustado con LoRA/QLoRA (4-bit, unsloth) sobre diálogos institucionales.
  2. **Arquitectura RAG (Retrieval-Augmented Generation / Anclaje Fáctico Dinámico)**: `Sipán-STAIR` montado sobre Next.js 14, vector store institucional y reranker semántico.
* **Repositorios Relacionados del Ecosistema**:
  * Suite de Benchmark (este repo): `https://github.com/jhangmez/codigo_para_evaluar_sipangpt_benchmark/tree/main`
  * Síntesis de Dataset ShareGPT: `https://github.com/jhangmez/codigo_para_sintesis_dataset_sharegpt`
  * Generador de Dataset Fine-Tuning: `https://github.com/jhangmez/codigo_para_generar_dataset_finetuning`
  * Asistente Oficial SipánGPT (Next.js RAG): `https://github.com/jhangmez/sipangpt/tree/feature/V2`
  * Dataset Oficial en Hugging Face: `https://huggingface.co/datasets/ussipan/sipangpt-V2`

---

## 2. Principios de Diseño Obligatorios (Reglas Inquebrantables)

Si como agente vas a modificar o agregar código a este repositorio, DEBES cumplir estrictamente las siguientes directivas:

1. **Cero Tolerancia a tipos `Any` (`Strict Type Annotations`)**:
   * **Ninguna función, método, parámetro, variable o retorno puede utilizar `typing.Any`.**
   * Todo el código debe pasar `mypy src/` con 0 errores de tipado estricto.
   * Utiliza uniones tipadas (`str | float | None`), genéricos (`Sequence[T]`, `Dict[str, int]`) o modelos Pydantic específicos.
2. **Pydantic v2 Estricto**:
   * Todos los data contracts heredan de `pydantic.BaseModel` con validación v2 (`model_validate`, `model_dump`, `Field(...)`).
   * Configuración de entorno centralizada con `pydantic-settings` (`BaseSettings`, `SettingsConfigDict`).
3. **Estructura src-layout**:
   * Todo el código fuente del paquete reside exclusivamente en `src/sipangpt_eval/`.
4. **Idempotencia y Checkpointing Continuo**:
   * Cada caso procesado (tanto en inferencia como en calificación de jueces) debe ser persistido de inmediato en disco (`data/results/`).
   * Si el pipeline se interrumpe (por cortes de red, rate-limits 429 de APIs o fallos locales), la reanudación debe saltarse los casos ya procesados sin re-ejecutar llamadas redundantes ni duplicar costos.
5. **Aislamiento Absoluto de Pruebas Unitarias (`tmp_path`)**:
   * Los tests en `tests/` **NUNCA** deben sobreescribir las figuras en `reports/figures/` ni los datos en `data/results/`.
   * En `test_pipeline.py`, todos los artefactos generados deben dirigirse a `tmp_path`.
6. **Formato de Citación y Nombres de Autor**:
   * En citas APA 7 y referencias del proyecto, el autor debe citarse estrictamente como: **`Gomez, J.`** (sin tilde en la 'o' y sin el segundo apellido 'Padilla').

---

## 3. Estructura del Repositorio (`src-layout`)

```text
codigo_para_evaluar_sipangpt_benchmark/
│
├── .env.example                     # Plantilla de variables de entorno requeridas
├── pyproject.toml                   # Configuración del paquete y dependencias (mypy, pytest)
├── README.md                        # Informe metodológico, tablas y visualizaciones oficiales
├── AGENTS.md                        # Esta guía maestra para agentes y desarrolladores
├── main.py                          # CLI principal de orquestación con Typer
│
├── data/
│   ├── ground_truth/                # Bancos de pruebas oficiales (Dev 50 + Held-Out virgen 25)
│   │   ├── benchmark_test_50.jsonl
│   │   └── benchmark_heldout_25.jsonl
│   └── results/                     # Resultados persistidos y cachés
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
│       ├── tanda_7/                 # Séptima Tanda (Re-OCR tarifarios + KNN Float32Array + BM25 + RRF)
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
│       ├── tanda_10/                # Décima Tanda Vigente (77.00% RAG vs 2.00% FT | gpt-6.2-astra)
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
│   ├── figures/                     # Gráficos estadísticos en alta resolución (300 DPI)
│   │   ├── tanda_1/                 # Figuras Tanda 1 (Juez LLM y Jev)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   ├── latencia_boxplots.png
│   │   │   ├── jev_exactitud_comparada.png
│   │   │   └── jev_calidad_tecnica.png
│   │   ├── tanda_2/                 # Figuras Tanda 2 (Red optimizada, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_3/                 # Figuras Tercera Tanda (Gemini 3.8 Flash, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_4/                 # Figuras Cuarta Tanda (Histórico auditado, 5 módulos)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_5/                 # Figuras Quinta Tanda (gpt-6.2-astra, 5 módulos, coma española)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_6/                 # Figuras Sexta Tanda (Iteración diagnóstica, 5 módulos, coma española)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_7/                 # Figuras Séptima Tanda (KNN Float32Array + BM25 + RRF)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_8/                 # Figuras Octava Tanda (OCR visual + anti-recitación)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_9/                 # Figuras Novena Tanda (Filtro resoluciones + diversidad)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── tanda_10/                # Figuras Décima Tanda Vigente (gpt-6.2-astra, 5 módulos, leyenda superior)
│   │   │   ├── curva_exactitud_comparada.png
│   │   │   └── latencia_boxplots.png
│   │   ├── ablacion_zeroshot/       # Figuras de Ablación Ceteris Paribus 3-vías (feature/V1.1)
│   │   │   ├── ablacion_exactitud_comparada.png
│   │   │   └── ablacion_latencia_boxplots.png
│   │   └── heldout_ciego/           # Figuras Held-Out Ciego 3-vías (25 casos vírgenes | feature/V1.1)
│   │       ├── heldout_exactitud_comparada.png
│   │       └── heldout_latencia_boxplots.png
│   └── tables/                      # Tablas Markdown para el informe de Tesis
│       ├── tanda_1/                 # Tabla de exactitud Tanda 1
│       │   └── tabla_exactitud_50_preguntas.md
│       ├── tanda_2/                 # Tabla de exactitud Tanda 2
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
│       ├── costos_green_ai/         # Costos operativos reales VPS/API y trade-off Green AI (feature/V1.1)
│       │   └── INFORME_COSTOS_PRODUCCION_Y_GREEN_AI.md
│       ├── heldout_ciego/           # Defensa de validez externa Held-Out (N=25, 3 vías), Fuga Semántica y Meta-evaluación (feature/V1.1)
│       │   ├── tabla_heldout_ciego.md
│       │   ├── INFORME_HELDOUT_CIEGO.md
│       │   ├── INFORME_AUDITORIA_FUGA_SEMANTICA_HELDOUT.md
│       │   ├── PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md
│       │   ├── PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md
│       │   └── INFORME_METAEVALUACION_HUMANA.md
│       └── recuperacion_stair/      # Auditoría IR Recall@K, Precision@K, MRR y nDCG@8 (feature/V1.1)
│           └── INFORME_METRICAS_RECUPERACION_STAIR.md
│
├── src/
│   └── sipangpt_eval/
│       ├── config.py                # Pydantic Settings con lectura automática de .env
│       ├── schemas/                 # Data contracts con tipado estricto (0 Any)
│       │   ├── benchmark.py         # BenchmarkCase (helpers multiturno y format_for_judge), ModuleCategory, TurnType
│       │   ├── inference.py         # InferenceOutput, DocumentCitation
│       │   ├── evaluation.py        # ScoreCategory, JudgeEvaluationOutput, EvaluatedPair, BenchmarkSummaryMetrics, AblationEvaluatedCase, AblationSummaryMetrics
│       │   └── jev.py               # JevChoiceResponse, JevScoreResponse, JevEvaluationOutput, JevSummaryMetrics
│       ├── clients/                 # Conectores desacoplados para inferencia
│       │   ├── base.py              # BaseLLMClient (clase abstracta con query())
│       │   ├── gemini_zeroshot.py   # Conector Zero-Shot puro (gemini-4-hydrogen SIN RAG) para ablación
│       │   ├── local_gemma.py       # Conector HTTP/Ollama (/api/generate, /api/chat) y OpenAI con historial multiturno
│       │   └── sipan_rag.py         # Conector HTTP Next.js (/api/chat) con historial multiturno, backoff 429/503 y SSE errors
│       ├── extraction/              # Carga y partición del conjunto de prueba
│       │   └── hf_loader.py         # load_or_generate_test_benchmark(), load_local_benchmark_cases() y normalize_benchmark_case()
│       ├── core/                    # Lógica de inferencia y evaluación
│       │   ├── runner.py            # BenchmarkRunner (--allow-missing-gemma) y SingleModelRunner con checkpointing
│       │   ├── scorer.py            # BenchmarkScorer: Juez LLM Google Gemini con rubric C/P/I y contexto multiturno
│       │   ├── openai_scorer.py     # OpenAIBenchmarkScorer: Juez Independiente Ciego (2-brazos, evaluate_single_arm, evaluate_heldout)
│       │   └── jev_scorer.py        # JevScorer: Evaluador experimental TypeSafe AI Jev vía Vercel AI Gateway
│       └── reporting/               # Exportadores y graficadores
│           ├── excel_generator.py   # Generación de hojas Excel multi-pestaña con openpyxl (incluye ablación)
│           └── charts.py            # Generación de gráficos 300 DPI (2-vías y ablación 3-vías) y tablas Markdown
│
└── tests/                           # Suite de pruebas automatizadas con pytest
    ├── test_schemas.py              # Validación de modelos y data contracts
    └── test_pipeline.py             # Pruebas integrales de flujo con mocking y aislamiento de artefactos
```

---

## 4. Metodología de Evaluación Dual

El benchmark implementa un enfoque de evaluación dual riguroso:

### 4.1. Juez Principal: Reference-Guided LLM Judge (`Gemini` y Juez Independiente `OpenAI / Azure`)
* **Fundamento**: Basado en el estándar de oro de NeurIPS 2023 (*Judging LLM-as-a-Judge*, Zheng et al., UC Berkeley / LMSYS) y el marco de mitigación de sesgos de **Gu et al. (2026)** (*The Innovation*, 7(6), 101253).
* **Protocolo Cross-Provider Ciego (`openai_scorer.py`)**: Para eliminar el *self-enhancement bias* (cuando un modelo de la familia Gemini evalúa respuestas generadas por Gemini), `OpenAIBenchmarkScorer` invoca un juez de proveedor independiente (`gpt-6.2-astra` vía Azure OpenAI Responses API) en evaluación anónima/ciega de una sola pasada, mitigando sesgos de compasión (*compassion-fade*), longitud/estilo y citación aparente sin ocultar deficiencias fácticas ni penalizar citas normativas consistentes con la referencia. Note que `gpt-6.2-astra` es un modelo de razonamiento que no acepta `temperature`.
* **Rúbrica Cualitativa y Cuantitativa**:
  * **`CORRECTA` (`C` - 1.0 punto)**: La respuesta es precisa fáctica y documentalmente, cubre los puntos clave requeridos y no contiene contradicciones ni inventa procedimientos.
  * **`PARCIAL` (`P` - 0.5 puntos)**: La respuesta contiene información correcta pero omite detalles normativos esenciales, pasos clave o condicionantes institucionales.
  * **`INCORRECTA` (`I` - 0.0 puntos)**: La respuesta alucina, inventa plazos o requisitos no existentes, se desvía del tema o proporciona información errónea perjudicial para el estudiante.
* **Control de Tasa y Resiliencia**: El cliente en `scorer.py` maneja reintentos con backoff exponencial para errores `429` (Rate Limit) y `503` (Service Unavailable) de Google Gemini API, asegurando que la evaluación de 50 casos termine sin caídas.

### 4.2. Apoyo Experimental: Decisiones Tipadas Calibradas (`TypeSafe AI Jev`)
* **Fundamento**: Arquitectura *System One* (Kahneman, 2011) que evalúa mediante decisiones tipadas y probabilísticas estructuradas sin texto libre de chatbot.
* **Endpoint**: Conexión a `https://ai-gateway.vercel.sh/v1/evaluate` vía Vercel AI Gateway.
* **Salidas Calibradas**:
  1. `choice`: Clasificación categórica `['C', 'P', 'I']` con vector de probabilidades y confianza calibrada.
  2. `boolean`: Probabilidad directa de alucinación fáctica (`alucinacion_detectada` con umbral $\ge 0.50$).
  3. `score`: Calidad técnica y exhaustividad en escala continua `[0.0, 3.0]`.

---

## 5. Módulos Académicos y Cobertura del Dataset

El banco de pruebas oficial (`data/ground_truth/benchmark_test_50.jsonl`) contiene exactamente **50 casos**, balanceados en los **5 módulos académicos** oficiales de la USS:

| Módulo Académico | N° de Preguntas | Descripción Temática |
| :--- | :---: | :--- |
| **Matrícula y Registros** | 10 | Rectificaciones de matrícula, reservas, convalidaciones, actas y certificados. |
| **Campus Virtual y Aprendizaje** | 14 | Aula Virtual Moodle/Canvas, acceso a Zoom, entrega de tareas, exámenes y soporte técnico. |
| **Pagos y Cobranzas** | 12 | Pensiones, cuotas, fraccionamientos, canales de pago autorizados y conceptos de caja. |
| **Biblioteca Virtual** | 8 | Catálogo en línea, repositorios institucionales, bases de datos científicas (Scopus, EBSCO). |
| **Normativa y Trámites** | 6 | Grados y títulos, carné universitario Sunedu, reglamentos y mesa de partes virtual. |
| **Total General** | **50** | **34 preguntas monoturno y 16 diálogos multiturno (normalizados con `role="system"` y Ground Truth del turno operativo final).** |

### 5.1. Organización por Tandas de Evaluación
El repositorio conserva los datos completos de diez tandas experimentales (`tanda_1` a `tanda_10`), siendo **`tanda_10`** la evaluación oficial vigente bajo el juez independiente ciego **`gpt-6.2-astra`**:
* **Primera Tanda (`tanda_1`)**: Evaluación fundacional inicial. Incluyó tanto el Juez Principal Gemini LLM como el evaluador experimental TypeSafe AI Jev. Ejecutada en condiciones de latencia de red variable (~91.76 s media en RAG).
* **Segunda Tanda (`tanda_2`)**: Evaluación con red de alta velocidad y memoria precargada (*pre-warming*). Evaluó las 50 preguntas completas con el Juez LLM Gemini 3.5 Flash sin Jev (por indisponibilidad de API externa), demostrando una latencia real de ~7.47 s en Sipán-STAIR RAG y ratificando la ventaja fáctica (+39.00% exactitud respecto a Gemma-4).
* **Tercera Tanda (`tanda_3`)**: Evaluación avanzada integrando **`gemini-3.8-flash`** tanto en la inferencia del asistente RAG SipánGPT (con razonamiento medium y recuperación vectorial) como en el Juez LLM Reference-Guided (NeurIPS 2023), alcanzando una latencia media de ~8.43 s en RAG frente a ~11.47 s en Gemma-4 (+7.00% exactitud fáctica bajo el estándar más estricto del evaluador).
* **Cuarta Tanda (`tanda_4` — Histórico Auditado)**: Evaluación con modelo Fine-Tuned remoto en `https://ai-desa.sipangpt.com/api/generate` (50/50 reales, **5.00%**) y asistente RAG (`gemini-3.8-flash`), evaluado con `gemini-3.8-flash` (**99.00%**). La auditoría posterior reveló que solo 5/50 respuestas RAG fueron reales y 45/50 activaron el fallback del cliente por errores `503`/timeouts, motivo por el cual se desactivó el fallback silencioso y se ejecutó `tanda_5`.
* **Quinta Tanda (`tanda_5` — Baseline Cross-Provider Histórico)**: Inferencia completa **50/50 real sin truncamiento** en Sipán-STAIR RAG usando **`gemini-4-hydrogen`** (`thinking_level='low'`, media `12.09 s`, `2,068.5` chars, `4` citas/caso, `0` fallbacks) frente a las **50/50 respuestas reales** de Gemma-4 Fine-Tuned (`ai-desa.sipangpt.com`, media `13.64 s`), evaluada ciegamente por el juez independiente **`gpt-6.2-astra`** (Azure OpenAI). Resultados: Sipán-STAIR RAG alcanzó **38.00%** de exactitud global (5 C, 28 P, 17 I; 8/50 alucinaciones explícitas = `16.0%`) frente al **2.00%** de Gemma-4 Fine-Tuned (1 C, 0 P, 49 I; 46/50 alucinaciones explícitas = `92.0%`), logrando RAG **+36.00%** de ventaja fáctica (**19×**) y **11.4% menor latencia**, con `94.00%` de concordancia inter-juez en FT respecto a `tanda_4` ($\kappa = 0.3878$).
* **Sexta Tanda (`tanda_6` — Iteración Diagnóstica Multiturno + `topK=8`)**: Primera corrida tras corregir la extracción multiturno en el benchmark (`role="system"`, envío del historial previo `messages` a ambos modelos y evaluación contra el Ground Truth operativo final en `gpt-6.2-astra`), combinada en Sipán-STAIR RAG con `DEFAULT_RAG_TOP_K = 8`, filtro de boilerplate y Directriz 6 literal. Obtuvo `50/50` salidas reales: RAG **45.00%** (`11 C, 23 P, 16 I`; multiturno `62.50%`, monoturno `36.76%`, `8` citas/caso, media `11.88 s`) frente a Gemma-4 FT **2.00%** (`0 C, 2 P, 48 I`, media `11.28 s`).
* **Séptima Tanda (`tanda_7` — Re-OCR Tarifarios + KNN Exacto en RAM + BM25 + RRF)**: Re-ingesta completa anti-pereza del *Reglamento de Cobranza* junto con cache vectorial en memoria (`Float32Array` L2 KNN sobre el 100% del corpus), fusión BM25 + RRF (`Top 25 vec ∪ Top 15 léxico ∪ art.`) y expansión contigua `chunkIndex ± 1` en `sipangpt/lib/ai/rag.ts`. Bajo `gpt-6.2-astra` (reutilizando FT normalizado de `tanda_6`), RAG subió a **57.00%** (`17 C, 23 P, 10 I`; `80.0%` útiles; *Pagos* saltó de `41.67%` a `75.00%`; media `10.42 s`) frente a **2.00%** FT.
* **Octava Tanda (`tanda_8` — OCR Visual de Capturas + Rewriter Multiturno + Anti-Recitación)**: Incorporó transcripción exhaustiva de interfaces (`[Captura de pantalla - Interfaz]`), rewriter multiturno, ampliación de `maxOutputTokens` y directriz anti-recitación (resolviendo cortes `RECITATION`/`content-filter` en `#17, #30, #48`). RAG alcanzó **67.00%** (`27 C, 13 P, 10 I`; `80.0%` útiles; **100.00%** en *Normativa y Trámites* [`6/6 C`], multiturno `68.75%`, media `11.18 s`).
* **Novena Tanda (`tanda_9` — Filtro de Resoluciones, Diversidad Documental y Curación OCR)**: Penalización `RAG_APPROVAL_RESOLUTION_PENALTY = 0.22` sobre hojas de `RESOLUCIÓN DE DIRECTORIO`, refinamiento de `hasCostSignals`, `RAG_COST_TABLE_BOOST = 0.11`, tope `RAG_MAX_CHUNKS_PER_DOC = 3`, cobertura multi-plataforma y curación puntual de 4 errores OCR de interfaz (`GEEK SQUAD`, impresora inferior izquierda en `#43`, `panel central` en `#40`). RAG subió a **72.00%** (`27 C, 18 P, 5 I`; **`90.0%` útiles**, alucinaciones explícitas reducidas al **`8.0%` [`4/50`]**, multiturno `81.25%`, media `13.43 s`).
* **Décima Tanda (`tanda_10` — Vigente Oficial: Prompt Anti-Contaminación + Auditoría Ética OCR vs. PDF)**: Tras auditar píxel a píxel los 11 casos residuales contra los 4 manuales PDF nativos bajo principio de **cero fabricación** (`#23` corregido en pág. 29 por recorte inferior de imagen), reforzar en `constants/prompts.ts` la no contaminación cruzada entre manuales (`#37`, `#21`) y corregir la leyenda superior en `charts.py`, Sipán-STAIR RAG alcanzó **`77.00%`** (**`32 C, 13 P, 5 I`**, **`90.0%` útiles**, `4/50` = **`8.0%`** alucinaciones explícitas, **100.00%** *Normativa*, **79.17%** *Pagos*, **75.00%** *Campus*, **75.00%** *Matrícula*, **62.50%** *Biblioteca*, **`90.62%` multiturno [`13 C / 3 P / 0 I`]** y `70.59%` monoturno; latencia media **`12.46 s`**) frente a **`2.00%`** FT (`0 C, 2 P, 48 I`, `11.28 s`), consolidando una ventaja de **`+75.00%` (`38.5×` superior)**.

#### 5.1.1. Control de Ablación *Ceteris Paribus* (`ablacion_zeroshot` — Rama `feature/V1.1`)
Para blindar la validez interna de H2 frente a la diferencia de capacidad paramétrica entre **Rama A** (`Gemma-4 2B Q4_K_M` fine-tuned) y **Rama B** (`Sipán-STAIR RAG` sobre `gemini-4-hydrogen`), se ejecutó un control de ablación puro con **`gemini-4-hydrogen` SIN RAG (Zero-Shot)** (`thinking_level='low'`, `max_output_tokens=8192`, `0` herramientas/grounding) sobre los mismos `50` casos y bajo el mismo juez independiente ciego **`gpt-6.2-astra`**:
* **Resultados 3-vías (`data/results/ablacion_zeroshot/`)**: Rama A (`2.00%`, `48/50` alucinaciones explícitas, `11.28 s`) vs. Control Zero-Shot (`11.00%`: `1 C, 9 P, 40 I`, `30/50` = `60.0%` alucinaciones explícitas, `11.76%` monoturno, `9.38%` multiturno, `6.29 s`, `1,759.4` chars) vs. Rama B (`77.00%`, `4/50` = `8.0%` alucinaciones explícitas, `12.46 s`).
* **Descomposición matemática**: de los `+75.00 pp` totales entre Rama B y Rama A, solo **`+9.00 pp`** corresponden al salto de capacidad paramétrica del modelo base sin RAG (`11.00%` vs. `2.00%`), mientras que **`+66.00 pp`** (**`7×`** exactitud y reducción de alucinaciones explícitas en **`-86.7%`**, de `30` a `4` casos) constituyen el **aporte causal neto aislado de Sipán-STAIR** sobre exactamente el mismo modelo base.
* **Hallazgo cualitativo**: Sipán-STAIR supera al Zero-Shot en `42/50` casos (`84.0%`), empata en `6/50` y solo cae por debajo en `#22` y `#34` debido a las divergencias auditadas entre el PDF oficial y el Ground Truth sintético. El único `C` de Zero-Shot (`#14`) corresponde a un procedimiento estándar de Moodle, mientras falla sistemáticamente en tarifas, botones internos y reglamentos propios de la USS. Informe completo de defensa en `reports/tables/ablacion_zeroshot/INFORME_ABLACION_CETERIS_PARIBUS.md`.

#### 5.1.2. Evaluación Ciega Final *Held-Out* (`heldout_ciego` — $N = 25$, 3 Vías, Rama `feature/V1.1`)
Siguiendo CRISP-ML(Q) (Studer et al., 2021), el banco de `50` casos (`benchmark_test_50.jsonl`) se reclasifica como ***Dev/Validation Set*** para Sipán-STAIR (mientras permaneció estrictamente ciego para Gemma-4 FT). Con Sipán-STAIR congelado en `tanda_10`, se construyó un **Conjunto de Prueba Ciego Final (*Held-Out*) de `25` preguntas 100% vírgenes** (`benchmark_heldout_25.jsonl`: `5` por módulo, `17` monoturno + `8` multiturno, `max_jaccard = 0.238` frente a los `450` casos históricos, Ground Truth verbatim de los 13 `.md` oficiales) y se ejecutó **una sola corrida ciega en 3 vías** bajo **`gpt-6.2-astra`**:
* **Resultados 3-vías (`data/results/heldout_ciego/`)**: Rama A (`Gemma-4 2B FT` en `ai-desa.sipangpt.com`: **`2.00%`**, `0 C, 1 P, 24 I`, `24/25 = 96.0%` alucinaciones explícitas, `12.06 s`) vs. Control Zero-Shot (`gemini-4-hydrogen` SIN RAG: **`8.00%`**, `1 C, 2 P, 22 I`, `11/25 = 44.0%` alucinaciones explícitas, `5.96 s`, `1,639.7` chars) vs. Rama B (`Sipán-STAIR RAG` congelado: **`68.00%`**, `13 C, 8 P, 4 I` → **`84.0%` útiles**, `4/25 = 16.0%` alucinaciones explícitas, `61.76%` monoturno, **`81.25%` multiturno**, `12.63 s`).
* **Descomposición y generalización**: `+66.00 pp` totales (`34×`) = `+6.00 pp` capacidad base sin RAG + **`+60.00 pp` aporte causal neto aislado de Sipán-STAIR** (`8.5×`). Frente al *Dev Set* (`77.00%`), el sesgo optimista queda acotado a `-9.00 pp`, con **`19/25` victorias RAG sobre Zero-Shot (`76.0%`), `6/25` empates y `0/25` derrotas**. Informe completo en `reports/tables/heldout_ciego/INFORME_HELDOUT_CIEGO.md`.
* **Auditoría de fuga semántica (`gemini-embedding-2`, 3072 dims) y disyunción frente a *Dev***: Coseno máximo frente a *Dev* ($N = 50$) con mediana **`0.7621`** y máximo **`0.8259`** (`0` casos $\ge 0.85$); frente a los `400` diálogos históricos (`350` *Train* + `50` *Dev*) mediana **`0.8236`** y máximo **`0.8975`** (`0` casos $\ge 0.90$; los `4` casos $\ge 0.85$ ocurren solo frente a *Train* y recibieron `P` en RAG). El **`80.00%` (`20/25`)** posee capítulos/secciones padre disjuntos de *Dev* (`20.00%` en documentos inéditos en *Dev*, donde RAG obtiene **`80.00%`**; y **`75.00%`–`76.32%`** en los subconjuntos estrictamente disjuntos). Informe en `reports/tables/heldout_ciego/INFORME_AUDITORIA_FUGA_SEMANTICA_HELDOUT.md`.

#### 5.1.3. Meta-evaluación Humana vs. `gpt-6.2-astra` (*Held-Out* RAG, $N = 25$ — Punto 3.2)
Para validar la confiabilidad del juez automático directamente sobre **Sipán-STAIR RAG** con clases balanceadas (`13 C / 8 P / 4 I`) conforme a Zheng et al. (2023) y Gu et al. (2026), los dos evaluadores humanos (`tesista_1` y `tesista_2`) calificaron ciegamente las `25` salidas reales de `data/results/heldout_ciego/run_sipan_stair_rag.json` frente al *Ground Truth verbatim*. Ambos anotadores obtuvieron exactamente `20 C / 5 P / 0 I` (**`90.00%`**, coincidencia `25/25`), documentado con transparencia metodológica como **evaluación humana por consenso del equipo tesista** (dejando la incorporación de un 3.er evaluador externo como trabajo futuro):
* **Concordancia Humano vs. `gpt-6.2-astra` (`68.00%`, `13 C / 8 P / 4 I`)**: Acuerdo exacto **`15/25 (60.00%)`**, acuerdo ordinal adyacente ($\|\Delta\| \le 1$) **`24/25 (96.00%)`** (solo `#12` difiere en 2 escalones), acuerdo binario Útil (`C`/`P`) vs. Fallida (`I`) **`21/25 (84.00%)`**, Cohen's $\kappa = 0.2308$, $\kappa_{\text{lin}} = 0.3210$ y $\kappa_{\text{quad}} = 0.4248$ (*Moderado*, Landis & Koch, 1977).
* **Cero sesgo de inflación (`LLM > Humano` = `0/25`, `0.00%`)**: En **`10/10` discrepancias (`100%`)** (`#2, #3, #9, #12, #13, #14, #15, #16, #20, #22`), `gpt-6.2-astra` calificó más estricto que el consenso humano (`−22.00 pp`), demostrando que el `68.00%` (*Held-Out*) y el `77.00%` (*Dev Set*) son **cotas inferiores conservadoras**. Informe completo en `reports/tables/heldout_ciego/INFORME_METAEVALUACION_HUMANA.md`.

#### 5.1.4. Auditoría de Recuperación Sipán-STAIR (`Recall@K`, `Precision@K`, `MRR` y `nDCG@8` — Punto 4.1)
Evaluación sin costo adicional sobre las `8` citas ordenadas persistidas en `data/results/tanda_10/run_sipan_stair_rag.json` ($N = 50$, `source_doc` reconstruido `50/50` desde `dataset_consolidado.jsonl`) y `data/results/heldout_ciego/run_sipan_stair_rag.json` ($N = 25$):
* ***Dev Set* ($N = 50$)**: `Hit@1 = 80.00%`, `Hit@3 = 92.00%`, `Hit@5 = 98.00%`, **`DocRecall@8 = 100.00%` (`50/50`)**, **`MRR@8 = 0.8708`**, **`Doc-nDCG@8 = 0.9026`**, `Chunk-P@3 = 0.7133`, `Chunk-P@8 = 0.4025` (acotado por `RAG_MAX_CHUNKS_PER_DOC = 3`).
* ***Held-Out* ($N = 25$)**: `Hit@1 = 84.00%`, `Hit@3 = 96.00%`, `Hit@5 = 100.00%`, **`DocRecall@8 = 100.00%` (`25/25`)**, **`MRR@8 = 0.9033`**, **`Doc-nDCG@8 = 0.9284`**, `Chunk-P@3 = 0.7867`, `Chunk-P@8 = 0.5200`, y **`Article-Level Hit@8 = 92.86%` (`13/14`)**. Aclara que `routeQueryToToCBranches` es una heurística determinista sub-milisegundo diseñada para evitar una llamada LLM extra de enrutamiento ToC (Majri, 2026), dejando la ablación con/sin poda ToC y el desbalance de `Art. 27°` en *Pagos* para el Capítulo 7. Informe completo en `reports/tables/recuperacion_stair/INFORME_METRICAS_RECUPERACION_STAIR.md`.

#### 5.1.5. Costos Operativos Reales de Producción y *Trade-off Green AI* (Punto 4.3)
Cuantificación financiera real a partir de la factura **OVHcloud `INV_US1556418`** (**`$78.66 USD/año`** = `$6.56 USD/mes` = `$26.22 USD/ciclo` de 4 meses para VPS Essential `2 vCores / 4 GB RAM / 40 GB SSD`) y tarifas oficiales *Paid Tier* (`gemini-4-hydrogen` `$1.50/$7.50`, `gemini-3.1-flash-lite` `$0.25/$1.50`, `gemini-embedding-2` `$0.20` por `1M` tokens; ingesta única de `~150 201` tokens = `$0.03 USD`):
* **Costo variable por consulta**: `$0.01495 – $0.01922 USD` (`$22.42 – $28.83 USD` por `1500` consultas/ciclo).
* **Costo Total de Propiedad (TCO)**: **`$48.64 – $55.05 USD/ciclo`** (`$0.032 – $0.037 USD` por consulta) y **`$130.98 – $145.94 USD/año`** (`$10.92 – $12.16 USD/mes` para `3500` consultas/año).
* **Síntesis *Green AI***: explica por qué se descartó el despliegue puramente paramétrico Edge (`~37.8 Wh`, `2.00%` exactitud) en favor de seguridad normativa con *Green Software* ligero y propone `Gemma-4 local + Sipán-STAIR RAG` como trabajo futuro (Schwartz et al., 2020). Informe completo en `reports/tables/costos_green_ai/INFORME_COSTOS_PRODUCCION_Y_GREEN_AI.md`.

### 5.2. Registro Histórico de Dificultades Encontradas, Soluciones y Auditoría Ética de Datos

Para cualquier agente futuro que mantenga o extienda el benchmark, quedan documentadas las **9 dificultades resueltas** y las conclusiones de **auditoría de datos (`tanda_4 → tanda_10`)**:
1. **Errores `503`/timeouts con fallback silencioso (`tanda_4`)**: `sipan_rag.py` enmascaraba fallos con texto local; se eliminó el fallback, se añadió parsing explícito de errores SSE, backoff exponencial `429/503` y cambio de generación a `gemini-4-hydrogen`.
2. **Sesgo de auto-preferencia (*self-enhancement bias*)**: se incorporó `OpenAIBenchmarkScorer` (`gpt-6.2-astra` vía Azure OpenAI Responses API, ciego en una pasada sin `temperature`).
3. **Contaminación ShareGPT en multiturno (`tanda_5 → tanda_6`)**: mensajes `system` mal etiquetados y pérdida de historial; corregido en `BenchmarkCase` + `hf_loader.py` (`role="system"`, `get_inference_messages()`, `format_for_judge()`).
4. **OCR perezoso (*laziness*) y pre-filtrado ciego en SQL (`tanda_6 → tanda_7`)**: el OCR abreviaba tarifarios y Prisma truncaba `take: 40/30/25` antes del coseno; corregido en `sipangpt` con guardrail anti-pereza y búsqueda exacta en RAM (`Float32Array` + BM25 + RRF + `chunkIndex ± 1`).
5. **Truncamiento `maxOutputTokens: 2048` (`tanda_7`) y filtro `RECITATION` (`tanda_8`)**: resuelto subiendo `maxOutputTokens` e instruyendo parafraseo de prosa normativa conservando literalidad de UI/montos/artículos.
6. **Artefactos de captura (`GEEK SQUAD`), ruido de resoluciones y sesgo espacial (`tanda_8 → tanda_9`)**: limpiado `GEEK SQUAD` de demo de pasarela, penalizadas hojas `RESOLUCIÓN DE DIRECTORIO`, ajustada ubicación de impresora/panel y forzada diversidad documental (`RAG_MAX_CHUNKS_PER_DOC = 3`).
7. **Contaminación entre trámites (`#37`: `48 h` de Procesos en Línea en reembolso Art. 24°) y salto de clic inicial (`#21`)**: resuelto con reglas explícitas de aislamiento entre documentos y continuidad desde pantalla actual en `constants/prompts.ts`.
8. **Caída de `ai-desa.sipangpt.com` (`HTTP 530` Cloudflare)**: desde `tanda_7` se reutilizan de forma auditable las `50/50` salidas reales normalizadas de Gemma-4 FT (`tanda_6`) y sus `50` veredictos bajo `gpt-6.2-astra` (`2.00%`, `11.28 s`).
9. **Solapamiento de leyenda automática (`loc="best"`) sobre `75,0%` (`tanda_10`)**: corregido en `src/sipangpt_eval/reporting/charts.py` mediante `_place_top_legend` (leyenda horizontal superior centrada + `bbox_inches="tight"`, manteniendo `0 typing.Any`).

> [!NOTE]
> **Hallazgo clave de la Auditoría Ética OCR vs. PDF Original (Principio de Cero Fabricación):**
> Al contrastar píxel a píxel los 11 puntos residuales en `sipangpt` contra los PDFs nativos: solo **1** correspondió a un error objetivo OCR corregible (**`#23`**, pág. 29 *Aula Virtual – Docente*, donde la imagen real imprime `1.5` en Nivel 1 y recorta los Niveles 2 y 3 en su borde inferior), **4** casos ya tenían el dato completo en otros fragmentos/secciones (`#3`, `#10/#27/#28`, `#15`, `#42`) y **7** puntos reflejaron **divergencias verificadas entre el Ground Truth sintético (`ussipan/sipangpt-V2`) y el PDF oficial vigente** (`#1, #9, #16, #22, #23, #34, #44`) —que **NO se alteraron éticamente**—. Como resultado, **`4` de los `5` fallos `I` finales de `tanda_10` (`#9`, `#22`, `#23`, `#34`)** se deben a obediencia fiel al PDF oficial frente a dicho Ground Truth sintético, y solo `#3` (`alucinacion_detectada: False`) a omisión procedimental real.

> [!IMPORTANT]
> Todos los gráficos comparativos (`curva_exactitud_comparada.png`, `latencia_boxplots.png`, `jev_exactitud_comparada.png`, `jev_calidad_tecnica.png`) DEBEN mostrar sin excepción los **5 módulos académicos**.
> En el caso de Jev o de módulos con exactitud cero, si un modelo obtiene `0.0%` en alguna categoría, la barra debe figurar con su etiqueta numérica `0.0%` para constatar que el módulo fue evaluado.

---

## 6. Variables de Entorno Requeridas (`.env`)

```env
# Endpoints de Inferencia
GEMMA_API_URL=https://ai-desa.sipangpt.com/api/generate
GEMMA_MODEL_NAME=sipangpt

SIPAN_RAG_API_URL=http://localhost:3000/api/chat
SIPAN_RAG_API_KEY="sipangpt-local-perf-key"
SIPAN_RAG_MODEL_CODE="gemini-4-hydrogen"
SIPAN_RAG_THINKING_LEVEL="low"

# Control de Ablación Zero-Shot (Opcional, modelo base SIN RAG)
GEMINI_ZEROSHOT_MODEL_NAME="gemini-4-hydrogen"
GEMINI_ZEROSHOT_THINKING_LEVEL="low"
GEMINI_ZEROSHOT_MAX_OUTPUT_TOKENS=8192

# Hugging Face Hub
HF_DATASET_NAME=ussipan/sipangpt-V2

# Juez Principal: Gemini
GEMINI_API_KEY="tu_gemini_api_key_aqui"
JUDGE_MODEL_NAME=gemini-3.8-flash

# Juez Independiente Cross-Provider: OpenAI / Azure OpenAI Responses API
JUDGE_PROVIDER="openai"
OPENAI_JUDGE_BASE_URL="https://tu-recurso.services.ai.azure.com/openai/v1"
OPENAI_JUDGE_API_KEY="tu_azure_openai_api_key_aqui"
OPENAI_JUDGE_MODEL_NAME="gpt-6.2-astra"

# Evaluador Experimental: TypeSafe AI Jev
VERCEL_AI_GATEWAY_KEY="vck_..."
VERCEL_AI_GATEWAY_URL="https://ai-gateway.vercel.sh/v1/evaluate"
```

---

## 7. Comandos CLI (`main.py`) y Flujo de Trabajo

Para ejecutar cualquiera de las etapas del benchmark, activar el entorno virtual y usar `main.py`:

```bash
source .venv/bin/activate

# 1. Extraer el banco de 50 preguntas oficial
python main.py extract

# 2. Ejecutar inferencia en ambos modelos (aprovecha checkpoints en disco y soporta --output-dir / --refresh-multiturno)
python main.py run --output-dir tanda_10 --delay 2.5

# 2b. Ejecutar inferencia únicamente en RAG (con prueba rápida --limit 3 --no-save o --refresh-multiturno)
python main.py run --only-rag --fresh-rag --output-dir tanda_10 --delay 2.5

# 3. Evaluar con Gemini (Juez LLM)
python main.py evaluate

# 4. Evaluar de forma ciega e independiente con OpenAI / Azure OpenAI (sin re-inferencia)
python main.py evaluate-openai --source-dir tanda_10 --output-dir tanda_10

# 5. Generar reportes Markdown, Excel y gráficos 300 DPI (soporta subdirectorio opcional)
python main.py report --output-dir tanda_10

# 6. [Opcional] Ejecutar evaluación con TypeSafe AI Jev
python main.py evaluate-jev

# 6b. Control de Ablación Zero-Shot (mismo modelo base SIN RAG + contraste 3-vías contra tanda_10)
python main.py run-ablation --output-dir ablacion_zeroshot --delay 1.5
python main.py evaluate-ablation --ablation-dir ablacion_zeroshot --baseline-dir tanda_10 --output-dir ablacion_zeroshot

# 6c. Evaluación Ciega Final Held-Out (25 casos vírgenes en 3 vías o 2 vías con --only-rag --allow-missing-gemma)
python main.py run --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 2.0
python main.py run-ablation --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 1.5
python main.py evaluate-heldout --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --results-dir heldout_ciego --output-dir heldout_ciego

# 7. Pipeline completo
python main.py all
```

---

## 8. Guía para Pruebas y Tipado Estricto

Antes de enviar cualquier commit o push a la rama `main`:

```bash
# 1. Verificación estricta de tipos (0 Any)
source .venv/bin/activate
mypy src/
# Salida requerida: "Success: no issues found in 22 source files"

# 2. Suite de pruebas unitarias e integración
pytest -v
# Salida requerida: "13 passed in ..."
```

> [!CAUTION]
> Si agregas nuevas pruebas que llamen a `generate_all_reports_and_charts` o funciones de `charts.py`, asegúrate de pasar rutas de salida basadas en `tmp_path` (por ejemplo `accuracy_path=tmp_path / "acc.png"`). Si dejas los valores por defecto, sobreescribirás los gráficos oficiales de 300 DPI con datos incompletos del test.

---

## 9. Fuentes de Información y Referencias Bibliográficas Oficiales (Normas APA 7ma Edición)

Cualquier agente o investigador que cite, extienda o documente este proyecto DEBE conocer y respetar la siguiente taxonomía de fuentes oficiales:

### 9.1. Literatura Científica y Metodología de Evaluación
* **Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023)**. *QLoRA: Efficient finetuning of quantized LLMs*. Advances in Neural Information Processing Systems (NeurIPS 2023), 36, 10088–10115. https://doi.org/10.48550/arXiv.2305.14314
  > *Rol en el proyecto*: Base metodológica para la cuantización y ajuste eficiente en 4-bit de Gemma-4 mediante adaptadores LoRA.
* **Gemma Team, Mesnard, T., Hardin, C., Dadashi, R., Bhupatiraju, S., Pathak, S., Sifre, L., Rivière, M., Kale, M. S., Love, J., Tafti, P., Léonard, L., & Google DeepMind. (2024)**. *Gemma: Open models based on Gemini research and technology*. arXiv preprint arXiv:2403.08295. https://doi.org/10.48550/arXiv.2403.08295
  > *Rol en el proyecto*: Arquitectura base del modelo open-weights seleccionado para el fine-tuning institucional.
* **Gu, J., Jiang, X., Shi, Z., Tan, H., Zhai, X., Xu, C., Li, W., Shen, Y., Ma, S., Liu, H., Wang, S., Zhang, K., Lin, Z., Zhang, B., Ni, L., Gao, W., Wang, Y., & Guo, J. (2026)**. *A survey on LLM-as-a-judge*. The Innovation, 7(6), 101253. https://doi.org/10.1016/j.xinn.2025.101253
  > *Rol en el proyecto*: Marco metodológico para mitigación de sesgos en jueces LLM (auto-preferencia, compasión, longitud/estilo y citación aparente) que justifica la evaluación ciega entre proveedores con `gpt-6.2-astra`.
* **Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., & Chen, W. (2021)**. *LoRA: Low-rank adaptation of large language models*. arXiv preprint arXiv:2106.09685. https://doi.org/10.48550/arXiv.2106.09685
  > *Rol en el proyecto*: Fundamento matemático de adaptación de bajo rango sobre las matrices de atención del transformer.
* **Kahneman, D. (2011)**. *Thinking, fast and slow*. Farrar, Straus and Giroux.
  > *Rol en el proyecto*: Fundamento cognitivo para justificar la integración experimental de TypeSafe AI Jev (System One: decisiones calibradas rápidas y tipadas) como complemento al Juez LLM generativo (System Two: razonamiento paso a paso).
* **Landis, J. R., & Koch, G. G. (1977)**. *The measurement of observer agreement for categorical data*. Biometrics, 33(1), 159–174. https://doi.org/10.2307/2529310
  > *Rol en el proyecto*: Escala de interpretación de concordancia para el coeficiente Kappa de Cohen ponderado y no ponderado en la meta-evaluación humana vs. `gpt-6.2-astra`.
* **Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020)**. *Retrieval-augmented generation for knowledge-intensive NLP tasks*. Advances in Neural Information Processing Systems (NeurIPS 2020), 33, 9459–9474. https://doi.org/10.48550/arXiv.2005.11401
  > *Rol en el proyecto*: Principio fundacional de la arquitectura Sipán-STAIR (RAG) para eliminar alucinaciones mediante grounding fáctico.
* **Schwartz, R., Dodge, J., Smith, N. A., & Etzioni, O. (2020)**. *Green AI*. Communications of the ACM, 63(12), 54–63. https://doi.org/10.1145/3381831
  > *Rol en el proyecto*: Marco conceptual para el balance energético-económico entre inferencia Edge paramétrica y modelos ligeros en nube.
* **Studer, S., Bui, T. B., Drescher, C., Hanuschkin, A., Ludwig, L., Peters, S., & Müller, K.-R. (2021)**. *Towards CRISP-ML(Q): A machine learning process model with quality assurance methodology*. Machine Learning and Knowledge Extraction, 3(2), 392–413. https://doi.org/10.3390/make3020020
  > *Rol en el proyecto*: Marco metodológico para separar el Dev/Validation Set (`benchmark_test_50.jsonl`) del conjunto ciego final Held-Out (`benchmark_heldout_25.jsonl`) sin fuga de datos.
* **Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023)**. *Judging LLM-as-a-judge with MT-Bench and Chatbot Arena*. Advances in Neural Information Processing Systems (NeurIPS 2023), 36, 46595–46623. https://doi.org/10.48550/arXiv.2306.05685
  > *Rol en el proyecto*: Estándar de oro de evaluación guiada por referencia (*Reference-Guided LLM-as-a-Judge*) adoptado para el juez automatizado con rúbrica C/P/I.

### 9.2. Normativas Institucionales de la Universidad Señor de Sipán (USS)
Estas normativas constituyen el **Ground Truth** indiscutible del benchmark para la calificación de respuestas fácticas:
* **Universidad Señor de Sipán. (2022)**. *Reglamento de Grados y Títulos de la Universidad Señor de Sipán*. Vicerrectorado de Investigación, Dirección de Grados y Títulos. Chiclayo, Perú.
* **Universidad Señor de Sipán. (2023)**. *Manual de Usuario de la Plataforma Aula Virtual y Campus Virtual USS*. Dirección de Tecnologías de Información y Comunicaciones (DTI). Chiclayo, Perú.
* **Universidad Señor de Sipán. (2023)**. *Reglamento de Cobranzas y Derechos Académicos*. Dirección General de Administración y Finanzas. Chiclayo, Perú.
* **Universidad Señor de Sipán. (2023)**. *Reglamento General de Matrícula y Registros Académicos*. Vicerrectorado Académico, Dirección de Registros Académicos. Chiclayo, Perú.
* **Universidad Señor de Sipán. (2023)**. *Tarifario Oficial de Tasas y Servicios Administrativos de Pregrado y Posgrado*. Chiclayo, Perú.
* **Universidad Señor de Sipán. (2024)**. *Guía de Acceso al Sistema de Catálogo en Línea y Recursos Bibliográficos Digitales (Scopus, EBSCO, e-Library)*. Dirección del Centro de Información y Biblioteca Central. Chiclayo, Perú.

### 9.3. Datasets y Repositorios Oficiales del Ecosistema SipánGPT
Todos los artefactos de software y conjuntos de datos del proyecto están autorizados por **Gomez, J.**:
* **Gomez, J. (2026)**. *SipánGPT Benchmark Test Dataset (ussipan/sipangpt-V2)* [Conjunto de datos]. Hugging Face Hub. https://huggingface.co/datasets/ussipan/sipangpt-V2
* **Gomez, J. (2026)**. *Suite de Evaluación Comparativa de Rigor Científico: Gemma-4 Fine-Tuned vs. Sipán-STAIR (RAG)* [Código fuente]. GitHub (rama main). https://github.com/jhangmez/codigo_para_evaluar_sipangpt_benchmark/tree/main
* **Gomez, J. (2026)**. *Pipeline de Síntesis y Transformación de Dataset Multiturno en Formato ShareGPT* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_sintesis_dataset_sharegpt
* **Gomez, J. (2026)**. *Generador y Validador de Dataset para Fine-Tuning de Modelos Gemma* [Código fuente]. GitHub. https://github.com/jhangmez/codigo_para_generar_dataset_finetuning
* **Gomez, J. (2026)**. *SipánGPT: Asistente Virtual Oficial Inteligente de la Universidad Señor de Sipán basado en RAG y Next.js* [Código fuente]. GitHub (rama feature/V2). https://github.com/jhangmez/sipangpt/tree/feature/V2

### 9.4. Tecnologías, APIs y Frameworks
* **Google AI. (2024)**. *Gemini API: Structured outputs and developer guide*. Google DeepMind. https://ai.google.dev/
* **TypeSafe AI. (2024)**. *Jev: The first System One decision model for typed software evaluations*. TypeSafe AI Inc. https://jevtypesafeai.com/
* **Unsloth AI. (2024)**. *Unsloth: Fast and memory-efficient LLM fine-tuning with 4-bit LoRA and GGUF export*. https://github.com/unslothai/unsloth
* **Vercel. (2024)**. *Vercel AI SDK & AI Gateway: Unified specification for model inference and evaluation routing*. Vercel Inc. https://ai-gateway.vercel.sh/

---

## 10. Directivas Cruciales para Agentes Autónomos

1. **Autoría**: Citar siempre al autor del proyecto como **`Gomez, J.`** (sin tildes en 'o' y sin segundo apellido).
2. **Ramas oficiales**: Enlazar siempre `codigo_para_evaluar_sipangpt_benchmark` a `tree/main` y `sipangpt` a `tree/feature/V2`.
3. **Integridad de datos persistidos**: Nunca borrar archivos en `data/results/` a menos que el usuario solicite explícitamente recalcular todo desde cero.
4. **Gráficos y Visualizaciones**: Conservar siempre los 5 módulos en los gráficos estadísticos y tablas.
5. **No Alucinaciones en el Código**: Toda dependencia debe estar registrada en `pyproject.toml`.

---

## 11. Pie de Página y Firma Oficial del Proyecto

En el archivo `README.md`, el documento finaliza obligatoriamente con la firma institucional:

```html
---

## SipánGPT

<div style="display: flex; align-items: center; height: fit-content;">
  <img src="https://avatars.githubusercontent.com/u/60937214?v=4" width="40" style="margin-right: 10px;"/>
  <span>Hecho con ❤️ por Jhan Gómez P.</span>
</div>
```
