# Control de Ablación *Ceteris Paribus* (3 Vías)

## Matriz Comparativa Global — Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)

| Métrica / Dimensión | Rama A: Gemma-4 2B FT | Control: `gemini-4-hydrogen` Sin RAG | Rama B: Sipán-STAIR RAG (`gemini-4-hydrogen`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 25 | 25 | 25 | - |
| **Correctas (C - 1.0 pt)** | 0 (0.0%) | 1 (4.0%) | 13 (52.0%) | +48.0% |
| **Parciales (P - 0.5 pt)** | 1 (4.0%) | 2 (8.0%) | 8 (32.0%) | +24.0% |
| **Incorrectas (I - 0.0 pt)** | 24 (96.0%) | 22 (88.0%) | 4 (16.0%) | -72.0% |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 24/25 (96.0%) | 11/25 (44.0%) | 4/25 (16.0%) | -7 casos |
| **Exactitud Monoturno (17)** | 0.00% | 11.76% | 61.76% | +50.00 pp |
| **Exactitud Multiturno (8)** | 6.25% | 0.00% | 81.25% | +81.25 pp |
| **Exactitud Global Ponderada (%)** | **2.00%** | **8.00%** | **68.00%** | **+60.00 pp** |
| **Latencia Media por Consulta** | 12.06 s | 5.96 s | 12.63 s | +6.68 s |

## Desglose por Módulo Académico

| Módulo Académico (n) | Rama A (FT) | Control (`gemini-4-hydrogen` Sin RAG) | Rama B (RAG) | Aporte Neto RAG |
| :--- | :---: | :---: | :---: | :---: |
| **Matrícula y Registros** (5) | 10.00% | 0.00% | 80.00% | +80.00 pp |
| **Campus Virtual y Aprendizaje** (5) | 0.00% | 30.00% | 80.00% | +50.00 pp |
| **Pagos y Cobranzas** (5) | 0.00% | 0.00% | 30.00% | +30.00 pp |
| **Biblioteca Virtual** (5) | 0.00% | 10.00% | 70.00% | +60.00 pp |
| **Normativa y Trámites** (5) | 0.00% | 0.00% | 80.00% | +80.00 pp |

## Descomposición Matemática *Ceteris Paribus*

- **Brecha arquitectónica total (Rama B vs Rama A)**: `+66.00 pp` (`68.00%` vs `2.00%`).
- **Efecto aislado de capacidad del modelo base sin RAG (`gemini-4-hydrogen` Zero-Shot vs Rama A)**: `+6.00 pp` (`8.00%` vs `2.00%`).
- **Aporte causal aislado del mecanismo Sipán-STAIR RAG sobre exactamente el mismo modelo base (`gemini-4-hydrogen`)**: **`+60.00 pp`** (`68.00%` vs `8.00%`).
