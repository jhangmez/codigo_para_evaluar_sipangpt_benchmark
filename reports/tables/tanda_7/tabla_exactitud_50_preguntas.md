# Capítulo V: Resultados y Evaluación del Benchmark

## Tabla V.1: Matriz Comparativa de Desempeño - Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 50 | 50 | - |
| **Respuestas Correctas (C - 1.0 pt)** | 0 (0.0%) | 17 (34.0%) | +34.0% |
| **Respuestas Parciales (P - 0.5 pt)** | 2 (4.0%) | 23 (46.0%) | +42.0% |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 48 (96.0%) | 10 (20.0%) | -76.0% |
| **Porcentaje Global de Exactitud** | **2.00%** | **57.00%** | **+55.00%** |
| **Latencia Media por Consulta** | 11277.12 ms | 10424.95 ms | -852.17 ms |

---

### Resumen Técnico y Discusión de los Resultados

1. **Exactitud y Reducción de Alucinaciones:**
   En la evaluación con el **Juez LLM Independiente gpt-6.2-astra (Evaluación Ciega, Azure OpenAI)**, la arquitectura **Sipán-STAIR (RAG)** alcanza un **57.00%** de exactitud frente al **2.00%** de **Gemma-4 Fine-Tuned**, lo que representa una ventaja neta de **+55.00%** de fidelidad fáctica gracias al anclaje en el contexto documental institucional verificado.

2. **Análisis de Latencia e Inferencia:**
   El modelo Fine-Tuned procesa respuestas en una media de **11277.12 ms**, mientras que Sipán-STAIR registra **10424.95 ms**, demostrando la alta eficiencia del motor RAG con reranking semántico y streaming de respuestas bajo condiciones óptimas de red.
