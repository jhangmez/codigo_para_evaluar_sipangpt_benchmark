# Informe de Auditoría de Fuga Semántica (*`gemini-embedding-2`*) y Disyunción Estructural de Artículos/Secciones en el Conjunto *Held-Out* ($N = 25$) — Resolución Punto 3a

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Modelo de embeddings densos:** `gemini-embedding-2` (`3072` dimensiones, vectorización completa de los `425` casos)  
> **Conjuntos contrastados:**  
> - *Held-Out Blind Test Set* ($N = 25$): [`benchmark_heldout_25.jsonl`](../../../data/ground_truth/benchmark_heldout_25.jsonl)  
> - Histórico completo ($N = 400$): `350` diálogos *Train* + `50` casos *Dev* ([`benchmark_test_50.jsonl`](../../../data/ground_truth/benchmark_test_50.jsonl) emparejado `50/50` contra [`dataset_consolidado.jsonl`](https://huggingface.co/datasets/ussipan/sipangpt-V2))  
> - Veredictos ciegos auditados (`gpt-6.2-astra`): [`heldout_judge_cache.json`](../../../data/results/heldout_ciego/heldout_judge_cache.json)

---

## 1. Propósito Metodológico (Por qué Jaccard Léxico No Basta — Punto 3a)

En el protocolo inicial de construcción del *Held-Out* se verificó que la similitud léxica máxima de Jaccard entre cualquiera de las `25` preguntas nuevas y los `450` registros históricos previos no superó **`0,238`**. No obstante, una auditoría metodológica rigurosa advierte con razón que, en español, dos consultas pueden usar sinónimos o paráfrasis distintas (presentando Jaccard `< 0,20`) y preguntar exactamente el mismo artículo o procedimiento normativo (*fuga semántica*).

Para sellar definitivamente la prueba de fuga nula (*zero leakage*) exigida en las secciones **`3.5.2.c`** y **`4.5.3`** de la tesis, se ejecutaron dos verificaciones complementarias:

1. **Similitud de coseno semántica densa (`gemini-embedding-2`, `3072` dims):** Vectorización de las `25` preguntas *Held-Out* frente a los `400` diálogos históricos maestros (desagregados exactamente en `50` *Dev* y `350` *Train*).
2. **Disyunción estructural de documentos, capítulos/secciones padre y sub-procedimientos frente a *Dev* ($N = 50$):** Verificación exacta de qué porcentaje del *Held-Out* evalúa normas nunca vistas en *Dev*, qué porcentaje pertenece a secciones/capítulos completamente disjuntos, y análisis de sensibilidad del rendimiento de **Sipán-STAIR RAG** sobre el subconjunto estrictamente disjunto.

---

## 2. Resumen Ejecutivo de Resultados (Jaccard vs. Coseno Semántico vs. Disyunción)

### 2.1. Estadísticos de Similitud Semántica (`gemini-embedding-2`) y Léxica (*Held-Out*, $N = 25$)

| Comparación (*Held-Out* $N = 25$ vs.) | Mínimo | Mediana | Media | Percentil 90 (`P90`) | Máximo | Lectura Metodológica |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Coseno `gemini-embedding-2` vs. *Dev Set* ($N = 50$)** | `0,6829` | **`0,7621`** | `0,7637` | `0,8027` | **`0,8259`** | Cero duplicados ni paráfrasis equivalentes contra el banco usado para calibrar Sipán-STAIR |
| **Coseno `gemini-embedding-2` vs. *Train Set* ($N = 350$)** | `0,7422` | `0,8236` | `0,8191` | `0,8590` | **`0,8975`** | Top-4 (`>= 0,85`) pertenecen exclusivamente a *Train* (inédito para RAG; `0/4` `C`) |
| **Coseno `gemini-embedding-2` vs. Histórico Total ($N = 400$)** | `0,7422` | **`0,8236`** | `0,8195` | `0,8590` | **`0,8975`** | **`0` casos** con similitud $\ge 0,90$ en todo el universo de `400` diálogos |
| **Jaccard léxico máximo vs. Histórico Total ($N = 400$)** | `0,0667` | **`0,1111`** | `0,1261` | `0,1952` | **`0,2381`** | Baja superposición léxica superficial en el 100% de las preguntas |

* **Distribución por rangos de coseno máximo frente a los `400` diálogos:** `0/25` `< 0,70` | `6/25` en `[0,70, 0,80)` | `15/25` en `[0,80, 0,85)` | `4/25` en `[0,85, 0,90)` | **`0/25` (`0,0%`) $\ge 0,90$**.
* **Distribución por rangos de coseno máximo frente a *Dev* ($N = 50$):** `1/25` `< 0,70` | `20/25` en `[0,70, 0,80)` | `4/25` en `[0,80, 0,85)` | **`0/25` (`0,0%`) $\ge 0,85$**.

### 2.2. Disyunción Estructural frente a *Dev* ($N = 50$) y Sensibilidad de Exactitud RAG

| Nivel de Disyunción frente al *Dev Set* ($N = 50$) | Casos *Held-Out* | Porcentaje | Exactitud Sipán-STAIR RAG en el Subconjunto |
| :--- | :---: | :---: | :---: |
| **Documentos 100% inéditos en *Dev*** (`Zoom Docente`, `Aprendizaje Est.`, `Regl. Estudiante`) | `5 / 25` | **`20,00%`** | **`80,00%`** (`3 C, 2 P, 0 I`) |
| **Secciones / capítulos padre 100% disjuntos de *Dev*** *(excluyendo `#3, #14, #15, #16, #18`)* | `20 / 25` | **`80,00%`** | **`75,00%`** (`+7,00 pp` sobre el global) |
| **Estrictamente disjuntos incl. plataforma compartida** *(excluyendo además `#20`)* | `19 / 25` | **`76,00%`** | **`76,32%`** (`+8,32 pp` sobre el global) |
| **Sub-procedimientos / preguntas específicas 100% disjuntas de *Dev*** | `25 / 25` | **`100,00%`** | **`68,00%`** *(global del *Held-Out*)* |
| **Subconjunto de menor cercanía semántica (`max_cos_400 < 0,80`)** | `6 / 25` | `24,00%` | **`75,00%`** |

> [!IMPORTANT]
> **Hallazgo decisivo contra el sesgo de fuga (*No Inflation*):** Al eliminar los casos que comparten capítulo o sección padre con *Dev* (`N = 20` o `N = 19`), la exactitud de Sipán-STAIR **aumenta del `68,00%` al `75,00%`–`76,32%`**, y alcanza **`80,00%`** en documentos jamás vistos en *Dev*. De forma simétrica, los `4` casos con mayor coseno semántico frente a *Train* (`#7, #9, #22, #25`, entre `0,8525` y `0,8975`) obtuvieron todos `P` (`50,00%`) en RAG y `I` (`0,00%`) en Gemma-4 FT, probando ausencia absoluta de inflación por fuga semántica.

---

## 3. Auditoría Caso por Caso ($N = 25$)

| ID | Módulo | Sección / Artículo (*Held-Out*) | Doc. inédito en *Dev* | Sec./Cap. padre disjunto de *Dev* | Max Jaccard (`400`) | Max Coseno (`400`) | Vecino más cercano (`400`) | Max Coseno (*Dev* `50`) | Veredicto RAG (`gpt-6.2-astra`) |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`#1`** | Matrícula | Regl. Matrícula — Tít. VI, Arts. 35° y 36° | No | **Sí** | `0,081` | `0,8236` | `Train#uss_matr_078` | `0,7636` (`DEV#22`) | **`C`** |
| **`#2`** | Matrícula | Regl. Matrícula — Tít. IV, Cap. III, Art. 25° | No | **Sí** | `0,080` | `0,7801` | `Dev#19` | `0,7801` (`DEV#19`) | **`P`** |
| **`#3`** | Matrícula | Man. Matrícula — Sec. 4.4.2 (Cruce Horario) | No | No *(comp. 4.4.2)* | `0,161` | `0,8473` | `Train#uss_matr_105` | `0,8207` (`DEV#8`) | **`P`** |
| **`#4`** | Matrícula | Regl. Matrícula — Tít. VIII, Arts. 40° y 41° | No | **Sí** | `0,118` | `0,8248` | `Train#uss_matr_080` | `0,7376` (`DEV#37`) | **`C`** |
| **`#5`** | Matrícula | Man. Reg. Acad. — Secs. 4.2.6 y 4.2.10 | No | **Sí** | `0,116` | `0,7970` | `Train#uss_matr_046` | `0,7599` (`DEV#26`) | **`C`** |
| **`#6`** | Campus | Man. Zoom Docente — Sec. 4.13 (Votación) | **Sí** | **Sí** | `0,103` | `0,7712` | `Train#uss_camp_067` | `0,6829` (`DEV#46`) | **`C`** |
| **`#7`** | Campus | Man. Aula Virtual Doc. — Secs. 16.2 y 16.3 | No | **Sí** | `0,136` | `0,8869` | `Train#uss_camp_072` | **`0,8259`** (`DEV#42`) | **`P`** |
| **`#8`** | Campus | Man. Aula Virtual Doc. — Secs. 20.2 y 20.3 | No | **Sí** | `0,096` | `0,7974` | `Train#uss_camp_029` | `0,7875` (`DEV#32`) | **`C`** |
| **`#9`** | Campus | Man. Aprendizaje Est. — Sec. 13 (Turnitin) | **Sí** | **Sí** | **`0,238`** | **`0,8975`** | `Train#uss_camp_024` | `0,7278` (`DEV#23`) | **`P`** |
| **`#10`** | Campus | Man. Gestión Doc. — Sec. 5.1.4 (OCDE) | No | **Sí** | `0,111` | `0,8239` | `Train#uss_camp_083` | `0,7348` (`DEV#46`) | **`C`** |
| **`#11`** | Pagos | Regl. Cobranza — Cap. III, Art. 8° | No | **Sí** | `0,207` | `0,8462` | `Train#uss_pago_019` | `0,7182` (`DEV#25`) | **`C`** |
| **`#12`** | Pagos | Regl. Cobranza — Cap. III, Art. 9° | No | **Sí** | `0,091` | `0,8119` | `Train#uss_matr_057` | `0,7798` (`DEV#24`) | **`I`** |
| **`#13`** | Pagos | Regl. Cobranza — Caps. VI–VII, Arts. 13°, 15°, 17° | No | **Sí** | `0,087` | `0,8382` | `Train#uss_pago_067` | `0,7583` (`DEV#4`) | **`I`** |
| **`#14`** | Pagos | Regl. Cobranza — Cap. XI, Arts. 24°, 25°, 27° | No | No *(comp. Cap. XI)* | `0,109` | `0,8314` | `Train#uss_pago_028` | `0,8055` (`DEV#37`) | **`P`** |
| **`#15`** | Pagos | Regl. Cobranza — Cap. VIII, Arts. 19°–20° + Tarif. | No | No *(comp. Cap. VIII)* | `0,067` | `0,8029` | `Train#uss_pago_067` | `0,7983` (`DEV#20`) | **`I`** |
| **`#16`** | Biblioteca | Man. Biblioteca — Sec. 2.1, Paso 7 (Detalle) | No | No *(comp. Sec. 2.1)* | `0,135` | `0,7422` | `Train#uss_bibl_033` | `0,7110` (`DEV#21`) | **`I`** |
| **`#17`** | Biblioteca | Reg. Acad. 4.5.3 / Gest. Doc. 5.7.4 (ScienceDirect/WoS) | No | **Sí** | `0,125` | `0,7442` | `Train#uss_camp_114` | `0,7439` (`DEV#28`) | **`C`** |
| **`#18`** | Biblioteca | Man. Biblioteca — Sec. 2.1, Paso 5 (Menú) | No | No *(comp. Sec. 2.1)* | `0,174` | `0,8054` | `Train#uss_bibl_033` | `0,7984` (`DEV#21`) | **`C`** |
| **`#19`** | Biblioteca | Man. Matrícula 4.4 (Centro Inf.) + Regl. Art. 16° | No | **Sí** | `0,081` | `0,8003` | `Train#uss_matr_021` | `0,7914` (`DEV#19`) | **`C`** |
| **`#20`** | Biblioteca | Gest. Doc. 5.7.4 / Reg. Acad. 4.5.3 (Eureka/eBooks) | No | **Sí** *(mismo tema eBooks en `DEV#34`)* | `0,196` | `0,8475` | `Train#uss_camp_120` | `0,7948` (`DEV#34`) | **`P`** |
| **`#21`** | Normativa | Regl. Grados y Títulos — Tít. II, Cap. VI, Art. 15° | No | **Sí** | `0,150` | `0,8072` | `Train#uss_norm_044` | `0,7621` (`DEV#22`) | **`C`** |
| **`#22`** | Normativa | Regl. Grados y Títulos — Tít. V, Cap. II, Arts. 25°–28° | No | **Sí** | `0,109` | `0,8525` | `Train#uss_norm_050` | `0,7423` (`DEV#30`) | **`P`** |
| **`#23`** | Normativa | Regl. Estudiante — Tít. II, Arts. 8° y 9° | **Sí** | **Sí** | `0,194` | `0,8296` | `Train#uss_norm_003` | `0,7592` (`DEV#22`) | **`C`** |
| **`#24`** | Normativa | Regl. Estudiante — Tít. XI, Arts. 45° y 46° | **Sí** | **Sí** | `0,109` | `0,8147` | `Train#uss_norm_015` | `0,7667` (`DEV#25`) | **`C`** |
| **`#25`** | Normativa | Regl. Estudiante — Tít. XIII, Arts. 52°–60° | **Sí** | **Sí** | `0,080` | `0,8633` | `Train#uss_norm_020` | `0,7422` (`DEV#13`) | **`P`** |

---

## 4. Inspección Cualitativa de Cercanía Semántica y Capítulos Compartidos

1. **Los `4` casos con mayor coseno semántico (`[0,85, 0,90)` contra los `400` registros):**
   * **`#9` (`cos = 0,8975` vs. `Train#uss_camp_024`)**: `uss_camp_024` preguntaba de forma general cómo ubicar Turnitin Draft Coach como docente; `#9` exige los 5 pasos exactos (`Get Feedback Now → Go to Similarity → Run Similarity Check → Confirm`) y el tope de `03` intentos.
   * **`#7` (`cos = 0,8869` vs. `Train#uss_camp_072`)**: `uss_camp_072` preguntaba solo por la actividad `Tarea`; `#7` integra `Elección de Grupo` (Sec. `16.2`) + `Tarea` grupal (Sec. `16.3`).
   * **`#25` (`cos = 0,8633` vs. `Train#uss_norm_020`)** y **`#22` (`cos = 0,8525` vs. `Train#uss_norm_050`)**: además de pertenecer a **`Train`** (al cual **Sipán-STAIR RAG nunca tuvo acceso**, y donde `Gemma-4 FT` igual reprobó los cuatro casos), los 4 casos obtuvieron veredicto `P` en RAG (`0` `C`), descartando cualquier ventaja artificial.
2. **Los `5` casos que comparten capítulo o sección padre con *Dev* (`#3, #14, #15, #16, #18`) y `#20`:**
   * **`#3` (`Sec. 4.4.2`) vs. `DEV#8`:** `DEV#8` cubre el flujo general de matrícula en dos etapas de Medicina; `#3` consulta qué pasa ante **cruce persistente** y al pulsar **`REINICIAR REGISTRO`**.
   * **`#14` (`Cap. XI`) vs. `DEV#37`:** `DEV#37` trata de pago en semestre **no matriculado**; `#14` pregunta la ruta exacta `Campus Virtual → trámites en línea → OTROS`, ante quién se presenta y el plazo de **10 días hábiles** en **pago duplicado**.
   * **`#15` (`Cap. VIII`) vs. `DEV#20`:** `DEV#20` pregunta por mora diaria de pensión actual; `#15` evalúa el **Art. 20°** (descuentos de mora del ciclo anterior por Gerencia General) más la multa de `S/ 5,00/día` en biblioteca.
   * **`#16` y `#18` (`Sec. 2.1` Biblioteca) vs. `DEV#15` / `DEV#21`:** los casos de *Dev* preguntan *cómo llegar* al Catálogo Online desde el Campus Virtual; `#16` evalúa las **4 columnas y 9 campos exactos del detalle**, y `#18` las **4 opciones del Menú de Bienvenida**.
   * **`#20` (`eBooks 7-24` y `Eureka`) vs. `DEV#34`:** `DEV#34` pide pasos para acceder a eBooks 7-24; `#20` exige el **nombre exacto del filtro lateral de Eureka** (`FILTRAR POR TÍTULO, AUTOR O ISBN`) y los dos modos de filtro editorial en eBooks 7-24.

---

## 5. Párrafos Técnicos Listos para `3.5.2.c` y `4.5.3` de la Tesis

* **Para la Sección `3.5.2.c` (Protocolo de construcción sin fuga semántica):**
  > *«Complementariamente a la cota léxica de Jaccard (`<= 0,238`), se ejecutó una auditoría de fuga semántica mediante embeddings densos (`gemini-embedding-2`, 3072 dimensiones) sobre los `25` reactivos del conjunto Held-Out frente a los `400` diálogos históricos maestros (`350` de entrenamiento y `50` de desarrollo). La similitud de coseno máxima frente al conjunto de desarrollo (*Dev*, $N = 50$) presentó una mediana de `0,7621` y un máximo absoluto de `0,8259` (`0` casos $\ge 0,85$), mientras que frente al universo completo de `400` diálogos la mediana fue `0,8236` y el máximo `0,8975` (`0` casos $\ge 0,90$, concentrándose los cuatro registros $\ge 0,85$ únicamente en el split de entrenamiento paramétrico). Asimismo, el `80,00%` (`20/25`) de los casos Held-Out corresponde a capítulos o secciones normativas completamente disjuntos de *Dev* (incluyendo un `20,00%` proveniente de documentos inéditos en *Dev*), alcanzando un `100,00%` de disyunción en sub-procedimientos específicos evaluados.»*

* **Para la Sección `4.5.3` (Análisis de resultados fuera de muestra sin inflación):**
  > *«La prueba de sensibilidad confirmó que el desempeño fuera de muestra de Sipán-STAIR RAG (`68,00%` global en *Held-Out*) no depende de solapamientos temáticos con los datos históricos: al restringir el cálculo al subconjunto estrictamente disjunto a nivel de capítulo/sección respecto a *Dev* (`80,00%` de la muestra, $N = 20$), la exactitud ascendió a `75,00%` (y a `80,00%` en documentos completamente ausentes en *Dev*, $N = 5$), mientras los cuatro reactivos con mayor cercanía semántica al conjunto de entrenamiento (`>= 0,85`) obtuvieron calificación parcial (`P`, `50,00%`) sin ningún acierto `C`, descartando inflación optimista por fuga semántica.»*
