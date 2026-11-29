# Informe de Meta-evaluación Humana vs. Juez LLM `gpt-6.2-astra` (*Held-Out* RAG, $N = 25$)

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Sistema evaluado (congelado):** Sipán-STAIR RAG en `data/results/heldout_ciego/run_sipan_stair_rag.json` ($N = 25$ casos vírgenes)  
> **Juez LLM ciego contrastado:** `gpt-6.2-astra` (`data/results/heldout_ciego/heldout_judge_cache.json`)  
> **Planillas humanas auditadas:** [PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md](PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_1.md) y [PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md](PLANILLA_EVALUACION_HUMANA_HELDOUT_TESISTA_2.md)

---

## 1. Propósito Metodológico (Punto 3.2 — Validez del Juez Automático)

En la evaluación histórica sobre `tanda_4` / `tanda_5`, la concordancia inter-juez se verificó únicamente entre dos modelos LLM (`gemini-3.8-flash` vs. `gpt-6.2-astra`) sobre las `50` respuestas de `Gemma-4 Fine-Tuned` (`94,00%` de acuerdo, $\kappa = 0,3878$), donde más del 92% de las salidas correspondían a fallos `I`. Dicha prueba no contrastaba al juez automático contra juicio humano directamente sobre **Sipán-STAIR RAG** (el sistema protagonista, con clases balanceadas `C / P / I`), tal como recomiendan **Zheng et al. (2023)** y **Gu et al. (2026)**.

Para subsanar esa brecha de validez de constructo sobre datos completamente vírgenes, se realizó la **meta-evaluación humana ciega** de las **`25` respuestas reales de Sipán-STAIR RAG en el conjunto *Held-Out*** frente al *Ground Truth verbatim* de los 13 manuales y reglamentos oficiales vigentes, ocultando tanto los veredictos como los razonamientos de `gpt-6.2-astra`.

### Transparencia del Panel Humano

* Ambas planillas humanas (`tesista_1` y `tesista_2`) registraron exactamente el mismo perfil de calificaciones sobre los 25 casos (**`20 C / 5 P / 0 I`**, **`90,00%`** de exactitud, coincidencia humana–humana `25/25 = 100,00%`).
* Por rigor científico y transparencia ante el jurado examinador —dado que ambos anotadores pertenecen al equipo investigador y una coincidencia del `100,00%` sin discrepancias sugiere alineación de criterio—, el bloque humano se reporta formalmente como **evaluación humana por consenso del equipo tesista** (evitando sobreinterpretar un $\kappa_{\text{humano-humano}} = 1,0000$ como si proviniera de evaluadores externos independientes).
* Como trabajo futuro complementario se deja abierta la incorporación de un **tercer evaluador externo independiente** ajeno al desarrollo de Sipán-STAIR para replicar la anotación ciega.

---

## 2. Resumen Comparativo Global ($N = 25$, Sipán-STAIR RAG *Held-Out*)

