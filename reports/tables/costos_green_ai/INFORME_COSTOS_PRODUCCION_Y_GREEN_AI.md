# Informe Técnico de Costos Monetarios Reales de Producción y Balance *Green AI* (Resolución Punto 4.3)

> **Investigador / Autor:** Gomez, J.  
> **Rama de trabajo:** `feature/V1.1`  
> **Fuentes auditadas:** Factura oficial OVHcloud `INV_US1556418` (`30/07/2026`, contrato vigente `11/08/2026 – 11/08/2027`), tarifario oficial Google Gemini API / Azure OpenAI (noviembre 2026), métricas de longitud real en `tanda_10` ($N = 50$) y `heldout_ciego` ($N = 25$), y diagnóstico de demanda institucional (`1400–1500` consultas por ciclo académico, Anexo H de la tesis).

---

## 1. Propósito Metodológico (Cierre del Punto 4.3)

Para eliminar la brecha entre la promesa arquitectónica de eficiencia económica y la ausencia de cifras monetarias explícitas en el Capítulo 4, así como resolver con rigor la tensión entre la arquitectura *Green AI / Edge* (`Gemma-4 2B LoRA`, `~37,8 Wh`) y la operación productiva en la nube (`Sipán-STAIR RAG`), este informe consolida:

1. El **costo fijo real facturado** del servidor productivo (VPS OVHcloud).
2. El **costo variable por consulta y proyectado a `1500` consultas/ciclo** con tarifas comerciales vigentes (*Paid Tier*, garantizando política de cero entrenamiento sobre datos institucionales: *"Used to improve our products: No"*).
3. El **análisis maduro del *trade-off Green AI* vs. fidelidad normativa** para las secciones `4.4.1`, `4.5.2`, `Capítulo 5 (Discusión)` y `Capítulo 7 (Trabajos Futuros)`.

---

## 2. Costo Fijo Real de Infraestructura Productiva (OVHcloud)

De acuerdo con la factura oficial emitida por **OVH US LLC** (`INV_US1556418`, fecha `30/07/2026`) y la ficha técnica del servicio activo (`vps-0a7f1e1f.vps.ovh.us`, vigencia anual `11/08/2026` al `11/08/2027`):

| Concepto de Infraestructura | Especificación Verificada | Monto |
| :--- | :--- | :---: |
| **Plan y hardware asignado** | **VPS Essential 2-4-40 (`VPS-1 2027`)** — Ubuntu 22.04 LTS, `2 vCores`, `4 GB RAM`, `40 GB SSD`, `os-us-west-or-2` (Oregon), Backup automatizado Standard | Incluido |
| **Precio lista anual (12 meses)** | Tarifa estándar anual sin compromiso | `$131,10 USD/año` (`$10,93/mes`) |
| **Descuento aplicado** | Promoción de compromiso anual (`-40%`) | `-$52,44 USD` |
| **Impuestos (`Taxes`)** | Facturación OVH US LLC | `$0,00 USD` |
| **Total real pagado (12 meses)** | Cargo anual verificado | **`$78,66 USD/año`** |
| **Equivalente mensual real** | `$78,66 / 12` | **`$6,56 USD/mes`** (`$6,555`) |
| **Prorrateo por ciclo académico (4 meses)** | `$78,66 / 3` | **`$26,22 USD/ciclo`** |

---

## 3. Tarifario Oficial de Modelos (Paid Tier — Noviembre 2026)

Aunque `gemini-4-hydrogen`, `gemini-3.1-flash-lite` y `gemini-embedding-2` disponen de un nivel gratuito (*Free Tier*), en dicho nivel los términos del proveedor permiten usar las consultas para mejorar sus productos (*"Used to improve our products: Yes"*). Para un entorno universitario productivo con consultas reales, el cálculo oficial adopta el **Paid Tier estándar** (*"Used to improve our products: No"*):

| Componente / Modelo | Rol en el Ecosistema | Input (por 1M tok) | Output incl. *thinking* (por 1M tok) | Context Caching (por 1M tok) |
| :--- | :--- | :---: | :---: | :---: |
| **`gemini-4-hydrogen`** (`thinking: low`) | Generador principal Sipán-STAIR RAG | **`$1,50`** | **`$7,50`** | `$0,075` *(implícito)* |
| **`gemini-3.1-flash-lite`** | Reescritor de consulta multiturno (`rewriteAndExpandQuery`) | **`$0,25`** | **`$1,50`** | `$0,025` *(opcional)* |
| **`gemini-embedding-2`** | Vectorización de corpus (única) y de consulta | **`$0,20`** | N/A | N/A |
| **`gpt-6.2-astra`** *(solo evaluación offline)* | Juez ciego cross-provider (NO corre en producción) | `$8,00` | `$40,00` | `$0,40` |

