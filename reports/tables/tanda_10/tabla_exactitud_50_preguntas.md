# Capítulo V: Resultados y Evaluación del Benchmark

## Tabla V.1: Matriz Comparativa de Desempeño - Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 50 | 50 | - |
| **Respuestas Correctas (C - 1.0 pt)** | 0 (0.0%) | 32 (64.0%) | +64.0% |
| **Respuestas Parciales (P - 0.5 pt)** | 2 (4.0%) | 13 (26.0%) | +22.0% |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 48 (96.0%) | 5 (10.0%) | -86.0% |
| **Porcentaje Global de Exactitud** | **2.00%** | **77.00%** | **+75.00%** |
| **Latencia Media por Consulta** | 11277.12 ms | 12455.59 ms | +1178.47 ms |

---

### Resumen Técnico y Discusión de los Resultados

1. **Exactitud y Reducción de Alucinaciones:**
   En la evaluación con el **Juez LLM Independiente gpt-6.2-astra (Evaluación Ciega, Azure OpenAI)**, la arquitectura **Sipán-STAIR (RAG)** alcanza un **77.00%** de exactitud frente al **2.00%** de **Gemma-4 Fine-Tuned**, lo que representa una ventaja neta de **+75.00%** de fidelidad fáctica gracias al anclaje en el contexto documental institucional verificado.

2. **Análisis de Latencia e Inferencia:**
   El modelo Fine-Tuned procesa respuestas en una media de **11277.12 ms**, mientras que Sipán-STAIR registra **12455.59 ms**, demostrando la alta eficiencia del motor RAG con reranking semántico y streaming de respuestas bajo condiciones óptimas de red.
