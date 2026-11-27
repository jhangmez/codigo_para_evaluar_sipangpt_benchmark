# Control de Ablación *Ceteris Paribus* (3 Vías)

## Matriz Comparativa Global — Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)

| Métrica / Dimensión | Rama A: Gemma-4 2B FT | Control: `gemini-4-hydrogen` Sin RAG | Rama B: Sipán-STAIR RAG (`gemini-4-hydrogen`) | Aporte Neto RAG (*ceteris paribus*) |
| :--- | :---: | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 50 | 50 | 50 | - |
| **Correctas (C - 1.0 pt)** | 0 (0.0%) | 1 (2.0%) | 32 (64.0%) | +62.0% |
| **Parciales (P - 0.5 pt)** | 2 (4.0%) | 9 (18.0%) | 13 (26.0%) | +8.0% |
| **Incorrectas (I - 0.0 pt)** | 48 (96.0%) | 40 (80.0%) | 5 (10.0%) | -70.0% |
| **Alucinaciones Explícitas (`alucinacion_detectada`)** | 48/50 (96.0%) | 30/50 (60.0%) | 4/50 (8.0%) | -26 casos |
| **Exactitud Monoturno (34)** | 1.47% | 11.76% | 70.59% | +58.82 pp |
| **Exactitud Multiturno (16)** | 3.12% | 9.38% | 90.62% | +81.25 pp |
| **Exactitud Global Ponderada (%)** | **2.00%** | **11.00%** | **77.00%** | **+66.00 pp** |
| **Latencia Media por Consulta** | 11.28 s | 6.29 s | 12.46 s | +6.16 s |

## Desglose por Módulo Académico

| Módulo Académico (n) | Rama A (FT) | Control (`gemini-4-hydrogen` Sin RAG) | Rama B (RAG) | Aporte Neto RAG |
| :--- | :---: | :---: | :---: | :---: |
| **Matrícula y Registros** (10) | 5.00% | 10.00% | 75.00% | +65.00 pp |
| **Campus Virtual y Aprendizaje** (14) | 0.00% | 14.29% | 75.00% | +60.71 pp |
| **Pagos y Cobranzas** (12) | 4.17% | 8.33% | 79.17% | +70.83 pp |
| **Biblioteca Virtual** (8) | 0.00% | 6.25% | 62.50% | +56.25 pp |
| **Normativa y Trámites** (6) | 0.00% | 16.67% | 100.00% | +83.33 pp |

## Descomposición Matemática *Ceteris Paribus*

- **Brecha arquitectónica total (Rama B vs Rama A)**: `+75.00 pp` (`77.00%` vs `2.00%`).
- **Efecto aislado de capacidad del modelo base sin RAG (`gemini-4-hydrogen` Zero-Shot vs Rama A)**: `+9.00 pp` (`11.00%` vs `2.00%`).
- **Aporte causal aislado del mecanismo Sipán-STAIR RAG sobre exactamente el mismo modelo base (`gemini-4-hydrogen`)**: **`+66.00 pp`** (`77.00%` vs `11.00%`).
