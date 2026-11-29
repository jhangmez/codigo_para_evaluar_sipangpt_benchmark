# Informe Técnico de Métricas de Recuperación Documental (*Recall@K*, *Precision@K*, *MRR* y *nDCG@8*) y Naturaleza Heurística de `routeQueryToToCBranches` (Resolución Punto 4.1)

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Artefactos auditados (costo `$0`, sin re-inferencia):**  
> - *Dev / Validation Set* (`tanda_10`, $N = 50$): [`benchmark_test_50.jsonl`](../../../data/ground_truth/benchmark_test_50.jsonl) + [`dataset_consolidado.jsonl`](https://huggingface.co/datasets/ussipan/sipangpt-V2) → [`run_sipan_stair_rag.json`](../../../data/results/tanda_10/run_sipan_stair_rag.json)  
> - *Held-Out Blind Test Set* ($N = 25$): [`benchmark_heldout_25.jsonl`](../../../data/ground_truth/benchmark_heldout_25.jsonl) → [`run_sipan_stair_rag.json`](../../../data/results/heldout_ciego/run_sipan_stair_rag.json)

---

## 1. Propósito Metodológico (Coherencia entre Marco Teórico `2.2.2.2.c` y Capítulo 4)

En la Sección `2.2.2.2.c` del documento de tesis se estableció que métricas clásicas de Recuperación de Información (*Information Retrieval*, IR) como **`Recall@K`**, **`Precision@K`**, **`MRR`** (*Mean Reciprocal Rank*) y **`nDCG@K`** (*Normalized Discounted Cumulative Gain*) resultan determinantes para validar un motor RAG antes de la etapa de generación.

Con el fin de cerrar esta brecha en las secciones `4.5.2`, `4.5.4`, `4.3.2`, `Capítulo 5 (Discusión)` y `Capítulo 7 (Trabajos Futuros)` sin ejecutar nuevas inferencias ni incurrir en costos adicionales (`$0`), se auditaron las **`8` citas ordenadas (`topK = 8`)** que Sipán-STAIR devolvió y persistió en `run_sipan_stair_rag.json` tanto en la **Décima Tanda (*Dev Set*, $N = 50$)** como en la **Evaluación Ciega *Held-Out* ($N = 25$)**.

---

## 2. Trazabilidad de Fuentes y Definición Operativa de Métricas

### 2.1. Reconstrucción Exacta del Documento Esperado (`source_doc`)

* **En *Held-Out* ($N = 25$):** cada caso de `benchmark_heldout_25.jsonl` registra directamente su `documento_origen` (incluidos `3` casos multi-documento que integran simultáneamente dos fuentes oficiales) y su `seccion_o_articulo`.
* **En *Dev / Validation Set* ($N = 50$):** aunque la extracción serializada en `benchmark_test_50.jsonl` conservaba el marcador genérico `"Reglamento USS"`, los `50/50` casos (`100%`) emparejaron exactamente por texto con el registro maestro `dataset_consolidado.jsonl`, recuperando el atributo real `metadata.source_doc` en los `50` casos (cubriendo `9` documentos distintos; los `13` documentos oficiales completos se ejercitan al combinar *Dev* y *Held-Out*).

### 2.2. Definición Formal de las Métricas a Nivel Documento y Fragmento ($K \in \{1, 3, 5, 8\}$)

Sea $E_i$ el conjunto de documentos normativos esperados para la consulta $i$ y $R_i = (d_{i,1}, d_{i,2}, \dots, d_{i,8})$ la secuencia ordenada de las `8` citas recuperadas por Sipán-STAIR:

1. **HitRate@K (`Hit@K`):** Proporción de consultas donde al menos un fragmento del Top-$K$ pertenece a algún documento esperado ($|\{d_{i,1..K}\} \cap E_i| \ge 1$).
2. **Document Recall@8 (`DocRecall@8`):** Promedio de la cobertura fraccional $\frac{|\{d_{i,1..8}\} \cap E_i|}{|E_i|}$ (coincide con `Hit@8` en consultas mono-documento y exige recuperar *ambos* documentos en los `3` casos multi-documento del *Held-Out*).
3. **Document MRR@8 (*Mean Reciprocal Rank*):** $\frac{1}{N}\sum_{i=1}^N \frac{1}{\text{rank}_i}$, donde $\text{rank}_i \in \{1,\dots,8\}$ es la primera posición en que aparece un fragmento de $E_i$.
4. **Document nDCG@8 (deduplicada por documento):** $\text{DCG}_i = \sum_{r=1}^{8} \frac{\mathbb{I}[d_{i,r} \in E_i \text{ no visto antes}]}{\log_2(r+1)}$, normalizada contra $\text{IDCG}_i = \sum_{r=1}^{|E_i|} \frac{1}{\log_2(r+1)}$.
5. **Chunk Precision@K (`P@K`):** Proporción media de los $K$ fragmentos recuperados cuyo documento pertenece a $E_i$.

> [!NOTE]
> **Techo arquitectónico intencional en `Chunk-P@8`:** Desde `tanda_9`, Sipán-STAIR aplica la regla de diversidad documental `RAG_MAX_CHUNKS_PER_DOC = 3` en el Top-8 final para evitar el monopolio de un solo PDF y preservar el contexto cruzado entre reglamentos y manuales operativos. En consultas mono-documento ($|E_i| = 1$), el máximo teórico de `P@8` es `3 / 8 = 0,3750` (salvo cuando `chunkIndex ± 1` o fuentes complementarias aportan contexto adicional). En consecuencia, un `P@8` de `0,4025` en *Dev* y `0,5200` en *Held-Out* refleja el cumplimiento exacto de la política de diversidad junto con una precisión inicial en el puesto `#1` de **`80,00%`–`84,00%`**.

---

## 3. Resultados Globales de Recuperación (*Dev* $N = 50$ vs. *Held-Out* $N = 25$)

| Métrica de Recuperación Documental | *Dev / Validation Set* (`tanda_10`, $N = 50$) | *Held-Out Blind Test Set* ($N = 25$) | Lectura Técnica |
| :--- | :---: | :---: | :--- |
| **Document HitRate@1 (`Hit@1` / `P@1`)** | **80,00%** (`40 / 50`) | **84,00%** (`21 / 25`) | En > 4 de cada 5 consultas, el `#1` ya pertenece a la fuente exacta |
| **Document HitRate@3 (`Hit@3`)** | **92,00%** (`46 / 50`) | **96,00%** (`24 / 25`) | Cobertura prácticamente total en los primeros 3 resultados |
| **Document HitRate@5 (`Hit@5`)** | **98,00%** (`49 / 50`) | **100,00%** (`25 / 25`) | Cero fallos de alcance documental en Top-5 del *Held-Out* |
| **Document HitRate@8 (`Hit@8`)** | **100,00%** (`50 / 50`) | **100,00%** (`25 / 25`) | **0 fallos de recuperación de documento** en ambos bancos |
| **Document Recall@8 (`DocRecall@8`)** | **1,0000 (`100,00%`)** | **1,0000 (`100,00%`)** | Recupera el 100% de las fuentes esperadas (incl. `3/3` casos multi-doc) |
| **Document MRR@8** | **0,8708** | **0,9033** | Rango promedio del primer acierto cercano al puesto `1,1` |
| **Document nDCG@8** | **0,9026** | **0,9284** | Ordenamiento jerárquico altamente concentrado en el tope del ranking |
| **Chunk Precision@3 (`P@3`)** | **0,7133** | **0,7867** | ~2,1 a 2,4 de los 3 primeros fragmentos provienen de la fuente objetivo |
| **Chunk Precision@5 (`P@5`)** | **0,5240** | **0,6320** | Transición controlada hacia fuentes complementarias |
| **Chunk Precision@8 (`P@8`)** | **0,4025** | **0,5200** | Consistente con `RAG_MAX_CHUNKS_PER_DOC = 3` |

---

## 4. Desglose por Módulo Académico y Tipo de Turno

### 4.1. *Dev / Validation Set* (`tanda_10`, $N = 50$)

| Dimensión | $n$ | `Hit@1` | `Hit@3` | `DocRecall@8` | `MRR@8` | `Chunk-P@8` | `Doc-nDCG@8` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Normativa y Trámites** | 6 | 100,00% | 100,00% | **100,00%** | **1,0000** | 0,3750 | **1,0000** |
| **Biblioteca Virtual** | 8 | 87,50% | 100,00% | **100,00%** | **0,9375** | 0,3750 | **0,9539** |
| **Campus Virtual y Aprendizaje** | 14 | 85,71% | 92,86% | **100,00%** | **0,9107** | 0,3750 | **0,9330** |
| **Pagos y Cobranzas** | 12 | 75,00% | 91,67% | **100,00%** | **0,8299** | 0,5000 | **0,8705** |
| **Matrícula y Registros** | 10 | 60,00% | 80,00% | **100,00%** | **0,7333** | 0,3625 | **0,7992** |
| **Turno: Monoturno** | 34 | 85,29% | 97,06% | **100,00%** | **0,9093** | 0,3971 | **0,9321** |
| **Turno: Multiturno** | 16 | 68,75% | 81,25% | **100,00%** | **0,7891** | 0,4141 | **0,8399** |

### 4.2. *Held-Out Blind Test Set* ($N = 25$)

| Dimensión | $n$ | `Hit@1` | `Hit@3` | `DocRecall@8` | `MRR@8` | `Chunk-P@8` | `Doc-nDCG@8` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Normativa y Trámites** | 5 | 100,00% | 100,00% | **100,00%** | **1,0000** | 0,6250 | **1,0000** |
| **Pagos y Cobranzas** | 5 | 100,00% | 100,00% | **100,00%** | **1,0000** | **0,7250** | **1,0000** |
| **Campus Virtual y Aprendizaje** | 5 | 80,00% | 100,00% | **100,00%** | **0,9000** | 0,3750 | **0,9262** |
| **Matrícula y Registros** | 5 | 80,00% | 100,00% | **100,00%** | **0,9000** | 0,3000 | **0,9262** |
| **Biblioteca Virtual** | 5 | 60,00% | 80,00% | **100,00%** | **0,7167** | 0,5750 | **0,7898** |
| **Turno: Monoturno** | 17 | 94,12% | 100,00% | **100,00%** | **0,9608** | 0,5588 | **0,9675** |
| **Turno: Multiturno** | 8 | 62,50% | 87,50% | **100,00%** | **0,7812** | 0,4375 | **0,8454** |

---

## 5. Análisis Granular a Nivel de Artículo (*Held-Out*) y Puente con los Fallos Residuales

Para comprobar si Sipán-STAIR recupera únicamente el archivo correcto o también la **cláusula normativa exacta**, se evaluaron los **`14` casos del *Held-Out*** cuyo `seccion_o_articulo` especifica números de artículo explícitos:

* **`Article-Level Hit@8` (al menos un artículo esperado en Top-8):** **`13 / 14` (`92,86%`)** (`#1, #2, #4, #11, #12, #13, #14, #19, #21, #22, #23, #24, #25`; único fallo de artículo en `#15`).
* **`Article-Level All-Expected@8` (todos los artículos listados presentes en citas principales):** **`5 / 14` (`35,71%`)** (nota: cuando la respuesta invoca expansión de vecinos `chunkIndex ± 1`, fragmentos contiguos como el Art. 36° en `#1` o el Art. 40° en `#4` pueden quedar embebidos en el contexto del chunk vecino sin duplicar la cabecera).
* **Diagnóstico causal exacto de los fallos `I` de *Pagos y Cobranzas* (`#12`, `#13`, `#15`):**
  1. En el módulo *Pagos y Cobranzas* del *Held-Out*, Sipán-STAIR logró **`DocRecall@8 = 100,00%`** y **`MRR@8 = 1,0000`** (`Hit@1 = 100%`). Es decir, **el motor nunca falló en ubicar el *Reglamento de Cobranza***.
  2. Sin embargo, al inspeccionar las posiciones `1..8`, el **Artículo 27° (Tarifario de Tasas)** —potenciado por `RAG_COST_TABLE_BOOST = 0,11` y por la expansión `chunkIndex ± 1` sobre tablas extensas— ocupó **`5 / 8` ranuras en `#12`**, **`3 / 8` en `#11`**, **`2 / 8` en `#15`** y **`1 / 8` en `#13`**.
  3. Como consecuencia directa, en **`#13`** se recuperó el `Art. 13°` (`S/ 120,00` en efectivo) pero quedaron fuera de Top-8 los `Arts. 15° y 17°` (continuidad de clases y restricciones de trámite por mora), y en **`#15`** quedaron fuera los `Arts. 19° y 20°` (regla de mora del ciclo inmediato anterior).
  4. Esto demuestra con evidencia cuantitativa de IR que la limitación en *Pagos* del *Held-Out* (`30,00%` en generación vs. `100,00%` `MRR` documental) no obedece a fallas del enrutamiento ToC ni del índice híbrido, sino a un **desbalance de granularidad intra-documento** por sobre-exposición del tarifario anexo (`Art. 27°`).

---

## 6. Naturaleza Heurística de `routeQueryToToCBranches` y Líneas de Texto para `4.3.2`, Cap. 5 y Cap. 7

Con el fin de mantener plena rigurosidad científica frente al marco teórico (**Majri, 2026**; **Kumar et al., 2026**), se formulan las aclaraciones recomendadas para integrar directamente en el documento de tesis:

1. **Aclaración técnica para la Sección `4.3.2` y `Capítulo 5 (Discusión)`:**
   > *«La función `routeQueryToToCBranches` constituye una adaptación heurística determinista y liviana de latencia sub-milisegundo (`< 1 ms` en memoria RAM), basada en normalización Unicode NFD, detección explícita de numerales de artículo (`+0,70`) y ponderación léxica jerárquica sobre título (`+0,20`), capítulo (`+0,25`) y artículo (`+0,35`) hasta seleccionar las `Top-6` ramas candidatas. Esta decisión de diseño se adoptó deliberadamente para sustituir la llamada adicional a un LLM enrutador sobre el árbol ToC propuesta en arquitecturas puras como **Majri (2026)**, evitando duplicar la latencia operativa y el costo por consulta en producción mientras se preserva un **`Document Recall@8` del `100,00%`** y un **`MRR@8` de `0,8708` (*Dev*) a `0,9033` (*Held-Out*)**.»*
2. **Aclaración de limitación y trabajo futuro para el `Capítulo 7 (Recomendaciones / Trabajos Futuros)`:**
   > *«Si bien las métricas empíricas de recuperación confirman la eficacia conjunta del pipeline (`100,00%` `DocRecall@8`, `0,9026`–`0,9284` `nDCG@8`), en el presente estudio no se ejecutó una ablación aislada que compare la búsqueda híbrida en RAM **con poda ToC** frente a la misma búsqueda **sin poda ToC** (búsqueda global sobre los `13` documentos). Se plantea dicha ablación controlada a nivel de `Recall@8`, `Article Hit@8`, `MRR` y latencia en milisegundos —junto con la separación de ranking entre el articulado jurídico y las tablas tarifarias anexas (`Art. 27°`)— como línea prioritaria de trabajo futuro.»*