---

## 4. Estimación Analítica Transparente de Tokens y Costo Variable por Consulta

> [!NOTE]
> **Transparencia sobre la medición de tokens:** En los JSON de benchmark (`run_sipan_stair_rag.json`), el cliente HTTP registró el conteo de palabras de la respuesta (`255,4` palabras en *Dev* y `227,5` en *Held-Out*) y no el desglose crudo de `inputTokens` / `outputTokens` / `thinkingTokens` almacenado internamente en `TokenUsageLog` de PostgreSQL. Por ello, se transparenta un **modelo analítico de dos cotas** calibrado con las longitudes reales medidas en este repositorio:
> - **Tamaño real del corpus completo (`13` Markdowns):** `600 805` caracteres (`89 907` palabras) ≈ `150 201` tokens (a razón conservadora de `4,0` chars/token; la tasa empírica medida en `gemini-4-hydrogen` Zero-Shot fue de `4,44–4,50` chars/token).
> - **Parámetros reales de Sipán-STAIR:** `maxArticleChars = 3000` por fragmento estructural, `topK = 8` citas entregadas por consulta, `recentHistory` acotado (`~404–487` chars media en el benchmark) y longitud media de respuesta generada de `1730,4` chars (*Dev*) y `1528,2` chars (*Held-Out*), equivalente a **`~385–430` tokens visibles + tokens internos de `thinking_level='low'`**.

### 4.1. Costo Único de Ingesta Inicial (`gemini-embedding-2`)

* Vectorización completa de los `13` documentos (`~150 201` tokens a `$0,20 / 1M` tokens): **`$0,0300 USD`** (tres centavos de dólar por indexar todo el acervo normativo; re-indexación anual completa ≈ `$0,03 USD`).

### 4.2. Costo Variable por Consulta (Dos Escenarios Calibrados)

| Subetapa por Consulta | Supuesto Escenario Base (Típico) | Costo Base (USD) | Supuesto Escenario Conservador (Cota Alta) | Costo Cota Alta (USD) |
| :--- | :--- | :---: | :--- | :---: |
| **1. Embedding de consulta** (`gemini-embedding-2`) | `150` tok input (consulta reescrita) | `$0,000030` | `200` tok input | `$0,000040` |
| **2. Rewriter multiturno** (`gemini-3.1-flash-lite`) | `450` tok input / `120` tok output | `$0,000293` | `650` tok input / `180` tok output | `$0,000433` |
| **3. Generación RAG** (`gemini-4-hydrogen`, `low`) | `5500` tok input (system + 8 chunks + historial) / `850` tok output incl. thinking | `$0,014625` | `7000` tok input / `1100` tok output incl. thinking | `$0,018750` |
| **Total variable por consulta (Paid Tier)** | Suma de 3 subetapas sin caché implícito | **`$0,01495 USD`** *(~1,50 ¢)* | Suma de 3 subetapas sin caché implícito | **`$0,01922 USD`** *(~1,92 ¢)* |
| **Proyección por ciclo (`1500` consultas)** | Demanda diagnosticada en Anexo H | **`$22,42 USD`** | Demanda diagnosticada en Anexo H | **`$28,83 USD`** |

* **Efecto del *Implicit Context Caching*:** Dado que `prompts.ts` y los fragmentos más consultados (*Reglamento de Cobranza*, *Matrícula*) se repiten en ventanas consecutivas, el caché implícito de `gemini-4-hydrogen` (`$0,075 / 1M` frente a `$1,50 / 1M`, **95% menos** sobre la fracción cacheada) reduce adicionalmente el gasto real por debajo del Escenario Base.
* **Separación del costo de auditoría científica (`gpt-6.2-astra`):** El juez cruzado solo se utiliza *offline* durante las pruebas de tesis y no genera costo recurrente en producción. Evaluar `100` respuestas de comparación (50 *Dev* + 25 *Held-Out* en 3 vías) con ~`3500` input + `500` output tokens por llamada ronda apenas **`~$0,048 USD` por llamada** (~`$3,60–$6,00 USD` por tanda completa evaluada).