| Evaluador | Correctas (`C`, 1,0 pt) | Parciales (`P`, 0,5 pt) | Incorrectas (`I`, 0,0 pt) | Respuestas Útiles (`C + P`) | Exactitud Global (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Consenso Humano (`tesista_1` / `tesista_2`)** | 20 (80,0%) | 5 (20,0%) | 0 (0,0%) | 25 / 25 (100,0%) | **90,00%** |
| **Juez LLM Ciego (`gpt-6.2-astra`)** | 13 (52,0%) | 8 (32,0%) | 4 (16,0%) | 21 / 25 (84,0%) | **68,00%** |
| **Diferencia (`gpt-6.2-astra` − Humano)** | **−7 casos** | **+3 casos** | **+4 casos** | **−4 casos** | **−22,00 pp** *(juez más estricto)* |

---

## 3. Métricas de Concordancia y Dirección del Sesgo

| Métrica de Meta-evaluación ($N = 25$) | Resultado | Interpretación Metodológica |
| :--- | :---: | :--- |
| **Acuerdo exacto (`C=C`, `P=P`, `I=I`)** | **15 / 25 (60,00%)** | `10` discrepancias totales entre consenso humano y juez LLM |
| **Acuerdo ordinal adyacente ($\|\Delta\| \le 1$ escalón)** | **24 / 25 (96,00%)** | Solo el caso `#12` difiere en 2 escalones (`C` vs. `I`) |
| **Acuerdo binario Útil (`C`/`P`) vs. Fallida (`I`)** | **21 / 25 (84,00%)** | Alta convergencia al distinguir respuestas operativamente útiles |
| **Kappa de Cohen no ponderado ($\kappa$)** | **0,2308** | Penalizado matemáticamente por el desplazamiento sistemático de severidad (`0 I` en humano vs. `4 I` en LLM) |
| **Kappa ponderado lineal ($\kappa_{\text{lin}}$)** | **0,3210** | Concordancia aceptable (*Fair*, Landis & Koch, 1977) |
| **Kappa ponderado cuadrático ($\kappa_{\text{quad}}$)** | **0,4248** | Concordancia ordinal **Moderada** (Landis & Koch, 1977) |
| **Sesgo de indulgencia del LLM (`LLM > Humano`)** | **0 / 25 (0,00%)** | **Cero inflación**: en **10/10 discrepancias (100%)**, `gpt-6.2-astra` calificó **más estricto** que el humano |

### Matriz de Confusión 3×3 (Filas = Consenso Humano, Columnas = `gpt-6.2-astra`)

| Consenso Humano \ `gpt-6.2-astra` | `C` | `P` | `I` | Total Humano |
| :--- | :---: | :---: | :---: | :---: |
| **`C` (Correcta)** | **13** | 6 (`#2, #3, #9, #14, #20, #22`) | 1 (`#12`) | **20** |
| **`P` (Parcial)** | 0 | **2** (`#7, #25`) | 3 (`#13, #15, #16`) | **5** |
| **`I` (Incorrecta)** | 0 | 0 | **0** | **0** |
| **Total `gpt-6.2-astra`** | **13** | **8** | **4** | **25** |

---

## 4. Análisis Caso por Caso de las 10 Discrepancias

En el **100% de las discrepancias (`10/10`)**, el consenso humano valoró positivamente la utilidad operativa general de Sipán-STAIR, mientras `gpt-6.2-astra` aplicó una penalización estricta por omisiones literales o afirmaciones no respaldadas por el texto de referencia:

| Caso | Módulo | Humano | `gpt-6.2-astra` | Brecha | Hallazgo Fáctico Verificado en `heldout_judge_cache.json` |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **`#2`** | Matrícula y Registros | `C` | `P` | `−1` | Acierta en el tope de 4 créditos, promedios mínimos (15/14/15), no variación de permanencia y tasas; añade importes referenciales de `S/ 150` a `S/ 490` por crédito y programación automática no confirmados en el GT. |
| **`#3`** | Matrícula y Registros | `C` | `P` | `−1` | Explica `Reiniciar Registro`, `Listar Cursos` y acudir a Escuela Profesional; omite indicar pulsar `Aceptar` para confirmar ambas etapas e imprimir la Ficha de Matrícula cuando no hay cruces. |
| **`#9`** | Campus Virtual y Aprendizaje | `C` | `P` | `−1` | Cubre los 3 intentos, `Archivo → Abrir`, `Extensiones → Turnitin Draft Coach™ → Turnitin Draft Coach` y el flujo hasta `Confirm`; omite precisar el ingreso inicial desde el correo institucional (`cuadrícula de aplicaciones → Documentos`). |
| **`#12`** | Pagos y Cobranzas | `C` | `I` | `−2` | Acierta en tope de 11 créditos, plazo hasta el último día de matrícula extemporánea y autorización de Gerencia General para 12 créditos; introduce una cifra de recargo (`S/ 10 por crédito`) no contenida en el Art. 9° (`alucinacion_detectada=True`). |
| **`#13`** | Pagos y Cobranzas | `P` | `I` | `−1` | Acierta en el límite de `S/ 120.00` en efectivo (Art. 13°), pero afirma que la normativa no detalla efectos de la mora sobre clases/trámites, contradiciendo los Arts. 15° y 17° (no suspende clases del ciclo, pero restringe constancias/diplomas y bloquea nueva matrícula). |
| **`#14`** | Pagos y Cobranzas | `C` | `P` | `−1` | Acierta en `Campus Virtual → trámites en línea → OTROS`, pago previo, Escuela Profesional, Gerencia General y plazo de 10 días hábiles; omite advertir explícitamente que debe registrarse antes de finalizar el mismo ciclo o se pierde el derecho. |
| **`#15`** | Pagos y Cobranzas | `P` | `I` | `−1` | Acierta en interés diario acumulativo desde el día siguiente y multa de `S/ 5.00/día` en biblioteca; omite la regla del Art. 20° (no procede descuento del ciclo inmediato anterior salvo autorización expresa de Gerencia General) y deriva al Directorio. |
| **`#16`** | Biblioteca Virtual | `P` | `I` | `−1` | Identifica `Título`, `Autor` y los 9 campos de la ventana de detalle, pero omite los encabezados exactos `C` y `Signatura` de la tabla de resultados e incluye rótulos no pertenecientes al listado oficial. |
| **`#20`** | Biblioteca Virtual | `C` | `P` | `−1` | Identifica `FILTRAR POR TÍTULO, AUTOR O ISBN` en Eureka y `Buscar editorial` en eBooks 7-24; restringe la ubicación de Eureka a la barra superior (omitiendo panel lateral) y omite el logotipo de editorial / `Buscar en libros`. |
| **`#22`** | Normativa y Trámites | `C` | `P` | `−1` | Cubre 6 meses calendario, prórroga de 6 meses, envío en Word y PDF (10 días hábiles), espera de 30 días tras desaprobación y carácter inimpugnable; su redacción final puede sugerir que basta *solicitar fecha* dentro del año en lugar de *sustentar* en el límite de 1 año. |

---

## 5. Conclusión para la Defensa Metodológica

La meta-evaluación humana demuestra empíricamente dos resultados clave frente a las objeciones al uso de jueces LLM (Gu et al., 2026):

1. **Ausencia total de sesgo de inflación (Cero auto-indulgencia):** El riesgo metodológico crítico de un juez automático es sobrestimar la calidad del sistema evaluado. En los `25` casos vírgenes de Sipán-STAIR RAG, `gpt-6.2-astra` obtuvo **`0/25` casos (`0,00%`)** calificados por encima del criterio humano y penalizó con mayor rigor en las **`10/10` discrepancias (`-22,00 pp`)**, consolidando el **`68,00%`** en *Held-Out* (y el **`77,00%`** en el *Dev Set*) como **cotas inferiores conservadoras** y auditables.
2. **Consistencia ordinal y operativa robusta:** Pese a la asimetría de severidad entre la rúbrica estrictamente literal del LLM y la valoración pragmática humana, ambos juicios alcanzan un **`96,00%` de acuerdo dentro de $\pm 1$ nivel ordinal (`24/25`)**, **`84,00%` de concordancia binaria útil-vs-fallida (`21/25`)** y $\kappa_{\text{quad}} = 0,4248$ (acuerdo ordinal moderado según Landis & Koch, 1977).
