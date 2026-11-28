# Informe Técnico: Evaluación Ciega Final *Held-Out* ($N = 25$, 3 Vías)

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Sistema RAG evaluado (congelado):** Sipán-STAIR (`tanda_10`, sin modificaciones de código, pesos ni corpus)  
> **Juez Independiente Ciego:** `gpt-6.2-astra` (Azure OpenAI Responses API; Zheng et al., 2023; Gu et al., 2026)

---

## 1. Propósito y Resolución de Validez Externa (*No Data Snooping*)

En el marco **CRISP-ML(Q)** (Studer et al., 2021), la inspección iterativa de errores sobre un conjunto de evaluación durante sucesivas rondas de calibración convierte dicho conjunto en un **Conjunto de Validación y Calibración Iterativa (*Dev/Validation Set*)**. En consecuencia:

1. El banco de **50 preguntas** (`benchmark_test_50.jsonl`, `tanda_5 → tanda_10`) se clasifica formalmente como ***Dev/Validation Set*** para Sipán-STAIR (donde la calibración arquitectónica elevó la exactitud de `38,00%` a `77,00%`), manteniéndose estrictamente ciego para la Rama A (`Gemma-4 2B FT`, `2,00%`).
2. Para medir la generalización real fuera de muestra y resolver simultáneamente la desigualdad de modelo base y el riesgo de *test-set overfitting*, se congeló Sipán-STAIR exactamente en su estado de `tanda_10` y se construyó un **Conjunto de Prueba Ciego Final (*Held-Out Blind Test Set*) de 25 preguntas 100% vírgenes** (`benchmark_heldout_25.jsonl`):
   * **Cobertura estratificada:** `5` casos por cada uno de los `5` módulos académicos (`17` monoturno + `8` multiturno normalizados con `role="system"` y Ground Truth en el turno operativo final).
   * **Cero fuga de datos (*Zero Leakage*):** Verificado mediante similitud léxica de Jaccard contra los `450` registros históricos previos (`350 train` de `ussipan/sipangpt-V2` + `50 Dev` + `50 benchmark_test_50.jsonl`), registrando un máximo global de **`0,238`** (secciones y artículos inéditos de los 13 manuales/reglamentos oficiales).
   * **Ground Truth verbatim:** Redactado directamente a partir de los 13 documentos oficiales vigentes en Markdown/PDF, sin divergencias sintéticas.
   * **Ejecución única:** Evaluado en **una sola corrida ciega** sobre las tres configuraciones experimentales simultáneamente.

---

## 2. Resultados Globales de 3 Vías (*Held-Out*, $N = 25$)

| Métrica / Dimensión | Rama A: Gemma-4 2B FT (`ai-desa`) | Control: `gemini-4-hydrogen` Sin RAG | Rama B: Sipán-STAIR RAG (congelado) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 25 | 25 | 25 | - |
| **Respuestas Correctas (`C` — 1,0 pt)** | 0 (0,0%) | 1 (4,0%) | 13 (52,0%) | **+48,0%** |
| **Respuestas Parciales (`P` — 0,5 pt)** | 1 (4,0%) | 2 (8,0%) | 8 (32,0%) | +24,0% |
| **Respuestas Incorrectas (`I` — 0,0 pt)** | 24 (96,0%) | 22 (88,0%) | 4 (16,0%) | **-72,0%** |
| **Respuestas Útiles (`C + P`)** | 1/25 (4,0%) | 3/25 (12,0%) | **21/25 (84,0%)** | +72,0% |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 24/25 (96,0%) | 11/25 (44,0%) | **4/25 (16,0%)** | **-7 casos (-63,6%)** |
| **Exactitud Monoturno (17 casos)** | 0,00% | 11,76% | 61,76% | +50,00 pp |
| **Exactitud Multiturno (8 casos)** | 6,25% | 0,00% | **81,25%** | **+81,25 pp** |
| **Exactitud Global Ponderada (%)** | **2,00%** | **8,00%** | **68,00%** | **+60,00 pp** |
| **Latencia Media por Consulta** | 12,06 s | 5,96 s | 12,63 s | +6,68 s |

---

## 3. Descomposición *Ceteris Paribus* y Generalización (*Dev* vs. *Held-Out*)

### 3.1. Descomposición en el *Held-Out* Virgen ($N = 25$)

$$\Delta_{\text{Total (Rama B vs. Rama A)}} = \Delta_{\text{Capacidad Modelo Base}} + \Delta_{\text{Aporte Causal Sipán-STAIR}}$$

* **Brecha arquitectónica total (Rama B vs. Rama A):** **`+66,00 pp`** (`68,00%` vs. `2,00%`, **`34×`** superior).
* **Efecto aislado de capacidad paramétrica del modelo base sin RAG (`gemini-4-hydrogen` Zero-Shot vs. `Gemma-4 2B FT`):** **`+6,00 pp`** (`8,00%` vs. `2,00%`).
* **Aporte causal neto aislado de Sipán-STAIR sobre exactamente el mismo modelo base (`gemini-4-hydrogen`):** **`+60,00 pp`** (`68,00%` vs. `8,00%`, **`8,5×`** mayor exactitud y **90,9%** de la brecha total).