---

## 5. Proyección de Costo Total de Propiedad (TCO) de Producción

Integrando la tarifa fija verificada del VPS OVHcloud (`$78,66 USD/año`) y el consumo variable en *Paid Tier*:

| Horizonte Operativo | Infraestructura Fija (VPS OVHcloud) | Consumo Variable APIs (Base – Cota Alta) | Costo Total de Propiedad (TCO) | Costo Unitario por Consulta Resuelta |
| :--- | :---: | :---: | :---: | :---: |
| **Ciclo Académico (4 meses, `1500` consultas)** | `$26,22 USD` | `$22,42 – $28,83 USD` | **`$48,64 – $55,05 USD`** | **`$0,032 – $0,037 USD`** *(~S/ 0,12–0,14)* |
| **Operación Anual (12 meses, `3500` consultas)** | `$78,66 USD` | `$52,32 – $67,28 USD` | **`$130,98 – $145,94 USD`** | **`~$10,92 – $12,16 USD/mes`** totales |

> **Viabilidad económica institucional:** Por **`$10,92 – $12,16 USD` mensuales totales** (servidor + APIs con privacidad empresarial), la institución cubre automatización continua 24/7 para `~3500` consultas anuales, frente a costos superiores a `$300–$800 USD/mes` de instancias GPU dedicadas en la nube o la sobrecarga de horas-hombre en ventanillas y tickets tradicionales.

---

## 6. Resolución del *Trade-Off* *Green AI / Edge* vs. Fidelidad Normativa (Listo para Cap. 5 y Cap. 7)

Para responder directamente a la aparente contradicción metodológica entre la motivación *Green AI* de la Rama A y el despliegue final en la nube de la Rama B, se propone incorporar en **Capítulo 5 (Discusión)** y **Capítulo 7 (Trabajos Futuros)** la siguiente síntesis honesta:

1. **Refutación empírica del enfoque puramente paramétrico *Edge* (prioridad a la seguridad del estudiante):**
   Aunque el ajuste fino local de `Gemma-4 2B Q4_K_M` en Apple Silicon M4 operó con una huella energética acotada (~`29,5 Wh` en chip / ~`37,8 Wh` en toma eléctrica durante el entrenamiento), su desempeño fáctico en consultas institucionales privadas fue de apenas **`2,00%` tanto en *Dev* ($N = 50$) como en *Held-Out* ($N = 25$)**, con **`96,0%` de alucinaciones explícitas**. En trámites críticos (pagos, moras, matrículas y grados), **la eficiencia energética nunca puede justificar un `96%` de desinformación operativa**.
2. **Principios de *Green Software* conservados en la arquitectura productiva Sipán-STAIR:**
   Al optar por la nube, el diseño evitó deliberadamente modelos pesados (*flagship*) de alto costo energético y monetario (como `gemini-4-carbon`, `$2/$10`, o `gemini-4-neon`, `$3/$15`) y conservó cuatro decisiones de sobriedad computacional:
   * **VPS compartido ultracompacto (`2 vCores / 4 GB RAM` a `$6,56/mes`)** sin GPU dedicada encendida `24/7`.
   * **Poda heurística sub-milisegundo (`routeQueryToToCBranches`)** sin llamadas LLM previas para enrutamiento ToC.
   * **Índice exacto en RAM (`Float32Array` + BM25)** sin lecturas vectoriales repetitivas en disco/red.
   * **Generador ligero con razonamiento acotado (`gemini-4-hydrogen`, `thinking_level='low'`) y rewriter compacto (`gemini-3.1-flash-lite`)**.
3. **Limitación declarada y evolución futura (Capítulo 7):**
   Se reconoce explícitamente como limitación del paradigma *cloud* la **opacidad energética de las APIs comerciales** (*black-box emissions*, Schwartz et al., 2020), dado que los proveedores no exponen telemetría en vatios-hora por inferencia. Como línea futura directa se propone acoplar **`Gemma-4 2B/4B local` como generador sobre los fragmentos ya recuperados por Sipán-STAIR RAG**, evaluando mediante diseño factorial $2 \times 2$ si un modelo compacto local **anclado por RAG** alcanza exactitud comparable (`> 65–70%`) recuperando simultáneamente la soberanía energética y privacidad local.
