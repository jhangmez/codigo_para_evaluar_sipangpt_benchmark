# Capítulo V: Resultados y Evaluación del Benchmark

## Tabla V.1: Matriz Comparativa de Desempeño - Juez LLM Independiente gpt-6.2-astra (Azure OpenAI; Zheng et al., 2023; Gu et al., 2026)

| Métrica / Dimensión de Evaluación | Gemma-4 Fine-Tuned (LoRA) | Sipán-STAIR (RAG Architecture) | Diferencia (%) |
| :--- | :---: | :---: | :---: |
| **Total de Casos Evaluados** | 50 | 50 | - |
| **Respuestas Correctas (C - 1.0 pt)** | 1 (2.0%) | 5 (10.0%) | +8.0% |
| **Respuestas Parciales (P - 0.5 pt)** | 0 (0.0%) | 28 (56.0%) | +56.0% |
| **Respuestas Incorrectas / Alucinaciones (I - 0.0 pt)** | 49 (98.0%) | 17 (34.0%) | -64.0% |
| **Porcentaje Global de Exactitud** | **2.00%** | **38.00%** | **+36.00%** |
| **Latencia Media por Consulta** | 13638.37 ms | 12086.27 ms | -1552.10 ms |

---

### Resumen Técnico y Discusión de los Resultados

1. **Exactitud y Reducción de Alucinaciones:**
   En la evaluación con el **Juez LLM Independiente gpt-6.2-astra (Evaluación Ciega, Azure OpenAI)**, la arquitectura **Sipán-STAIR (RAG)** alcanza un **38.00%** de exactitud frente al **2.00%** de **Gemma-4 Fine-Tuned**, lo que representa una ventaja neta de **+36.00%** de fidelidad fáctica gracias al anclaje en el contexto documental institucional verificado.

2. **Análisis de Latencia e Inferencia:**
   El modelo Fine-Tuned procesa respuestas en una media de **13638.37 ms**, mientras que Sipán-STAIR registra **12086.27 ms**, demostrando la alta eficiencia del motor RAG con reranking semántico y streaming de respuestas bajo condiciones óptimas de red.