### 3.2. Contraste de Generalización: *Dev/Validation Set* ($N = 50$) vs. *Held-Out* ($N = 25$)

| Configuración | *Dev/Validation Set* (`tanda_10` / `ablacion_zeroshot`, $N=50$) | *Held-Out Blind Test Set* ($N=25$) | Variación ($\Delta$) |
| :--- | :---: | :---: | :---: |
| **Rama A: Gemma-4 2B FT** | 2,00% | 2,00% | `0,00 pp` |
| **Control: `gemini-4-hydrogen` Sin RAG** | 11,00% | 8,00% | `-3,00 pp` |
| **Rama B: Sipán-STAIR RAG (`gemini-4-hydrogen`)** | 77,00% | **68,00%** | `-9,00 pp` *(sesgo optimista acotado)* |
| **Aporte Neto RAG (*ceteris paribus*)** | **+66,00 pp** | **+60,00 pp** | `-6,00 pp` *(alta estabilidad fuera de muestra)* |

---

## 4. Desglose por Módulo Académico y Visualizaciones (300 DPI)

| Módulo Académico (`n`) | Rama A (FT) | Control (`gemini-4-hydrogen` Sin RAG) | Rama B (RAG) | Aporte Neto RAG |
| :--- | :---: | :---: | :---: | :---: |
| **Matrícula y Registros** (5) | 10,00% | 0,00% | 80,00% | +80,00 pp |
| **Campus Virtual y Aprendizaje** (5) | 0,00% | 30,00% | 80,00% | +50,00 pp |
| **Pagos y Cobranzas** (5) | 0,00% | 0,00% | 30,00% | +30,00 pp |
| **Biblioteca Virtual** (5) | 0,00% | 10,00% | 70,00% | +60,00 pp |
| **Normativa y Trámites** (5) | 0,00% | 0,00% | 80,00% | +80,00 pp |

* **Exactitud comparada por módulo (*Held-Out*, 3 vías):**  
  ![Exactitud Comparada Held-Out](../../figures/heldout_ciego/heldout_exactitud_comparada.png)
* **Latencia media por módulo (*Held-Out*, 3 vías):**  
  ![Latencia Media Held-Out](../../figures/heldout_ciego/heldout_latencia_boxplots.png)
* **Matriz Excel caso por caso:** [`matriz_heldout_ciego.xlsx`](../../../data/results/heldout_ciego/matriz_heldout_ciego.xlsx)

---

## 5. Análisis Cualitativo Honesto de Resultados

1. **Dominio consistente en consultas vírgenes:** Sipán-STAIR RAG supera al control Zero-Shot del mismo modelo base en **`19/25` casos (`76,0%`)**, empata en **`6/25` casos (`24,0%`)** y registra **`0/25` derrotas (`0,0%`)**. En diálogos multiturno alcanza **`81,25%`** frente a `0,00%` del control Zero-Shot y `6,25%` de Gemma-4 FT.
2. **Único acierto `C` del modelo base sin RAG (`#6`, *Campus Virtual*):** Trata sobre *Votaciones en Zoom* (herramienta comercial pública presente en el preentrenamiento), mientras obtiene **`0,00%`** absoluto en *Matrícula y Registros*, *Pagos y Cobranzas* y *Normativa y Trámites*.
3. **Diagnóstico honesto de los 4 fallos `I` residuales en RAG (`#12`, `#13`, `#15` en *Pagos* y `#16` en *Biblioteca*):**
   * En *Pagos y Cobranzas*, los casos `#12` (Art. 9° creditaje), `#13` (Art. 13°/15°/17° límite de S/ 120 en efectivo y no suspensión del servicio) y `#15` (Art. 19°/20° mora del ciclo anterior) muestran una limitación estructural del pipeline congelado: el boost de tablas tarifarias (`RAG_COST_TABLE_BOOST`) y las palabras clave de pagos favorecieron fragmentos del tarifario anexo sobre el articulado jurídico del *Reglamento de Cobranza*.
   * En *Biblioteca* (`#16`), el modelo recuperó el procedimiento general de búsqueda pero omitió dos rótulos literales de columna de una captura (`C` y `Signatura`).
   * Conforme al protocolo de evaluación ciega única, **no se ajustó el sistema tras conocer estos errores**, dejándolos documentados como oportunidades de mejora futura (p. ej., desacoplar el ranking entre articulado normativo y tablas anexas).

---

## 6. Reproducibilidad Técnica

```powershell
# 1. Inferencia Rama A (Gemma-4 FT) + Rama B (Sipán-STAIR RAG congelado)
.\.venv\Scripts\python.exe main.py run --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 2.0

# 2. Inferencia Control Zero-Shot (gemini-4-hydrogen SIN RAG)
.\.venv\Scripts\python.exe main.py run-ablation --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --output-dir heldout_ciego --delay 1.5

# 3. Evaluación ciega 3-vías (gpt-6.2-astra) y reportes
.\.venv\Scripts\python.exe main.py evaluate-heldout --benchmark-file data/ground_truth/benchmark_heldout_25.jsonl --results-dir heldout_ciego --output-dir heldout_ciego
```
