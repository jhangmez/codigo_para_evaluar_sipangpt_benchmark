# Informe Técnico de Ablación *Ceteris Paribus* (Defensa de Validez Interna H2)

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Línea base oficial contrastada:** `data/results/tanda_10/`  
> **Juez Independiente Ciego:** `gpt-6.2-astra` (Azure OpenAI Responses API; Zheng et al., 2023; Gu et al., 2026)

---

## 1. Propósito Metodológico y Defensa de Validez Interna

En la evaluación principal del sistema (`tanda_10`), la comparación integral de arquitecturas confronta:
* **Rama A (Edge Paramétrico Compacto):** `Gemma-4 2B` cuantizado (`Q4_K_M`) ajustado mediante LoRA/QLoRA.
* **Rama B (Arquitectura Híbrida RAG Productiva):** `Sipán-STAIR` (`Float32Array` KNN + BM25 + RRF + expansión contigua + prompts institucionales) sobre `gemini-4-hydrogen`.

Debido a que entre Rama A y Rama B cambian simultáneamente el paradigma (*Fine-Tuning* paramétrico vs. *RAG*) y la escala/capacidad del modelo generador subyacente, una revisión técnica podría objetar que la ventaja de **+75,00 puntos porcentuales (pp)** (`77,00%` vs. `2,00%`) no es atribuible de forma pura al mecanismo de recuperación sin un control sobre el mismo modelo base.

Para resolver esta amenaza a la validez interna (*ceteris paribus*) sin reentrenar arquitecturas adicionales, se ejecutó un **experimento de ablación de control Zero-Shot**: exactamente el mismo modelo generador de la Rama B (**`gemini-4-hydrogen`**, `thinking_level='low'`, mismo rol institucional de SipánGPT), pero **desprovisto del motor de recuperación Sipán-STAIR y sin acceso a los 13 manuales/reglamentos internos de la USS**.

---

## 2. Diseño Experimental Controlado

| Parámetro Experimental | Rama A (`tanda_10`) | Control Zero-Shot (`ablacion_zeroshot`) | Rama B (`tanda_10`) |
| :--- | :--- | :--- | :--- |
| **Modelo Generador Base** | `Gemma-4 2B` (`Q4_K_M`, LoRA) | `gemini-4-hydrogen` | `gemini-4-hydrogen` |
| **Nivel de Razonamiento** | N/A | `low` (`max_output_tokens=8192`) | `low` |
| **Mecanismo de Conocimiento** | Pesos paramétricos (Fine-Tuning) | **Ninguno (Zero-Shot puro, sin RAG)** | **Sipán-STAIR RAG** (KNN + BM25 + RRF) |
| **Historial Multiturno** | Completo (`system` + turnos previos) | Completo (`system` + turnos previos) | Completo (`system` + turnos previos) |
| **Cobertura del Banco** | 50 casos (34 mono / 16 multi) | 50 casos (34 mono / 16 multi) | 50 casos (34 mono / 16 multi) |
| **Juez Evaluador** | `gpt-6.2-astra` (ciego, 1 pasada) | `gpt-6.2-astra` (ciego, 1 pasada) | `gpt-6.2-astra` (ciego, 1 pasada) |

---

## 3. Resultados Cuantitativos (Comparativa de 3 Vías)

### 3.1. Matriz Comparativa Global

| Métrica / Dimensión | Rama A: Gemma-4 2B FT | Control: `gemini-4-hydrogen` Sin RAG | Rama B: Sipán-STAIR RAG (`gemini-4-hydrogen`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 50 | 50 | 50 | - |
| **Respuestas Correctas (`C` — 1,0 pt)** | 0 (0,0%) | 1 (2,0%) | 32 (64,0%) | **+62,0%** |
| **Respuestas Parciales (`P` — 0,5 pt)** | 2 (4,0%) | 9 (18,0%) | 13 (26,0%) | +8,0% |
| **Respuestas Incorrectas (`I` — 0,0 pt)** | 48 (96,0%) | 40 (80,0%) | 5 (10,0%) | **-70,0%** |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 48/50 (96,0%) | 30/50 (60,0%) | 4/50 (8,0%) | **-26 casos (-86,7%)** |
| **Exactitud Monoturno (34 casos)** | 1,47% | 11,76% | 70,59% | +58,82 pp |
| **Exactitud Multiturno (16 casos)** | 3,12% | 9,38% | 90,62% | **+81,25 pp** |
| **Exactitud Global Ponderada (%)** | **2,00%** | **11,00%** | **77,00%** | **+66,00 pp** |
| **Latencia Media por Consulta** | 11,28 s | 6,29 s | 12,46 s | +6,16 s |

### 3.2. Descomposición Matemática de la Brecha (*Ceteris Paribus*)

$$\Delta_{\text{Total (Rama B vs. Rama A)}} = \Delta_{\text{Capacidad Modelo Base}} + \Delta_{\text{Aporte Causal Sipán-STAIR}}$$

* **Brecha arquitectónica total (Rama B vs. Rama A):** **`+75,00 pp`** (`77,00%` vs. `2,00%`).
* **Efecto aislado de capacidad paramétrica del modelo base sin RAG (`gemini-4-hydrogen` Zero-Shot vs. `Gemma-4 2B FT`):** **`+9,00 pp`** (`11,00%` vs. `2,00%`).
* **Aporte causal neto aislado de Sipán-STAIR sobre exactamente el mismo modelo base (`gemini-4-hydrogen` + RAG vs. `gemini-4-hydrogen` Sin RAG):** **`+66,00 pp`** (`77,00%` vs. `11,00%`), equivalente a **7×** mayor exactitud global y al **88,0%** de la ganancia total observada entre ambas arquitecturas.

### 3.3. Desempeño por Módulo Académico

| Módulo Académico (`n`) | Rama A (FT) | Control (`gemini-4-hydrogen` Sin RAG) | Rama B (RAG) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Matrícula y Registros** (10) | 5,00% | 10,00% | 75,00% | +65,00 pp |
| **Campus Virtual y Aprendizaje** (14) | 0,00% | 14,29% | 75,00% | +60,71 pp |
| **Pagos y Cobranzas** (12) | 4,17% | 8,33% | 79,17% | +70,83 pp |
| **Biblioteca Virtual** (8) | 0,00% | 6,25% | 62,50% | +56,25 pp |
| **Normativa y Trámites** (6) | 0,00% | 16,67% | 100,00% | **+83,33 pp** |

---

## 4. Visualizaciones Estadísticas (300 DPI) y Matriz Detallada

* **Exactitud comparada por módulo (3 vías):**  
  ![Exactitud Comparada 3 Vías](../../figures/ablacion_zeroshot/ablacion_exactitud_comparada.png)
* **Latencia media por módulo (3 vías):**  
  ![Latencia Media 3 Vías](../../figures/ablacion_zeroshot/ablacion_latencia_boxplots.png)
* **Matriz Excel caso por caso (50 casos + resumen *ceteris paribus*):** [`matriz_ablacion_zeroshot.xlsx`](../../../data/results/ablacion_zeroshot/matriz_ablacion_zeroshot.xlsx)

---

## 5. Análisis Cualitativo de Casos Clave

En la comparación pareada directa sobre los 50 casos bajo `gpt-6.2-astra`:
* **Sipán-STAIR RAG supera al control Zero-Shot en `42/50` casos (`84,0%`)**, empata en `6/50` casos (`12,0%`) y solo queda por debajo en `2/50` casos (`#22` y `#34`).
* **Único acierto `C` del modelo base sin RAG (`#14`, *Campus Virtual*):** trata sobre cambiar el nombre de un archivo y configurar *Forzar descarga* en Moodle, un flujo estándar ampliamente presente en el preentrenamiento público del modelo.
* **Fallas sistemáticas en conocimiento privado USS (`#1`, `#4`, `#7`, entre otros):** sin acceso a los 13 manuales institucionales, `gemini-4-hydrogen` improvisa flujos plausibles pero incompatibles con la realidad operativa de la universidad —por ejemplo, en `#4` omite la tarifa fija de `S/ 100` de segunda matrícula presencial y sugiere que depende de la escuela o escala de pensiones (`I`, `alucinacion_detectada=True`), en `#1` falla los botones y pasos oficiales de Yape/Plin (`I`, `alucinacion_detectada=True`), y en `#7` omite requisitos específicos del Reglamento de Grados y Títulos USS (`I`, `alucinacion_detectada=True`)—.
* **Casos `#22` y `#34` (`P` en Zero-Shot vs. `I` en RAG):** ambos casos fueron previamente documentados en la auditoría ética OCR vs. PDF nativo (`tanda_10`) como divergencias entre el Ground Truth sintético y el PDF institucional vigente, donde Sipán-STAIR obedeció literalmente el texto del documento oficial en lugar de alucinar el resumen sintético heredado.

---

## 6. Lineamientos Documentales Recomendados para el Documento de Tesis

1. **Precisión metodológica (Secciones 3.1, 4.5.2 y Discusión):** declarar explícitamente que la comparación principal entre Rama A (`Gemma-4 2B Q4_K_M`) y Rama B (`Sipán-STAIR` sobre `gemini-4-hydrogen`) constituye una **evaluación a nivel de arquitectura integral (*end-to-end system comparison*: borde paramétrico compacto vs. RAG híbrido productivo)**.
2. **Incorporación del control de ablación:** reportar la descomposición *ceteris paribus* (`+75,00 pp` totales = `+9,00 pp` capacidad del modelo base + `+66,00 pp` aporte causal neto de Sipán-STAIR sobre `gemini-4-hydrogen`) como evidencia empírica de que la ganancia en exactitud fáctica (`11,00% -> 77,00%`) y la caída de alucinaciones (`60,0% -> 8,0%`) provienen del mecanismo de anclaje documental y no meramente del cambio de modelo base.
3. **Limitaciones y trabajos futuros:** declarar explícitamente como trabajo futuro la evaluación cruzada de `Gemma-4-E2B-it` acoplado al contexto recuperado por Sipán-STAIR para completar el diseño factorial $2 \times 2$.

---

## 7. Reproducibilidad Técnica

```powershell
# 1. Inferencia Zero-Shot pura (gemini-4-hydrogen SIN RAG)
.\.venv\Scripts\python.exe main.py run-ablation --output-dir ablacion_zeroshot --delay 1.5

# 2. Evaluación ciega con gpt-6.2-astra y contraste 3-vías frente a tanda_10
.\.venv\Scripts\python.exe main.py evaluate-ablation --ablation-dir ablacion_zeroshot --baseline-dir tanda_10 --output-dir ablacion_zeroshot
```
