# Planilla Ciega de Evaluación Humana — _Held-Out_ Sipán-STAIR RAG ($N = 25$) — Tesista 1 (`tesista_1`)

> **Evaluador asignado:** **Tesista 1** (`tesista_1`)  
> **Propósito (Meta-evaluación — Punto 3.2):** Validar la confiabilidad del juez automático (`gpt-6.2-astra`) mediante concordancia entre **dos evaluadores humanos independientes** y el juez LLM directamente sobre el sistema protagonista (**Sipán-STAIR RAG**, conjunto _Held-Out_ virgen de 25 casos), conforme a Zheng et al. (2023) y Gu et al. (2026).  
> **Protocolo ciego:** Esta planilla **NO incluye** los veredictos ni análisis de `gpt-6.2-astra`, ni las respuestas del otro evaluador. Califica cada caso únicamente contrastando la respuesta generada por Sipán-STAIR RAG frente a la **Respuesta Oficial de Referencia (_Ground Truth_)**.

---

## Cómo llenar esta planilla (Instrucciones)

1. **No abras** `heldout_judge_cache.json`, `matriz_heldout_ciego.xlsx` ni la planilla del otro evaluador antes de terminar (para evitar sesgo de anclaje).
2. Revisa cada uno de los **25 casos** en la sección [Detalle de los 25 Casos](#detalle-de-los-25-casos) (en los multiturno, lee el historial previo y evalúa la respuesta frente al turno final).
3. Marca exactamente **una `[X]`** (cambiando `[ ]` por `[X]`) en una de las 3 columnas (`C`, `P` o `I`) bajo estos criterios:

| Código  | Significado                       | Puntaje | Criterio estricto de calificación                                                                                                                                                                                      |
| :-----: | :-------------------------------- | :-----: | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`C`** | **Correcta**                      |  `1.0`  | Cubre todos los pasos indispensables y datos fácticos exactos (montos, plazos, artículos, botones/rutas) del _Ground Truth_ sin contradecirlo. Variaciones de redacción o citas/pasos previos compatibles son válidos. |
| **`P`** | **Parcial**                       |  `0.5`  | La orientación general es correcta y útil, pero omite un paso esencial, requisito clave o botón obligatorio, o tiene una imprecisión menor sin inducir a un error operativo grave ni contradecir el _Ground Truth_.    |
| **`I`** | **Incorrecta / Incompleta grave** |  `0.0`  | Contradice datos fácticos del _Ground Truth_ (montos, plazos, rutas), inventa pasos o normas incompatibles que inducen a error al estudiante, o no resuelve la consulta.                                               |

4. Puedes marcar `[X]` en la **Tabla Maestra** de abajo o en la tabla individual al pie de cada caso. Cuando ambos evaluadores (`tesista_1` y `tesista_2`) terminen las 25 filas, avísame para calcular automáticamente el **acuerdo humano–humano**, el **% de acuerdo frente a `gpt-6.2-astra`**, la **matriz de confusión 3×3** y el **Kappa de Cohen ($\kappa$)**.

---

## Tabla Maestra de Calificación Manual ($N = 25$) — Tesista 1

|   #    | Caso y Módulo (clic para ir al detalle)                                                                                                                 | C (1.0) | P (0.5) | I (0.0) | Observaciones / Alucinación (opcional) |
| :----: | :------------------------------------------------------------------------------------------------------------------------------------------------------ | :-----: | :-----: | :-----: | :------------------------------------- |
| **1** | [Matrícula y Registros (monoturno) — Buenas tardes, interrumpí mis estudios en la USS durante ocho semestres consecutivos sin tra...](#caso-1)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **2** | [Matrícula y Registros (monoturno) — Hola, quisiera llevar créditos adicionales este ciclo mediante matrícula excepcional. ¿Cuánt...](#caso-2)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **3** | [Matrícula y Registros (multiturno) — Sí, ya hice clic en Confirmar Matrícula y me aparecen Aceptar, Cancelar y Reiniciar Registro...](#caso-3)       |   [X]   |   [ ]   |   [ ]   |                                        |
| **4** | [Matrícula y Registros (monoturno) — Estimados, quiero saber la diferencia normativa entre solicitar retiro del semestre académic...](#caso-4)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **5** | [Matrícula y Registros (multiturno) — Sí, ya ubiqué mi taller de fútbol y estoy por hacer clic en Seleccionar. ¿Qué opciones exact...](#caso-5)       |   [X]   |   [ ]   |   [ ]   |                                        |
| **6** | [Campus Virtual y Aprendizaje (monoturno) — Hola, como docente deseo realizar encuestas interactivas en vivo durante mi clase por Zoom....](#caso-6)  |   [X]   |   [ ]   |   [ ]   |                                        |
| **7** | [Campus Virtual y Aprendizaje (monoturno) — Estimado SipánGPT, ya creé mis grupos en el Aula Virtual y ahora necesito que los propios al...](#caso-7) |   [ ]   |   [X]   |   [ ]   |                                        |
| **8** | [Campus Virtual y Aprendizaje (multiturno) — Sí, acabo de abrir el enlace del mensaje y me pide escribir la nueva contraseña. ¿Cuánto tie...](#caso-8) |   [X]   |   [ ]   |   [ ]   |                                        |
| **9** | [Campus Virtual y Aprendizaje (monoturno) — Hola SipánGPT, quiero revisar el porcentaje de similitud de mi trabajo académico en Google D...](#caso-9) |   [X]   |   [ ]   |   [ ]   |                                        |
| **10** | [Campus Virtual y Aprendizaje (multiturno) — Sí, ya acepté la Declaración Jurada y estoy viendo el formulario. ¿Qué campos exactos debo c...](#caso-10) |   [X]   |   [ ]   |   [ ]   |                                        |
| **11** | [Pagos y Cobranzas (monoturno) — Hola, quiero pagar todo mi semestre por adelantado al contado para acceder al descuento. ¿Qu...](#caso-11)           |   [X]   |   [ ]   |   [ ]   |                                        |
| **12** | [Pagos y Cobranzas (monoturno) — Estimados, este ciclo voy a llevar pocos cursos y quiero programar el pago de mi pensión por...](#caso-12)           |   [X]   |   [ ]   |   [ ]   |                                        |
| **13** | [Pagos y Cobranzas (monoturno) — Buenas tardes, tengo dos dudas sobre cobranzas: ¿hasta qué monto puedo pagar en efectivo dir...](#caso-13)           |   [ ]   |   [X]   |   [ ]   |                                        |
| **14** | [Pagos y Cobranzas (multiturno) — Sí, estoy en el mismo ciclo académico actual. ¿Por qué ruta exacta del Campus Virtual ingres...](#caso-14)          |   [X]   |   [ ]   |   [ ]   |                                        |
| **15** | [Pagos y Cobranzas (monoturno) — Hola, quisiera saber desde qué momento exacto se calcula el interés moratorio por una pensió...](#caso-15)           |   [ ]   |   [X]   |   [ ]   |                                        |
| **16** | [Biblioteca Virtual (monoturno) — Buenos días, ya ejecuté una búsqueda de libros en el Catálogo en Línea y estoy viendo la tab...](#caso-16)          |   [ ]   |   [X]   |   [ ]   |                                        |
| **17** | [Biblioteca Virtual (monoturno) — Hola SipánGPT, voy a usar la base de datos ScienceDirect desde la Biblioteca Digital de la U...](#caso-17)          |   [X]   |   [ ]   |   [ ]   |                                        |
| **18** | [Biblioteca Virtual (multiturno) — Sí, ya estoy dentro de la pantalla de Bienvenida del Catálogo Online. ¿Para qué sirve exacta...](#caso-18)         |   [X]   |   [ ]   |   [ ]   |                                        |
| **19** | [Biblioteca Virtual (monoturno) — Buenas tardes, al intentar matricularme en línea me aparece el bloque 'Centro de Información...](#caso-19)          |   [X]   |   [ ]   |   [ ]   |                                        |
| **20** | [Biblioteca Virtual (multiturno) — Sí, ya tengo abiertas ambas plataformas. ¿Cuál es el nombre exacto del filtro lateral en Eur...](#caso-20)         |   [X]   |   [ ]   |   [ ]   |                                        |
| **21** | [Normativa y Trámites (monoturno) — Buenos días, lamentablemente sufrí el robo de mi diploma de título profesional y quiero soli...](#caso-21)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **22** | [Normativa y Trámites (monoturno) — Estimados, ya obtuve el dictamen de expedito para sustentar mi tesis. ¿Cuál es el plazo máxi...](#caso-22)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **23** | [Normativa y Trámites (monoturno) — Hola, estudio en pregrado y estoy pensando pedir un traslado interno a otra carrera dentro d...](#caso-23)        |   [X]   |   [ ]   |   [ ]   |                                        |
| **24** | [Normativa y Trámites (multiturno) — Sí, ya curso pregrado y estoy en el tercio superior con promedio aprobatorio. ¿La Beca Total...](#caso-24)       |   [X]   |   [ ]   |   [ ]   |                                        |
| **25** | [Normativa y Trámites (monoturno) — Hola SipánGPT, según el Régimen Disciplinario del Reglamento del Estudiante, ¿en qué categor...](#caso-25)        |   [ ]   |   [X]   |   [ ]   |                                        |

---

## Detalle de los 25 Casos

### Caso #1

- **Módulo:** Matrícula y Registros | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Matrícula 2025 (Título VI, Artículos 35° y 36°)

**Pregunta del usuario:**

> Buenas tardes, interrumpí mis estudios en la USS durante ocho semestres consecutivos sin tramitar reserva de matrícula y quiero retomar mi carrera. ¿Qué trámite exacto debo realizar, qué condición me asigna el sistema al registrarlo y quién evalúa mi adecuación curricular?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los artículos 35° y 36° del Reglamento de Matrícula (PP1-RE.03), cuando la interrupción de estudios supera los seis (6) semestres académicos debes solicitar formalmente tu **reincorporación** a través del **Campus Virtual**.
>
> Al registrar la solicitud:
>
> 1. El sistema asignará automáticamente la condición de **“vigente”** al solicitante.
> 2. Debido al tiempo transcurrido, deberás someterte al proceso de **adecuación al plan de estudios vigente**.
> 3. La evaluación de continuidad académica la realiza tu **Director de Escuela** (salvo disposición diferente), y la **Dirección de Registros Académicos** ejecuta la adecuación usando la tabla de equivalencias del plan curricular vigente según el ciclo a cursar y la carga académica del programa.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento de Matrícula (Título VI, Artículo 35° y Artículo 36°)**, al haber interrumpido tus estudios por un periodo superior a seis semestres académicos (ocho semestres), te corresponde lo siguiente:
>
> 1. **Trámite exacto a realizar:**
>    Debes solicitar formalmente tu **reincorporación** a la Universidad registrando tu solicitud a través del **Campus Virtual**.
> 2. **Condición que asigna el sistema:**
>    Una vez registrada la solicitud, el sistema te asignará automáticamente la condición de **“vigente”**.
> 3. **Evaluación de la adecuación curricular:**
>    - Debido al tiempo transcurrido, deberás someterte al proceso de adecuación al plan de estudios vigente. Salvo disposición diferente, esta evaluación de continuidad académica es realizada por tu **Director de escuela**.
>    - Posteriormente, conforme al **Artículo 36°**, la **Dirección de Registros Académicos** ejecuta dicha adecuación a pedido del director de escuela, tomando en cuenta la tabla de equivalencias del plan curricular vigente según el ciclo a cursar y la programación de la carga académica de tu programa de estudios.
>
> Para cualquier consulta adicional sobre el registro de tu solicitud en el **Campus Virtual**, puedes comunicarte con los canales oficiales de atención a través de **informes@uss.edu.pe**.

| Caso #1 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :--------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Matrícula y Registros`)**      |   [X]   |   [ ]   |   [ ]   |

---

### Caso #2

- **Módulo:** Matrícula y Registros | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Matrícula 2025 (Título IV, Capítulo III, Artículo 25°)

**Pregunta del usuario:**

> Hola, quisiera llevar créditos adicionales este ciclo mediante matrícula excepcional. ¿Cuántos créditos extra puedo solicitar como máximo, qué promedio ponderado acumulado mínimo necesito en pregrado (y si varía en Ciencias de la Salud) o en posgrado, y qué pagos requiere?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme al artículo 25° del Reglamento de Matrícula (PP1-RE.03), la **matrícula excepcional** permite registrar hasta un máximo de **4 créditos adicionales** a los permitidos en una matrícula regular, siempre que cumplas con:
>
> 1. **Promedio ponderado acumulado mínimo en pregrado:** **15** para programas adscritos a la **Facultad de Ciencias de la Salud**, y **14** en el resto de programas de pregrado hasta el último semestre estudiado.
> 2. **Nota mínima para posgrado:** **15**.
> 3. **Permanencia:** La matrícula excepcional no modifica el tiempo mínimo de permanencia exigido por la Ley Universitaria.
> 4. **Pagos:** Debes cancelar las tasas correspondientes a la **tramitación y registro** de la matrícula excepcional.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento de Matrícula (Título IV, Artículo 25°)** y al **Reglamento de Cobranza** de la Universidad Señor de Sipán, las condiciones para acceder a la matrícula excepcional (créditos adicionales) son las siguientes:
>
> ### 1. Máximo de créditos adicionales
>
> - Puedes solicitar hasta un máximo de **4 créditos adicionales** a los permitidos en una matrícula regular.
> - Ten en cuenta que la matrícula excepcional no modifica el tiempo mínimo de permanencia en el programa de estudios exigido por la Ley Universitaria.
>
> ### 2. Promedio ponderado acumulado mínimo
>
> - **Pregrado – Facultad de Ciencias de la Salud:** Promedio ponderado acumulado mínimo de **15** hasta el último semestre estudiado.
> - **Pregrado – Resto de programas de estudios:** Promedio ponderado acumulado mínimo de **14**.
> - **Posgrado:** Nota mínima de **15**.
>
> ### 3. Pagos requeridos
>
> - **Tasas de trámite y registro:** Debes realizar el pago de las tasas correspondientes a la tramitación y registro de la matrícula excepcional.
> - **Costo por crédito adicional (Pregrado):** Según el Tarifario de Servicios Educativos del **Reglamento de Cobranza**, el costo por cada crédito adicional varía de acuerdo con el programa de estudios:
>   - **S/ 150:** Administración, Administración y Marketing, Administración y Emprendimiento, Ciencias de la Comunicación, Contabilidad, Contabilidad y Finanzas, Trabajo Social, Administración de Negocios Internacionales, y Gastronomía y Gestión Empresarial.
>   - **S/ 160:** Arquitectura, Arquitectura y Diseño de Interiores, Ingeniería Civil, Ingeniería de Software, Ingeniería Agroindustrial e Industrias Alimentarias, Ingeniería de Sistemas e Informática, Ingeniería Industrial, Ingeniería Mecánica Eléctrica, Derecho, Artes y Diseño Gráfico, y Psicología.
>   - **S/ 170:** Tecnología Médica (Esp. Terapia Física y Rehabilitación / Análisis Clínicos / Rehabilitación - Presencial).
>   - **S/ 190:** Enfermería Presencial.
>   - **S/ 250:** Estomatología Presencial.
>   - **S/ 490:** Medicina Presencial.
>
> _(Nota: De acuerdo con el Manual de Usuario: Matrícula en Línea, si cumples con los requisitos establecidos, el sistema te permitirá seleccionar los créditos adicionales durante tu registro y programará automáticamente los pagos correspondientes)._
>
> Para consultas específicas sobre tu estado académico o validaciones previas a tu registro, puedes comunicarte a través del **Campus Virtual** o escribir a **informes@uss.edu.pe**.

| Caso #2 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :--------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Matrícula y Registros`)**      |   [X]   |   [ ]   |   [ ]   |

---

### Caso #3

- **Módulo:** Matrícula y Registros | **Tipo:** multiturno | **Fuente oficial:** Manual de Usuario: Matrícula en Línea 2026 (Sección 4.4.2 — Cruce de Horario)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Hola, estoy en la Segunda Etapa de matrícula después de registrar mi curso integrado de Medicina Humana, pero al intentar agregar otro curso me sale un aviso de cruce de horario y además veo el botón 'Reiniciar Registro'. ¿Qué debo hacer si el cruce continúa?
>
> Asistente: En la Segunda Etapa de matrícula para Medicina Humana el sistema bloquea automáticamente cualquier asignatura cuyo horario se cruce con tu curso integrado ya registrado. Antes de indicarte cómo usar el control de reinicio, ¿ya pulsaste **Confirmar Matrícula** y estás visualizando las opciones **Aceptar**, **Cancelar** y **Reiniciar Registro** en pantalla?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya hice clic en Confirmar Matrícula y me aparecen Aceptar, Cancelar y Reiniciar Registro. ¿Qué ocurre exactamente si presiono Reiniciar Registro?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según la sección **Cruce de Horario** del Manual de Matrícula en Línea:
>
> 1. Si el cruce de horario persiste y no te permite registrar el curso deseado, debes **apersonarte a tu Escuela Profesional** para recibir la asesoría correspondiente.
> 2. Si decides presionar el botón **REINICIAR REGISTRO**, el sistema eliminará de manera automática tanto el registro de tu matrícula en el **curso integrado (Primera Etapa)** como el registro de tus demás cursos de la **Segunda Etapa**, por lo que tendrás que volver a la opción **Listar Cursos** para iniciar todo el proceso.
> 3. En cambio, si tu matrícula ya está correcta sin cruces, debes hacer clic en **ACEPTAR** para confirmar todas las etapas y generar/imprimir tu Ficha de Matrícula.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Manual de Usuario: Matrícula en Línea** (Sección 4.4 Registro de Cursos Curriculares), esto es lo que ocurre si presionas **Reiniciar Registro** y cómo proceder ante el cruce de horario:
>
> ### 1. ¿Qué ocurre al presionar **Reiniciar Registro**?
>
> - **Eliminación total del registro:** De manera automática se eliminará por completo el registro de tu matrícula en todas sus etapas, es decir, tanto el **curso integrado** registrado en la Primera Etapa como los demás cursos registrados en la Segunda Etapa.
> - **Cómo continuar después:** Si decides reiniciar, deberás dirigirte nuevamente al botón **Listar Cursos** (dentro de `CREAR FICHA DE MATRICULA`) para volver a realizar todo el proceso de matrícula desde la Primera Etapa.
>
> _(Nota: Si no deseas perder tu registro actual, puedes elegir **Cancelar** para cerrar esa ventana sin confirmar ni eliminar tu matrícula)._
>
> ---
>
> ### 2. ¿Qué hacer si el cruce de horario continúa?
>
> - De acuerdo con el **Reglamento de Matrícula** (Título IV, **Artículo 20°**), por ningún motivo es aceptable el registro de matrícula con cruce de horario; por ello, el sistema muestra la ventana `EXISTE CRUCE DE HORARIO` e impide agregar la asignatura.
> - Según el **Manual de Usuario: Matrícula en Línea**, si el cruce de horario persiste y no te permite registrar tus cursos, debes **apersonarte a tu Escuela Profesional** (Escuela de Medicina Humana) para recibir la asesoría correspondiente.
>
> Para consultas adicionales sobre tu caso particular, también puedes comunicarte a través de **informes@uss.edu.pe**.

| Caso #3 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :--------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Matrícula y Registros`)**      |   [X]   |   [ ]   |   [ ]   |

---

### Caso #4

- **Módulo:** Matrícula y Registros | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Matrícula 2025 (Título VIII, Artículos 40° y 41°)

**Pregunta del usuario:**

> Estimados, quiero saber la diferencia normativa entre solicitar retiro del semestre académico y solicitar retiro definitivo de la Universidad: ¿dónde se presentan, en qué plazo aplica el retiro del semestre y qué verificaciones exige el retiro definitivo si ya tengo ficha de matrícula?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los artículos 40° y 41° del Reglamento de Matrícula (PP1-RE.03), ambos trámites se presentan ante tu **Facultad o Dirección de la Escuela de Posgrado**, con estas condiciones:
>
> 1. **Retiro del semestre académico (Art. 40°):** Procede cuando cuentas con Ficha de Matrícula y presentas la solicitud **dentro del plazo establecido en el cronograma académico para el registro de matrícula regular o extemporánea**. Luego de ser atendido, puedes solicitar a la **Gerencia General** la evaluación de devolución y/o anulación de las tasas administrativas.
> 2. **Retiro definitivo de la Universidad (Art. 41°):** Requiere exponer y sustentar las razones, y solo se admite previa verificación de **no adeudo económico** y de no tener pendiente la devolución de **material bibliográfico, equipos o instrumentos** prestados por el Centro de Información o laboratorios, gabinetes o talleres. Si cuentas con Ficha de Matrícula y presentas el retiro definitivo **fuera del plazo** del retiro de semestre, el registro definitivo se efectuará **una vez finalizado el semestre académico**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Reglamento de Matrícula** (Título VIII: _Del Retiro de Estudios_, Artículos 40° y 41°), las diferencias normativas entre ambos trámites son las siguientes:
>
> ### 1. Retiro del semestre académico (Artículo 40°)
>
> - **Dónde se presenta:** En tu **Facultad** (pregrado) o en la **Dirección de la Escuela de posgrado** (posgrado), según corresponda.
> - **Plazo y requisito:** Aplica únicamente si cuentas con **Ficha de matrícula** y presentas la solicitud **dentro del plazo establecido en el cronograma académico para el registro de matrícula regular o extemporánea**.
> - **Gestión posterior:** Una vez atendido el retiro del semestre, puedes solicitar a la **Gerencia General** que evalúe la devolución y/o anulación de la programación de las tasas administrativas.
>
> ### 2. Retiro definitivo de la Universidad (Artículo 41°)
>
> - **Dónde se presenta:** En tu **Facultad** o en la **Dirección de la Escuela de posgrado**, exponiendo y sustentando los motivos de tu solicitud.
> - **Verificaciones previas exigidas:** Para admitir el trámite se verifica que no tengas adeudos de ningún tipo:
>   - **Económico.**
>   - **Material bibliográfico, equipos o instrumentos** entregados en calidad de préstamo por el **Centro de información** o utilizados en actividades de **laboratorios, gabinetes o talleres**.
> - **Efecto si ya cuentas con Ficha de matrícula:** Si ya tienes **Ficha de matrícula** y estás **fuera del plazo establecido para el retiro de semestre**, el registro del retiro definitivo se efectuará **una vez finalizado el semestre académico**.
>
> Para consultas adicionales sobre tu caso particular, puedes comunicarte con los canales oficiales de atención en **informes@uss.edu.pe** o a través de tu Campus Virtual.

| Caso #4 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :--------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Matrícula y Registros`)**      |   [X]   |   [ ]   |   [ ]   |

---

### Caso #5

- **Módulo:** Matrícula y Registros | **Tipo:** multiturno | **Fuente oficial:** Manual de Usuario: Sistema de Registros Académicos 2025 (Secciones 4.2.6 y 4.2.10)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Buenas tardes, me inscribí voluntariamente en un taller deportivo dentro de mi matrícula y quiero revisar mi asistencia y el sílabo de ese taller desde el Sistema de Registros Académicos en el Campus Virtual. ¿En qué sección del menú aparece?
>
> Asistente: Para revisar la información de los talleres voluntarios inscritos en tu matrícula debes ingresar en el menú lateral a la sección **ACTIVIDADES INTEGRADORAS**, donde verás la tabla con Código, Grupo, Curso, Sección y el botón **Seleccionar**. ¿Ya ubicaste tu taller y pulsaste en **Seleccionar**?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya ubiqué mi taller de fútbol y estoy por hacer clic en Seleccionar. ¿Qué opciones exactas se despliegan en ese menú flotante?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Al hacer clic en **Seleccionar** sobre el taller en **ACTIVIDADES INTEGRADORAS**, el sistema despliega el **Menu Cursos Act. Integradoras** con cinco opciones:
>
> 1. **Asistencia a Clases**
> 2. **Consultas**
> 3. **Mis Notas**
> 4. **Ver Sílabo**
> 5. **Cerrar**
>
> Desde allí puedes consultar directamente tanto tu control de asistencia como el sílabo curricular del taller.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el _Manual de Usuario: Sistema de Registros Académicos Orientado al Estudiante y Egresado_ (sección **4.2.6 Actividades Integradoras**), al hacer clic en **Seleccionar** se desplegará el menú **Menu Cursos Act. Integradoras** con las siguientes opciones exactas:
>
> - **Asistencia a Clases**
> - **Consultas**
> - **Mis Notas**
> - **Ver Sílabo**
> - **Cerrar**
>
> Para lo que necesitas revisar, deberás seleccionar **Asistencia a Clases** o **Ver Sílabo** según corresponda.

| Caso #5 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :--------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Matrícula y Registros`)**      |   [X]   |   [ ]   |   [ ]   |

---

### Caso #6

- **Módulo:** Campus Virtual y Aprendizaje | **Tipo:** monoturno | **Fuente oficial:** Manual de Usuario: Sistema de Videoconferencia Zoom - Docente (Sección 4.13 Activar Votación en ZOOM)

**Pregunta del usuario:**

> Hola, como docente deseo realizar encuestas interactivas en vivo durante mi clase por Zoom. ¿Qué ajuste previo debo habilitar en mi cuenta de Zoom, dónde pulso dentro de la reunión y qué campos se completan en el formulario web para guardar la votación?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme a la sección **4.13. Activar Votación en ZOOM** del Manual de Videoconferencia Zoom para Docentes:
>
> 1. **Activación previa:** Ingresa a tu cuenta Zoom, ubica la opción **En la reunión (básico)** y actívala.
> 2. **Dentro de la reunión:** Haz clic en el botón **VOTACIONES** de la barra emergente inferior y luego en **Añadir una pregunta** en la ventana flotante.
> 3. **En el formulario web que se abre:**
>    - Ingresa un título en **Introduzca un título para esta votación**.
>    - Marca la casilla **¿Anónimo?** si deseas confidencialidad.
>    - Escribe la pregunta y elige el tipo: **Opción única** u **Opción múltiple**.
>    - Completa las alternativas de respuesta y, si requieres más preguntas, usa **Añadir una pregunta**.
>    - Finaliza haciendo clic en **Guardar** (las respuestas quedarán grabadas en tu nube).

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Manual de Usuario: Sistema de Videoconferencia Zoom - Docentes** (sección _4.13. Activar Votación en ZOOM_), para realizar encuestas interactivas en vivo durante su clase debe seguir estos pasos:
>
> ### 1. Ajuste previo en su cuenta de Zoom
>
> 1. Ingrese a la configuración de su cuenta de Zoom.
> 2. En el menú izquierdo, ubique la sección **En la reunión (Básico)**.
> 3. Active el interruptor de la opción **Votación** (_Agregar "Grupos" a los controles de la reunión. Esto permite al anfitrión realizar encuestas con los asistentes._).
>
> ### 2. Dónde pulsar dentro de la reunión
>
> 1. Una vez iniciada su reunión en Zoom, ubique el botón **Votaciones** en la barra de controles inferior y haga clic sobre él.
> 2. Se desplegará la ventana emergente **Votaciones**; haga clic en el botón azul **Añadir una pregunta** (o en **Editar** si ya tiene una creada).
>
> ### 3. Campos del formulario web («Agregar una votación»)
>
> Al abrirse la página web de configuración, complete los siguientes campos:
>
> - **Título:** Ingrese el nombre en el campo `Introduzca un título para esta votación`.
> - **Anonimato:** Marque la casilla de verificación `[ ] ¿Anónimo?` si desea que la votación sea anónima.
> - **Pregunta:** En el campo `Escriba su pregunta aquí` (junto a `1.`), redacte la consulta.
> - **Tipo de votación:** Seleccione una de las dos opciones: **Opción única** u **Opción múltiple**.
> - **Respuestas:** Complete los campos `Respuesta 1` y `Respuesta 2` (y, de ser necesario, desde `Respuesta 3 (opcional)` hasta `Respuesta 10 (opcional)`).
> - **Preguntas adicionales:** Si desea incluir más preguntas en la misma votación, haga clic en el enlace **+ Añadir una pregunta** (o en **Eliminar** si desea quitarla).
> - **Guardar:** Haga clic en el botón azul **Guardar** (o en **Cancelar** si desea descartar).
>
> Al guardar, Zoom le mostrará la página de detalles de su reunión, donde podrá visualizar en la parte inferior la tabla con la votación creada y las opciones para **Editar**, **Eliminar** o **Agregar** más votaciones. Las respuestas de sus encuestas quedarán grabadas en la nube.
>
> Ante cualquier inconveniente técnico con su cuenta institucional, puede comunicarse con la Mesa de Ayuda o escribir a **informes@uss.edu.pe**.

| Caso #6 — Veredicto Manual `tesista_1` (marca `[X]`)   | C (1.0) | P (0.5) | I (0.0) |
| :----------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Campus Virtual y Aprendizaje`)** |   [X]   |   [ ]   |   [ ]   |

---

### Caso #7

- **Módulo:** Campus Virtual y Aprendizaje | **Tipo:** monoturno | **Fuente oficial:** Manual de Usuario del Aula Virtual - Docente 2026 (Secciones 16.2 y 16.3)

**Pregunta del usuario:**

> Estimado SipánGPT, ya creé mis grupos en el Aula Virtual y ahora necesito que los propios alumnos elijan su grupo mediante la actividad 'Elección de Grupo', y luego configurar una Tarea para que la entrega y la calificación se repliquen a todo el equipo. ¿Qué opciones exactas debo activar en ambos pasos?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según las secciones **16.2** y **16.3** del Manual de Usuario del Aula Virtual - Docente:
>
> 1. **Actividad Elección de Grupo (Sec. 16.2):**
>    - En la página principal del curso pulsa **+ Añadir una actividad o un recurso** y selecciona **Elección de Grupo**.
>    - En **Ajustes Varios**, define: permitir modificar elección de grupos, mostrar los nombres de quienes ya conforman el grupo, activar el **límite de participantes permitidos**, ingresar la cantidad por grupo y pulsar **Aplicar para todos los grupos**.
>    - En la sección **Grupos**, selecciona los grupos disponibles y pulsa **Añadir grupos**, luego haz clic en **Guardar cambios y regresar al curso**.
> 2. **Entrega grupal en la actividad TAREA (Sec. 16.3):**
>    - En la sección **Configuración de entrega por grupo**, selecciona **SI** en **Entrega por grupos** y **SI** en **Se requiere formar parte de un grupo para realizar la entrega**.
>    - En ajustes comunes del módulo, en **Modo de grupo**, selecciona **Grupos visibles**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Manual de Usuario del Aula Virtual – Docente** (Secciones 16.2 y 16.3, vigencia 2026), debes configurar las siguientes opciones exactas en cada procedimiento:
>
> ### 1. Crear y configurar la actividad “Elección de grupo”
>
> 1. Ubícate en el inicio de tu curso y haz clic en el botón **`+ Añadir una actividad o un recurso`**.
> 2. En la pestaña **`Actividades`**, selecciona **`Elección de grupo`**.
> 3. En la sección **`General`**, completa el campo obligatorio **`Título de la actividad`** (por ejemplo, _Conformación de Grupo de Trabajo_).
> 4. En la sección **`Ajustes varios`**, configura los siguientes parámetros:
>    - **`Permitir modificar la elección`**: selecciona **`Sí`**.
>    - **`Mostrar una columna con los alumnos que no han respondido`**: selecciona **`Sí`**.
>    - **`Limitar el número de participantes permitidos.`**: selecciona **`Habilitar`**.
>    - **`Limitación general`**: ingresa la cantidad máxima de estudiantes por grupo (por ejemplo, `4`).
>    - Haz clic en el botón **`Aplicar para todos los grupos`**.
> 5. En la sección **`Grupos`**:
>    - En la lista **`Grupos disponibles`**, selecciona los grupos que creaste previamente.
>    - Haz clic en el botón **`Añadir grupos`** para trasladarlos a la lista **`Grupos seleccionados`** (se mostrarán con el límite asignado).
> 6. Para finalizar, haz clic en el botón **`Guardar cambios y regresar al curso`**.
>
> ---
>
> ### 2. Configurar la actividad “Tarea” para entrega y calificación grupal
>
> 1. Ingresa a la configuración de la actividad **`TAREA`** correspondiente.
> 2. En la sección **`Configuración de entrega por grupo`**, define las siguientes opciones:
>    - **`Entrega por grupos`**: **`Sí`**
>    - **`Se requiere formar parte de un grupo para realizar la entrega`**: **`Sí`**
>    - **`Se requiere que todos los miembros del grupo entreguen`**: **`No`**
> 3. En la sección **`Ajustes comunes del módulo`**, configura:
>    - **`Modo de grupo`**: selecciona **`Grupos visibles`**.
>
> Con estos ajustes, cuando un integrante envíe el trabajo, la entrega se replicará automáticamente para todo su equipo; de igual manera, al calificar la tarea, la nota se asignará a todos los miembros del grupo.

| Caso #7 — Veredicto Manual `tesista_1` (marca `[X]`)   | C (1.0) | P (0.5) | I (0.0) |
| :----------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Campus Virtual y Aprendizaje`)** |   [ ]   |   [X]   |   [ ]   |

---

### Caso #8

- **Módulo:** Campus Virtual y Aprendizaje | **Tipo:** multiturno | **Fuente oficial:** Manual de Usuario del Aula Virtual - Docente 2026 (Secciones 20.2 y 20.3)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Hola, olvidé mi contraseña para entrar al Aula Virtual USS y utilicé la opción '¿Olvidó su nombre de usuario o contraseña?' ingresando mi correo institucional. ¿Cuánto tiempo dura el enlace que me envían y qué debo hacer si prefiero ingresar sin recordar esa clave?
>
> Asistente: Al solicitar la recuperación mediante **Buscar por correo Institucional de la USS**, recibirás en tu bandeja institucional un mensaje de la **UNIVERSIDAD SEÑOR DE SIPÁN** con el asunto _Solicitud de restablecimiento de contraseña_. ¿Ya abriste ese correo y el enlace de restablecimiento?
>
> [Consulta Final del Usuario a Responder]
> Sí, acabo de abrir el enlace del mensaje y me pide escribir la nueva contraseña. ¿Cuánto tiempo de validez tiene este enlace, qué longitud mínima exige y cómo puedo entrar directo con Google SSO?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según las secciones **20.2** y **20.3** del Manual del Aula Virtual:
>
> 1. El enlace de restablecimiento recibido en tu correo es válido durante **30 minutos**.
> 2. En la ventana emergente debes completar **Nueva contraseña** y **Nueva contraseña (de nuevo)** cumpliendo una longitud mínima de **8 caracteres**, marcar opcionalmente **Log out all other browser sessions** si deseas cerrar otras sesiones activas y hacer clic en **Guardar cambios**.
> 3. Como alternativa directa mediante **Single Sign-On (SSO)**, en la pantalla de acceso del Aula Virtual puedes ir a **Identifíquese usando su cuenta en** y hacer clic en el botón **Google con @uss.edu.pe** para autenticarte directamente con tu correo institucional.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Según el **Manual de Usuario: Sistema de Aprendizaje Virtual - Estudiantes** (Sección 4.3 y 4.4) y el **Manual de Usuario del Aula Virtual – Docente** (Sección 20.2 y 20.3):
>
> 1. **Vigencia del enlace de restablecimiento:**
>    - El enlace enviado al correo institucional tiene una validez de **30 minutos** desde el momento de la solicitud.
> 2. **Longitud mínima de la nueva contraseña:**
>    - En la pantalla **`Establecer contraseña`**, la contraseña debe tener **al menos 8 caracteres**.
>    - Debes ingresarla en los campos obligatorios **`Nueva contraseña`** y **`Nueva contraseña (de nuevo)`**, y luego hacer clic en el botón **`Guardar cambios`**.
> 3. **Ingreso directo con Google (SSO):**
>    - En la pantalla de inicio de sesión del Aula Virtual, dentro de la sección **`Identifíquese usando su cuenta en:`**, haz clic en el botón **`G con el correo @uss.edu.pe`** (o **`Google con @uss.edu.pe`**).
>    - En la ventana de Google (**`Inicia sesión - Ir a Aula Virtual USS (Open LMS)`**), ingresa tu correo institucional (`usuario@uss.edu.pe`), presiona **`Siguiente`** e introduce la contraseña de tu correo institucional para ser redirigido automáticamente al Aula Virtual.
>
> Si presentas inconvenientes con el acceso, puedes comunicarte con soporte a través de `helpdesk1@uss.edu.pe` o `informes@uss.edu.pe`.

| Caso #8 — Veredicto Manual `tesista_1` (marca `[X]`)   | C (1.0) | P (0.5) | I (0.0) |
| :----------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Campus Virtual y Aprendizaje`)** |   [X]   |   [ ]   |   [ ]   |

---

### Caso #9

- **Módulo:** Campus Virtual y Aprendizaje | **Tipo:** monoturno | **Fuente oficial:** Manual de Usuario: Sistema de Aprendizaje Virtual Estudiantes 2024 (Sección 13 — Turnitin Draft Coach)

**Pregunta del usuario:**

> Hola SipánGPT, quiero revisar el porcentaje de similitud de mi trabajo académico en Google Docs con Turnitin Draft Coach antes de subirlo al Aula Virtual. ¿Cuántas oportunidades de verificación tengo y cuáles son los pasos exactos desde el menú de Google Docs?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con la sección **13** del Manual de Usuario: Sistema de Aprendizaje Virtual Estudiantes:
>
> 1. Ingresa a Google Docs desde tu correo institucional (cuadrícula de aplicaciones -> **Documentos**) y abre tu archivo desde **Archivo -> Abrir**.
> 2. Ve al menú **Extensiones -> Turnitin Draft Coach™ -> Turnitin Draft Coach**.
> 3. Sigue los 5 pasos del asistente lateral:
>    - **Paso 1:** Haz clic en **Get Feedback Now**.
>    - **Paso 2:** En **Similarity Check**, haz clic en **Go to Similarity**.
>    - **Paso 3:** Pulsa **Run Similarity Check**.
>    - **Paso 4:** Lee la advertencia sobre el consumo de intentos (dispones de un máximo de **03 oportunidades** de análisis) y pulsa **Confirm**.
>    - **Paso 5:** Visualiza tu porcentaje de similitud general y el listado de fuentes detectadas para mejorar tu trabajo antes de entregarlo.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Manual de Usuario: Sistema de Aprendizaje Virtual - Estudiantes** (Sección 13: _¿Cómo validar mi producto académico en Turnitin antes de registrarlo en el Aula Virtual?_), dispones de **03 oportunidades** (`3/3 checks left`) para analizar tu trabajo con la extensión **`DRAFT COACH` de Turnitin** en Documentos de Google.
>
> A continuación, te detallo los pasos exactos desde el menú de Documentos de Google:
>
> ### 1. Apertura del documento a evaluar
>
> 1. En la barra superior de Documentos de Google, abre el menú **`Archivo`**.
> 2. Selecciona **`Abrir`** (`Abrir un archivo`) y carga tu documento desde las pestañas `Reciente` o `Mi unidad`.
>
> ### 2. Activación de la extensión Turnitin Draft Coach
>
> 1. En la barra superior del documento abierto, haz clic en el menú **`Extensiones`**.
> 2. Posiciona el cursor sobre **`Turnitin Draft Coach™`** y haz clic en **`Turnitin Draft Coach`**.
>
> ### 3. Ejecución del análisis de similitud
>
> En el panel lateral **`Turnitin Draft Coach`** (que cuenta con las pestañas `Details`, `Similarity`, `Citations`, `Grammar`), sigue esta secuencia:
>
> 1. **Paso `(1)` — Pantalla de bienvenida (`Welcome!`):** Haz clic en el botón azul oscuro **`Get Feedback Now`**.
> 2. **Paso `(2)` — Selección de verificación (`Let's get started:`):** Selecciona el bloque **`Similarity Check`** (`3/3 checks left` / enlace `Go to Similarity →`).
> 3. **Paso `(3)` — Ejecutar verificación (`Similarity Score Check`):** Haz clic en el botón verde oscuro **`Run Similarity Check`**.
> 4. **Paso `(4)` — Confirmación de uso de oportunidad:** El sistema mostrará el aviso `"This will be the first of 3 similarity checks you can run on this paper before you submit it."`; presiona el botón verde oscuro **`Confirm`** (ubicado junto al botón **`Cancel`**).
> 5. **Paso `(5)` — Visualización de resultados:** Se mostrará el porcentaje total **`Overall Similarity`**, la fecha de revisión (`Last checked`), el detalle numerado de fuentes coincidentes (`INTERNET`, `SUBMITTED WORK`), la cantidad de revisiones restantes (`You can run 2 more similarity checks.`), así como los botones **`Run New Similarity Check`** y **`View Full Report`**.

| Caso #9 — Veredicto Manual `tesista_1` (marca `[X]`)   | C (1.0) | P (0.5) | I (0.0) |
| :----------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Campus Virtual y Aprendizaje`)** |   [X]   |   [ ]   |   [ ]   |

---

### Caso #10

- **Módulo:** Campus Virtual y Aprendizaje | **Tipo:** multiturno | **Fuente oficial:** Manual de Usuario: Sistema de Gestión Docente - Campus Virtual 2025 (Sección 5.1.4 Actualizar OCDE)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Buenas tardes, como docente investigador me pidieron registrar mi clasificación OCDE y mis enlaces de CTI Vitae y ORCID en el Campus Virtual. ¿Dónde encuentro esa opción dentro del menú Datos Generales?
>
> Asistente: En el menú lateral izquierdo despliega **DATOS GENERALES** y selecciona **Actualizar OCDE**. Primero se mostrará una **Declaración Jurada** obligatoria que debes aceptar para habilitar el formulario. ¿Ya pasaste la pantalla de Declaración Jurada?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya acepté la Declaración Jurada y estoy viendo el formulario. ¿Qué campos exactos debo completar antes de guardar?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según la sección **5.1.4 Actualizar OCDE** del Manual de Gestión Docente:
>
> 1. Selecciona los valores correspondientes en los tres desplegables: **CLASIFICACIÓN OCDE ÁREA**, **CLASIFICACIÓN OCDE SUB ÁREA** y **CLASIFICACIÓN OCDE DISCIPLINA**.
> 2. Ingresa tus enlaces en los campos **URL DE SU CTI VITAE (ANTES DINA)** y **URL DE SU ORCID**.
> 3. Finalmente, haz clic en el botón **Grabar**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Manual de Usuario: Sistema de Gestión Docente – Campus Virtual** (sección **5.1.4 Actualizar OCDE**), en el formulario **ACTUALIZACIÓN DE CURRÍCULO** debes completar los siguientes campos divididos en dos secciones:
>
> 1. **Sección OCDE** (listas desplegables):
>    - **CLASIFICIACIÓN OCDE ÁREA**
>    - **CLASIFICIACIÓN OCDE SUB ÁREA**
>    - **CLASIFICIACIÓN OCDE DISCIPLINA**
> 2. **Sección OTROS** (campos de texto):
>    - **URL DE SU CTI VITAE (ANTES DINA)**
>    - **URL DE SU ORCID**
>
> Una vez ingresados todos los datos, haz clic en el botón **Grabar** para guardar la información.

| Caso #10 — Veredicto Manual `tesista_1` (marca `[X]`)  | C (1.0) | P (0.5) | I (0.0) |
| :----------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Campus Virtual y Aprendizaje`)** |   [X]   |   [ ]   |   [ ]   |

---

### Caso #11

- **Módulo:** Pagos y Cobranzas | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Cobranza 2026 (Capítulo III, Artículo 8°)

**Pregunta del usuario:**

> Hola, quiero pagar todo mi semestre por adelantado al contado para acceder al descuento. ¿Qué porcentaje de descuento aplica para las escuelas generales frente a las escuelas de FACSA, cómo se solicita en el Campus Virtual y cuál es la fecha límite para pagar con ese beneficio?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme al **artículo 8°** del Reglamento de Cobranza (PS2-RE.01):
>
> 1. **Porcentaje de descuento por pago al contado:** **10%** del costo total para carreras generales y **6%** para las escuelas de la **FACSA** (Facultad de Ciencias de la Salud, incluyendo Psicología y Trabajo Social según las tablas del tarifario), salvo variación aprobada por el Directorio.
> 2. **Cómo acogerse:** Debes ingresar a tu **Campus Virtual** y seleccionar la opción **reprogramación de pensión a una sola cuota**.
> 3. **Plazo límite:** El pago con descuento debe realizarse como máximo hasta el **vencimiento de la primera cuota** según el cronograma vigente.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento de Cobranza, Capítulo III, Artículo 8°**, el pago por semestre adelantado de las pensiones educativas cuenta con las siguientes condiciones:
>
> ### 1. Porcentaje de descuento
>
> - **Escuelas generales (sin FACSA):** **10%** de descuento sobre el costo total del ciclo.
> - **Escuelas de FACSA:** **6%** de descuento sobre el costo total del ciclo.
>   _(Nota: El Directorio de la USS puede aprobar modificaciones a este descuento por pago al contado según estrategias económicas)._
>
> ### 2. Cómo solicitarlo en el Campus Virtual
>
> Para acceder al beneficio, debes ingresar a tu **Campus Virtual** y seleccionar la opción **reprogramación de pensión a una sola cuota**.
>
> ### 3. Fecha límite de pago
>
> El plazo límite para realizar el pago con el descuento aplicado es hasta el **vencimiento de la primera cuota**, de acuerdo con el cronograma vigente.
>
> ---
>
> Si necesitas verificar las fechas exactas del cronograma de pagos o tienes inconvenientes con la reprogramación en tu Campus Virtual, puedes comunicarte con los canales oficiales de atención (**informes@uss.edu.pe**).

| Caso #11 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Pagos y Cobranzas`)**           |   [X]   |   [ ]   |   [ ]   |

---

### Caso #12

- **Módulo:** Pagos y Cobranzas | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Cobranza 2026 (Capítulo III, Artículo 9°)

**Pregunta del usuario:**

> Estimados, este ciclo voy a llevar pocos cursos y quiero programar el pago de mi pensión por creditaje. ¿Hasta cuántos créditos se permite hacerlo directamente, hasta qué fecha se solicita, qué pasa si llevo 12 créditos y cómo varía el costo si pago en cuotas?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según el **artículo 9°** del Reglamento de Cobranza (PS2-RE.01):
>
> 1. **Tope de créditos:** La programación de pago por creditaje aplica si registras como máximo **11 créditos**.
> 2. **Plazo límite:** Puedes realizarlo hasta el **último día del registro de matrícula extemporánea**.
> 3. **Excepción de 12 créditos:** Si tienes **12 créditos** registrados, debes solicitar autorización expresa a la **Gerencia General**.
> 4. **Modalidad al contado vs. cuotas:** El costo por crédito establecido en el tarifario aplica únicamente si la programación es **al contado**; si se programa en **más de una cuota**, el sistema adiciona el valor correspondiente por cuota a partir de la **2da cuota**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento de Cobranza (PS2-RE.01, Versión 08)**, **Capítulo III, Artículo 9°**, las condiciones para la programación del pago de pensión por creditaje son las siguientes:
>
> 1. **Límite máximo de créditos permitidos directamente:**
>    - Puedes realizar la programación del pago de pensión por creditaje si registras un máximo de **11 créditos**.
> 2. **Plazo límite para solicitarlo:**
>    - El trámite puede realizarse **hasta el último día del registro de matrícula extemporánea**.
> 3. **¿Qué sucede si registras 12 créditos?**
>    - En caso de tener **12 créditos** registrados, deberás solicitar una **autorización a la Gerencia General** para poder acceder a la programación de pago por creditaje.
> 4. **Variación del costo si pagas en cuotas:**
>    - **Al contado:** El costo por crédito de las Escuelas Profesionales se calcula según la tasa establecida en el tarifario vigente.
>    - **En más de una cuota:** Si eliges programar el pago en más de una cuota, el sistema adicionará el valor correspondiente a partir de la **2da cuota** programada (según el tarifario de ciclo regular, se adiciona **S/ 10 por crédito en cuotas**).
>
> Si requieres asistencia adicional o deseas confirmar el estado de tu programación, puedes comunicarte con los canales oficiales de atención a través de **informes@uss.edu.pe** o mediante tu **Campus Virtual**.

| Caso #12 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Pagos y Cobranzas`)**           |   [X]   |   [ ]   |   [ ]   |

---

### Caso #13

- **Módulo:** Pagos y Cobranzas | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Cobranza 2026 (Capítulos VI y VII, Artículos 13°, 15° y 17°)

**Pregunta del usuario:**

> Buenas tardes, tengo dos dudas sobre cobranzas: ¿hasta qué monto puedo pagar en efectivo directamente dentro del campus universitario y qué consecuencias reales tiene atrasarse en las cuotas respecto a la continuidad de mis clases y a mis trámites documentarios?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los **artículos 13°, 15° y 17°** del Reglamento de Cobranza (PS2-RE.01):
>
> 1. **Límite de pago en efectivo en campus (Art. 13°):** Los pagos deben realizarse en las entidades bancarias/financieras adscritas o en el propio campus universitario **únicamente si el monto a cobrar en efectivo no supera los S/ 120.00**.
> 2. **Efecto sobre las clases vs. trámites (Art. 15° y 17°):** El incumplimiento de pago de pensiones durante el ciclo académico **no genera la suspensión del servicio educativo** (puedes continuar en el ciclo); sin embargo, restringe la atención de solicitudes administrativas para obtener **certificados, constancias, diplomas y retiros**, y te impide registrar una **nueva matrícula**, además de activar acciones de recuperación de deuda conforme a la Política de Cobranzas.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Buenas tardes. De acuerdo con el **Reglamento de Cobranza** (vigencia 2026) de la Universidad Señor de Sipán, te brindo el detalle de tus consultas:
>
> 1. **Límite para pagos en efectivo dentro del campus universitario**
>    - Conforme al **Capítulo VI, Artículo 13°**, puedes realizar el pago de matrículas, pensiones, tasas administrativas u otros servicios en efectivo directamente en el campus universitario siempre que el monto a cobrar **no supere los S/ 120.00** (ciento veinte soles y 00/100 soles).
>    - Para montos mayores (o si prefieres no acudir presencialmente), debes efectuar el pago a través de las entidades bancarias y financieras adscritas a la universidad (BBVA, BCP o Kasnet) o mediante la opción **Pagos con tarjeta - QR** en el Campus Virtual.
> 2. **Consecuencias del atraso en el pago de cuotas**
>    - Conforme al **Capítulo VIII, Artículo 18°**, las pensiones y otros conceptos incluidos en el Tarifario que no se cancelen hasta su fecha de vencimiento generarán el cobro de **intereses y gastos administrativos**, respectivamente.
>    - Respecto a las consecuencias específicas sobre la **continuidad de tus clases** o la realización de **trámites documentarios**, la normativa disponible en esta consulta no detalla restricciones sobre esos puntos. Para confirmar cómo aplica en tu caso particular, te recomiendo comunicarte con los canales oficiales de atención a través de **informes@uss.edu.pe** o la **Mesa de Ayuda**.

| Caso #13 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Pagos y Cobranzas`)**           |   [ ]   |   [X]   |   [ ]   |

---

### Caso #14

- **Módulo:** Pagos y Cobranzas | **Tipo:** multiturno | **Fuente oficial:** Reglamento de Cobranza 2026 (Capítulo XI, Artículos 24°, 25° y 27°)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Hola, pagué por error un trámite dos veces en este ciclo académico y quiero saber si procede solicitar un reembolso según el Reglamento de Cobranza.
>
> Asistente: Sí procede. El **artículo 24°** del Reglamento de Cobranza contempla el reembolso por **pago duplicado de boleta(s) o trámite(s)**, pago en exceso, pago en semestre no matriculado, retiro del semestre tras pagos adelantados sin uso del servicio, cobros erróneos o pagos indebidos. ¿Aún te encuentras dentro del mismo ciclo académico en que ocurrió el pago duplicado para indicarte la ruta y el plazo?
>
> [Consulta Final del Usuario a Responder]
> Sí, estoy en el mismo ciclo académico actual. ¿Por qué ruta exacta del Campus Virtual ingreso la solicitud, ante quién se presenta y cuántos días hábiles demora la autorización?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme a los **artículos 25° y 27°** del Reglamento de Cobranza (PS2-RE.01):
>
> 1. **Ruta y oportunidad:** Debes registrar la solicitud durante el **mismo ciclo académico** en que se produjo la causal (si vence el plazo pierdes el derecho), ingresando a **trámites en línea** del Campus Virtual en la opción **OTROS**.
> 2. **Instancia y tasa:** La solicitud se presenta virtualmente ante tu **Escuela Profesional**, previo pago del **derecho correspondiente según tarifario**, y luego se deriva a la **Gerencia General**.
> 3. **Plazo de atención:** El plazo máximo para autorizar el reembolso mediante Resolución de Gerencia General es de **10 días hábiles** contados desde el día siguiente de presentada la solicitud, notificándote a tu **correo institucional**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento de Cobranza** (Capítulo XI, **Artículos 25° y 27°**), los detalles para presentar tu solicitud de reembolso son los siguientes:
>
> - **Ruta exacta en el Campus Virtual:** Debes ingresar a tu **Campus Virtual**, dirigirte a la sección **trámites en línea** y seleccionar la opción **OTROS**.
> - **Ante quién se presenta:** La solicitud virtual se presenta ante tu **escuela profesional** (previo pago del derecho correspondiente según tarifario), la cual se encargará de derivarla posteriormente a la **gerencia general**.
> - **Plazo de autorización:** El plazo máximo para que se autorice el reembolso mediante resolución de gerencia general es de **10 días hábiles**, contados a partir del día siguiente en que registraste la solicitud. La notificación se enviará a tu **correo institucional**.
>
> _(Nota: Si requieres asistencia adicional con el registro en plataforma, puedes comunicarte con los canales oficiales de atención como `informes@uss.edu.pe` o Mesa de Ayuda)._

| Caso #14 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Pagos y Cobranzas`)**           |   [X]   |   [ ]   |   [ ]   |

---

### Caso #15

- **Módulo:** Pagos y Cobranzas | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Cobranza 2026 (Capítulo VIII, Artículos 19° y 20°, y Tarifario Oficial)

**Pregunta del usuario:**

> Hola, quisiera saber desde qué momento exacto se calcula el interés moratorio por una pensión vencida, si es posible pedir descuento de intereses moratorios del ciclo pasado y cuánto es la multa diaria por no devolver libros en biblioteca según el Tarifario 2026.

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según el Reglamento de Cobranza (PS2-RE.01) y su Tarifario Oficial:
>
> 1. **Devengo del interés moratorio (Art. 19°):** Se devenga automáticamente a partir del **siguiente día de vencida** la pensión impagada y se calcula de forma **diaria y acumulativa** hasta su cancelación.
> 2. **Descuento de moras del ciclo anterior (Art. 20°):** Los estudiantes **no pueden** ser beneficiarios de descuentos de interés moratorio generados en el ciclo inmediato anterior, salvo **autorización expresa de la Gerencia General**.
> 3. **Multa por no devolución de libros (Tarifario — Otros Servicios):** El monto exacto es de **S/ 5.00 por día**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con la normativa oficial vigente de la Universidad Señor de Sipán, se detalla la información solicitada:
>
> 1. **Inicio del cálculo del interés moratorio**
>    Conforme al **Reglamento de Cobranza** (Capítulo VIII, **Artículo 18°** y **Artículo 19°**), las pensiones y otros conceptos del Tarifario que no se cancelen hasta su fecha de vencimiento generan el cobro de intereses y gastos administrativos. El interés moratorio se devenga automáticamente **a partir del día siguiente** al vencimiento de la pensión impaga y se calcula de manera **diaria y acumulativa** hasta la fecha en que se realice su cancelación.
> 2. **Solicitud de descuento de intereses moratorios del ciclo pasado**
>    En las disposiciones del **Reglamento de Cobranza** (Vigencia 2026) consultadas no se contempla un procedimiento específico para solicitar descuentos sobre intereses moratorios de ciclos anteriores. Sin embargo, conforme a la **Primera Disposición Complementaria** de dicho reglamento, todo aspecto no previsto en la norma es resuelto por la **Gerencia General** y, en última y definitiva instancia, por el **Directorio**. Para recibir orientación sobre su caso particular, puede comunicarse con los canales oficiales de atención al correo **finanzas@uss.edu.pe** o **informes@uss.edu.pe**.
> 3. **Multa diaria por no devolver libros en biblioteca**
>    Según el **Tarifario** del **Reglamento de Cobranza** (Vigencia 2026, apartado _Otros Servicios_), el monto correspondiente a la **MULTA POR NO DEVOLUCIÓN DE LIBROS POR DÍA** es de **S/ 5.00** (5 soles).

| Caso #15 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Pagos y Cobranzas`)**           |   [ ]   |   [X]   |   [ ]   |

---

### Caso #16

- **Módulo:** Biblioteca Virtual | **Tipo:** monoturno | **Fuente oficial:** Manual de Usuario: Sistema de Gestión de Biblioteca - Catálogo en Línea 2025 (Sección 2.1, Paso 7 (Listado y Detalle del Material Bibliográfico))

**Pregunta del usuario:**

> Buenos días, ya ejecuté una búsqueda de libros en el Catálogo en Línea y estoy viendo la tabla de resultados y la ventana emergente 'DETALLE DEL MATERIAL BIBLIOGRÁFICO'. ¿Qué columnas aparecen en la tabla de resultados y qué nueve campos exactos muestra esa ventana de detalle?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con la **sección 2.1 (Paso 7)** del Manual del Catálogo en Línea:
>
> 1. **Columnas del listado de resultados:**
>    - **C** (disponibilidad)
>    - **Signatura** (signatura topográfica)
>    - **Título**
>    - **Autor**
> 2. **Campos de la ventana emergente “DETALLE DEL MATERIAL BIBLIOGRÁFICO” (al hacer clic en Detalle):**
>    - **ISBN**
>    - **Número de Clasificación**
>    - **Nombre (apellidos y nombre)**
>    - **Título propiamente dicho**
>    - **Editorial** (puede repetirse)
>    - **Lugar de impresión**
>    - **Fecha de la impresión**
>    - **Subdivisión de forma (R)**
>    - **Número de control de Almacenamiento**

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Manual de Usuario: Sistema de Gestión de Biblioteca – Catálogo en Línea** (Sección 2.1 _A través de la opción Campus Virtual_), los elementos solicitados se detallan a continuación:
>
> ### 1. Columnas de la tabla de resultados
>
> La tabla de resultados muestra las siguientes columnas informativas y de acción:
>
> - **Columna de estado** (indicador con círculo verde `Disponible`, círculo amarillo `Solicitado` o círculo rojo `No disponible`)
> - `C. Inf.`
> - `Dewey`
> - `Título`
> - `Autor`
> - `Detalle` (icono de documento con lupa/detalle)
> - `Solicitar` (icono de carpeta con flecha verde)
> - `Ver` (icono de libro/mano)
> - Enlace `Seleccionar`
>
> ### 2. Nueve campos de la ventana `DETALLE DEL MATERIAL BIBLIOGRÁFICO`
>
> Al hacer clic en la opción **Detalle**, la ventana modal muestra exactamente los siguientes nueve campos:
>
> 1. `ISBN`
> 2. `Numero de Clasificacion`
> 3. `Nombre (apellidos y nombre)`
> 4. `Título propiamente dicho`
> 5. `Editorial (puede repetirse)`
> 6. `Lugar de impresión`
> 7. `Fecha de la impresión`
> 8. `Subdivisión de forma (R)`
> 9. `Número de control de Almacenamiento`

| Caso #16 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Biblioteca Virtual`)**          |   [ ]   |   [X]   |   [ ]   |

---

### Caso #17

- **Módulo:** Biblioteca Virtual | **Tipo:** monoturno | **Fuente oficial:** Manual de Registros Académicos 2025 (Sec. 4.5.3) y Gestión Docente 2025 (Sec. 5.7.4) (Sección 4.5.3 Biblioteca Digital — ScienceDirect y Web of Science)

**Pregunta del usuario:**

> Hola SipánGPT, voy a usar la base de datos ScienceDirect desde la Biblioteca Digital de la USS para buscar artículos revisados por pares. ¿Qué cuatro áreas o categorías de investigación muestra ScienceDirect en la parte inferior de su portada y si Web of Science también figura en el directorio lateral?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según el apartado **Biblioteca Digital** de los manuales oficiales de la USS:
>
> 1. **Sí**, **Web of Science** figura directamente en el directorio lateral de bases de datos institucionales (junto con E-Libro, EBSCO, SCOPUS, ScienceDirect, IOP Science, Eureka, Gale/Cengage y eBooks 7-24).
> 2. En la interfaz principal de **ScienceDirect**, la parte inferior muestra cuatro categorías de investigación:
>    - **Ciencias Físicas e Ingeniería**
>    - **Ciencias de la vida**
>    - **Ciencias de la salud**
>    - **Ciencias Sociales y Humanidades**

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el _Manual de Usuario: Sistema de Gestión de Biblioteca – Catálogo en Línea_, el _Manual de Usuario: Sistema de Registros Académicos Orientado al Estudiante y Egresado_ y el _Manual de Usuario: Sistema de Gestión Docente – Campus Virtual_, la información solicitada es la siguiente:
>
> 1. **Áreas de investigación en la parte inferior de ScienceDirect:**
>    En la sección inferior titulada `Explora investigaciones científicas, técnicas y médicas en ScienceDirect`, la plataforma muestra las siguientes cuatro pestañas o categorías:
>    - `Ciencias Físicas e Ingeniería`
>    - `Ciencias de la vida`
>    - `Ciencias de la salud`
>    - `Ciencias Sociales y Humanidades`
> 2. **Presencia de Web of Science en el directorio:**
>    **Sí.** Conforme al apartado **5.7.4 Bases de Datos** del _Manual de Usuario: Sistema de Gestión Docente – Campus Virtual_, dentro del menú `Base de Datos` figura la opción `Base de datos Web of Science` (junto con `Biblioteca virtual E-Libro`, `EBSCO`, `SCOPUS`, `Base de datos Science Direct`, `Base de datos IOP Science`, `Base de datos Eureka`, `Base de datos Gale / Cengage` y `Base de datos eBooks7-24`).

| Caso #17 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Biblioteca Virtual`)**          |   [X]   |   [ ]   |   [ ]   |

---

### Caso #18

- **Módulo:** Biblioteca Virtual | **Tipo:** multiturno | **Fuente oficial:** Manual de Usuario: Sistema de Gestión de Biblioteca - Catálogo en Línea 2025 (Sección 2.1, Paso 5 y Opciones del Menú de Bienvenida)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Hola, estoy buscando qué bibliografía recomendó mi profesor para mis cursos matriculados y también quiero ver los últimos libros ingresados a la biblioteca desde el Catálogo en Línea. ¿Qué secciones debo revisar?
>
> Asistente: En la pantalla principal de Bienvenida del Catálogo en Línea cuentas con seis accesos: **Bibliografía**, **Favoritos**, **Solicitudes**, **Historial**, **Cursos** y **Libros Nuevos**. ¿Ya iniciaste sesión en el Catálogo en Línea y visualizas esas opciones?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya estoy dentro de la pantalla de Bienvenida del Catálogo Online. ¿Para qué sirve exactamente cada una de estas cuatro opciones: Mis cursos, Libros nuevos, Mis solicitudes e Historial de usuario?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme al Manual del Sistema de Gestión de Biblioteca - Catálogo en Línea:
>
> - **Mis cursos:** Muestra la bibliografía agregada por el docente relacionada con los cursos matriculados por el alumno.
> - **Libros nuevos:** Muestra la relación de libros nuevos incorporados en el Centro de Información.
> - **Mis solicitudes:** Permite visualizar tus solicitudes de material bibliográfico pendientes.
> - **Historial de usuario:** Muestra información del material bibliográfico consultado por el usuario.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Manual de Usuario: Sistema de Gestión de Biblioteca – Catálogo en Línea** (Sección 2.1), cada una de estas opciones del menú lateral cumple la siguiente función:
>
> 1. **Mis cursos:** Muestra la bibliografía que el docente ha agregado específicamente para los cursos en los que te encuentras matriculado.
> 2. **Libros nuevos:** Presenta la relación de los últimos libros que han ingresado al **Centro de Información**.
> 3. **Mis solicitudes:** Permite revisar las solicitudes de material bibliográfico que tienes pendientes de atención.
> 4. **Historial de usuario** (en el menú lateral figura como **Historial**): Muestra el registro del material bibliográfico que has consultado anteriormente.

| Caso #18 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Biblioteca Virtual`)**          |   [X]   |   [ ]   |   [ ]   |

---

### Caso #19

- **Módulo:** Biblioteca Virtual | **Tipo:** monoturno | **Fuente oficial:** Manual de Matrícula en Línea 2026 y Reglamento de Matrícula 2025 (Sección 4.4 (Centro de Información) y Artículo 16°)

**Pregunta del usuario:**

> Buenas tardes, al intentar matricularme en línea me aparece el bloque 'Centro de Información' antes de poder pulsar el botón verde CURRICULAR. ¿Qué verifica exactamente ese indicador, qué significa 'Habilitado: NO' y qué dice el Reglamento de Matrícula sobre los préstamos de biblioteca?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Según el apartado **Centro de Información** del Manual de Matrícula en Línea y el **artículo 16°** del Reglamento de Matrícula:
>
> 1. **Qué verifica:** Comprueba el estado de acceso a los recursos de la biblioteca en función de préstamos de material bibliográfico.
> 2. **Significado del indicador Habilitado:**
>    - **SI:** No tienes pendiente la devolución de material bibliográfico.
>    - **NO:** Tienes pendiente la devolución de material bibliográfico (lo que impide habilitar el botón verde **CURRICULAR**).
> 3. **Regla reglamentaria (Art. 16°):** Para registrar matrícula no debes tener pendiente la devolución de material bibliográfico, equipos o instrumentos entregados en calidad de préstamo por el **Centro de Información** o por tu Facultad (laboratorios, gabinetes o talleres).

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Manual de Usuario: Matrícula en Línea** (Sección IV, numeral 4.4) y el **Reglamento de Matrícula** (Versión 07), el indicador del bloque `CENTRO DE INFORMACIÓN` cumple las siguientes funciones:
>
> 1. **¿Qué verifica exactamente?**
>    Verifica tu estado de acceso a los recursos de la biblioteca en función de los préstamos de material bibliográfico, comprobando si tienes o no devoluciones pendientes antes de poder continuar y hacer clic en la opción `CURRICULAR`.
> 2. **¿Qué significa `HABILITADO: NO`?**
>    - **Etiqueta roja `NO`:** Indica que **tienes pendiente la devolución de material bibliográfico**. Mientras figure este estado, no cumples con todos los requisitos previos para avanzar en el registro de tus cursos curriculares.
>    - **Etiqueta verde `SI`:** Indica que **no tienes pendiente la devolución de material bibliográfico**, habilitándote (junto con los demás requisitos) para continuar con el proceso.
> 3. **¿Qué establece el Reglamento de Matrícula sobre los préstamos?**
>    Tanto para **Pregrado** (**Título IV, Artículo 16°**) como para **Posgrado** (**Título IV, Artículo 21°**), el Reglamento de Matrícula establece como requisito obligatorio para el registro de matrícula **no tener pendiente la devolución de material bibliográfico, equipos o instrumentos** que hayan sido entregados en calidad de préstamo por el **Centro de Información** (o por la Facultad en actividades de laboratorios, gabinetes o talleres).
>
> **Recomendación operativa:** Para regularizar tu estado a `SI`, debes realizar la devolución del material pendiente ante el Centro de Información. Si consideras que ya lo devolviste o necesitas validar tu situación, comunícate con los canales oficiales de atención de la universidad (`informes@uss.edu.pe` o Mesa de Ayuda en el Campus Virtual).

| Caso #19 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Biblioteca Virtual`)**          |   [X]   |   [ ]   |   [ ]   |

---

### Caso #20

- **Módulo:** Biblioteca Virtual | **Tipo:** multiturno | **Fuente oficial:** Manual de Gestión Docente 2025 (Sec. 5.7.4) y Manual de Registros Académicos 2025 (Sec. 4.5.3) (Bases de Datos Eureka y eBooks 7-24)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Hola SipánGPT, necesito buscar un libro de medicina por ISBN en Eureka y también revisar libros de McGraw-Hill o Ecoe Ediciones en eBooks 7-24 dentro de la Biblioteca Digital USS. ¿Cómo filtro en cada una?
>
> Asistente: Ambas plataformas están disponibles en el menú lateral de Bases de Datos del Campus Virtual. ¿Ya lograste acceder a Eureka y eBooks 7-24 para indicarte los controles exactos de filtrado?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya tengo abiertas ambas plataformas. ¿Cuál es el nombre exacto del filtro lateral en Eureka y cómo ubico una editorial específica en eBooks 7-24?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Para filtrar correctamente en cada plataforma:
>
> 1. **En Eureka (Editorial Médica Panamericana):** Utiliza el panel de filtro lateral o barra superior etiquetada **FILTRAR POR TÍTULO, AUTOR O ISBN** para acotar la búsqueda de textos de ciencias de la salud.
> 2. **En eBooks 7-24:** Utiliza el cuadro de búsqueda superior **Buscar editorial** (o **Buscar en libros**) o haz clic directamente sobre el logotipo de la casa editorial de tu preferencia en el panel central (por ejemplo **Ecoe Ediciones**, **McGraw-Hill**, Cengage Learning, Fondo Editorial, entre otras).

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el _Manual de Usuario: Sistema de Gestión de Biblioteca – Catálogo en Línea_ y el _Manual de Usuario: Sistema de Registros Académicos Orientado al Estudiante y Egresado_, las opciones exactas de filtrado en cada plataforma son las siguientes:
>
> ### 1. Base de datos Eureka
>
> - En la barra lateral izquierda (de fondo azul) únicamente encontrarás los iconos de inicio (`e`), perfil de usuario, lupa de búsqueda, filtros y ayuda.
> - Para buscar por ISBN, debes dirigirte a la **barra superior de filtros** y utilizar el campo exacto denominado **`FILTRAR POR TÍTULO, AUTOR O ISBN`**.
> - Junto a este campo se encuentra el icono de filtro y la lista desplegable **`ORDENAR POR ÚLTIMOS LEÍDOS`**.
>
> ### 2. Base de datos eBooks 7-24
>
> - En la pantalla inicial de selección de editoriales, ubica el buscador en la **parte superior derecha** con el nombre **`Buscar editorial`**.
> - Ingresa el nombre de la editorial que deseas ubicar (por ejemplo, **`ECOE EDICIONES`**, **`Mc Graw Hill HE-BCV`** o **`Mc Graw Hill HEALTH`**) y presiona el **botón azul con icono de verificación (check)** para filtrar la cuadrícula de editoriales disponibles antes de ingresar a su catálogo.
> - _Nota:_ Este campo filtra únicamente las editoriales en la pantalla inicial y no sustituye al buscador interno de libros dentro de cada catálogo.

| Caso #20 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Biblioteca Virtual`)**          |   [X]   |   [ ]   |   [ ]   |

---

### Caso #21

- **Módulo:** Normativa y Trámites | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Grados y Títulos 2025 (Título II, Capítulo VI, Artículo 15°)

**Pregunta del usuario:**

> Buenos días, lamentablemente sufrí el robo de mi diploma de título profesional y quiero solicitar un duplicado; además, un colega quiere pedir duplicado porque el suyo se deterioró. ¿Qué requisitos exactos pide la USS para duplicado por robo versus deterioro y dónde se presentan?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme al **artículo 15°** del Reglamento de Grados y Títulos (PP1-RE.09), los documentos se remiten al correo de la **Jefatura de Grados y Títulos** (y los elementos físicos se entregan presencialmente en dicha Jefatura):
>
> **1. Requisitos por robo (o pérdida):**
>
> - Solicitud de trámite de duplicado generada en el **Campus Virtual**.
> - **Denuncia policial** por robo acompañada de **declaración jurada acerca de su autenticidad** (si fuera pérdida, basta declaración jurada de pérdida).
> - Pago del **derecho de duplicado de diploma**.
> - **DNI** escaneado, vigente y legible, ampliado al **150%**.
> - **Dos (02) fotografías actuales en físico** tamaño pasaporte (**3.5 x 4.5 cm**), de frente desde la cabeza hasta la mitad del pecho, a color, fondo blanco, traje sastre, sin anteojos y con el cabello sin cubrir vestimenta ni rostro.
>
> **2. Diferencia por deterioro o mutilación:**
>
> - No se pide denuncia policial ni declaración jurada de pérdida/autenticidad; en su lugar, debes entregar en físico el **diploma deteriorado o mutilado** en la Jefatura de Grados y Títulos, además de la solicitud virtual, pago de derecho, DNI al 150% y las 2 fotografías físicas con las mismas características.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Reglamento de Grados y Títulos** (Versión 10, vigente 2025), Título II, Capítulo VI, **Artículo 15º**, los requisitos y el lugar de presentación para el duplicado de diploma varían según el motivo de la solicitud:
>
> ### 1. Duplicado por robo
>
> - **Solicitud:** Generar la solicitud de trámite de duplicado a través de su **Campus Virtual**.
> - **Sustento policial:** Denuncia policial por el robo del diploma, acompañada de una declaración jurada que acredite su autenticidad.
> - **Pago:** Realizar el pago por derecho de duplicado de diploma.
> - **Identificación:** Documento Nacional de Identidad (DNI) escaneado, vigente, legible y **ampliado al 150%**.
> - **Fotografías (entrega física):** Dos (02) fotografías actuales con las siguientes características:
>   - Tamaño pasaporte **3.5 x 4.5 cm** (enfoque de frente, desde la parte superior de la cabeza hasta la mitad del pecho).
>   - A color, fondo blanco, traje sastre, sin anteojos y con el cabello sin cubrir el rostro ni la vestimenta.
>
> ### 2. Duplicado por deterioro o mutilación
>
> - **Solicitud:** Generar la solicitud de trámite de duplicado a través de su **Campus Virtual**.
> - **Pago:** Realizar el pago por derecho de duplicado de diploma.
> - **Identificación:** Documento Nacional de Identidad (DNI) escaneado, vigente, legible y **ampliado al 150%**.
> - **Diploma original (entrega física):** Presentar el diploma deteriorado o mutilado.
> - **Fotografías (entrega física):** Dos (02) fotografías actuales con las mismas especificaciones detalladas arriba (tamaño pasaporte **3.5 x 4.5 cm**, a color, fondo blanco, traje sastre, sin anteojos y cabello sin cubrir vestimenta ni rostro).
>
> ### ¿Dónde se presentan los requisitos?
>
> - **Documentos digitales:** Deben remitirse al correo electrónico de la **Jefatura de Grados y Títulos** (previa generación de la solicitud en el Campus Virtual).
> - **Documentos físicos:** Las dos (02) fotografías actuales y, en el caso de tu colega, el diploma deteriorado o mutilado deben presentarse de manera presencial en la **Jefatura de Grados y Títulos**.
>
> Si necesitas confirmar el correo específico de la Jefatura de Grados y Títulos o validar algún detalle adicional de tu trámite, puedes comunicarte a través de **informes@uss.edu.pe** o mediante el **Campus Virtual**.

| Caso #21 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Normativa y Trámites`)**        |   [X]   |   [ ]   |   [ ]   |

---

### Caso #22

- **Módulo:** Normativa y Trámites | **Tipo:** monoturno | **Fuente oficial:** Reglamento de Grados y Títulos 2025 (Título V, Capítulo II, Artículos 25°, 26°, 27° y 28°)

**Pregunta del usuario:**

> Estimados, ya obtuve el dictamen de expedito para sustentar mi tesis. ¿Cuál es el plazo máximo para sustentar y su posible prórroga, con cuántos días de anticipación y en qué formatos debo enviar la tesis al Director de Escuela, y qué plazo debo esperar si saliera desaprobado?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los **artículos 25°, 26°, 27° y 28°** del Reglamento de Grados y Títulos (PP1-RE.09):
>
> 1. **Plazo tras dictamen de expedito (Art. 25°):** Tienes **seis (6) meses calendario** desde el día hábil siguiente de obtenido el dictamen. Puede prorrogarse previa solicitud al Decano o Director de Posgrado por **seis (6) meses adicionales como máximo**; vencido ese plazo pierdes el derecho y debes presentar un nuevo tema.
> 2. **Envío previo de la tesis (Art. 26°):** Debe remitirse en formatos **Word y PDF** al correo del Director de Escuela Profesional (o Director de Posgrado) con una antelación de **10 días hábiles** al acto de sustentación.
> 3. **Si resulta Deficiente / desaprobado (Art. 27° y 28°):** Puedes solicitar nueva fecha después de **30 días calendario** desde la desaprobación; el plazo máximo para sustentar la misma tesis vence al **un (1) año** contado desde la primera sustentación (la decisión del jurado es inimpugnable).

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> De acuerdo con el **Reglamento de Grados y Títulos** de la Universidad Señor de Sipán (Código PP1-RE.09, Versión 10, Vigencia 2025), Título V, Capítulo II (_De los Plazos_), se establecen las siguientes disposiciones para tu proceso de sustentación:
>
> ### 1. Plazo máximo para sustentar y prórroga (Art. 25°)
>
> - **Plazo ordinario:** Cuentas con un plazo de **seis (6) meses calendarios**, contados a partir del día hábil siguiente en que obtuviste el dictamen de expedito para la sustentación.
> - **Prórroga:** Este plazo puede prorrogarse por un máximo de **seis (6) meses adicionales**, previa solicitud dirigida al decano de tu facultad o al director de la Escuela de Posgrado, según corresponda.
> - **Vencimiento:** Si vence el plazo prorrogado sin haber sustentado, se pierde el derecho a sustentar dicha investigación y deberás presentar una investigación con un nuevo tema.
>
> ### 2. Envío de la tesis al Director de Escuela (Art. 26°)
>
> - **Anticipación:** Debes presentar el trabajo de investigación o tesis con una antelación de **10 días hábiles** respecto al acto de sustentación programado, a fin de que sea remitido al jurado evaluador (presidente, secretario y vocal).
> - **Formatos y medio de envío:** El documento debe enviarse en formato **Word y pdf** al correo electrónico del Director de Escuela Profesional o del Director de la Escuela de Posgrado, según corresponda.
>
> ### 3. Plazo de espera en caso de desaprobación (Art. 27° y Art. 28°)
>
> - **Para solicitar nueva fecha (Art. 27°):** Si obtienes la calificación de **Deficiente (desaprobado)**, deberás esperar un plazo de **30 días calendarios**, contados a partir de la fecha en que desaprobaste, para poder requerir una nueva fecha de sustentación.
> - **Plazo límite para la misma tesis (Art. 28°):** Si no solicitas una nueva fecha, el plazo para sustentar la misma tesis vence después de **un año** contado desde la fecha de tu primera sustentación. Transcurrido ese año, deberás presentar un nuevo tema de investigación y realizar los trámites correspondientes. Ten en cuenta que la decisión del jurado evaluador es inimpugnable.
>
> Para cualquier coordinación específica sobre tu programación o envío, te recomendamos comunicarte directamente con la Dirección de tu Escuela Profesional o escribir a **informes@uss.edu.pe**.

| Caso #22 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Normativa y Trámites`)**        |   [X]   |   [ ]   |   [ ]   |

---

### Caso #23

- **Módulo:** Normativa y Trámites | **Tipo:** monoturno | **Fuente oficial:** Reglamento del Estudiante 2025 (Título II, Artículos 8° y 9°)

**Pregunta del usuario:**

> Hola, estudio en pregrado y estoy pensando pedir un traslado interno a otra carrera dentro de la USS. ¿Por dónde se solicita, en cuántas horas debe pagarse la tasa administrativa, quién aprueba la resolución y qué escuelas profesionales no admiten traslado interno?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> Conforme a los **artículos 8° y 9°** del Reglamento del Estudiante (PP1-RE.01):
>
> 1. **Canal y plazo de pago:** Debes ingresar tu solicitud por **trámite en línea**, indicando el programa de estudios de origen y el de destino, y cancelar la tasa administrativa correspondiente en un plazo máximo de **48 horas**.
> 2. **Aprobación:** La solicitud se notifica al **Vicerrectorado Académico**, instancia que la aprueba y emite la resolución correspondiente (notificando a ambas facultades, Dirección de Registros Académicos, Jefatura de Finanzas y al interesado).
> 3. **Restricción expresa:** **No proceden** los traslados internos hacia las escuelas profesionales de **Medicina Humana** ni de **Enfermería**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento del Estudiante (Versión 05, 2025), Título II: De los Traslados Internos y Cambios de Modalidad, Artículos 8° y 9°**, el procedimiento y las condiciones para el traslado interno en pregrado son los siguientes:
>
> 1. **¿Por dónde se solicita?**
>    - Debes ingresar tu solicitud mediante **trámite en línea** en el Campus Virtual, indicando el programa de estudios de origen y el programa de estudios al que aspiras.
> 2. **Plazo para el pago de la tasa administrativa:**
>    - La tasa administrativa correspondiente (establecida en el Tarifario del Reglamento de Cobranza en **S/ 100** por concepto de _TRASLADO INTERNO ESTUDIANTES_) debe cancelarse en un plazo máximo de **48 horas**.
> 3. **¿Quién aprueba la resolución?**
>    - La solicitud se notifica al **Vicerrectorado Académico**, órgano encargado de su aprobación y de emitir la resolución correspondiente. Posteriormente, se notifica a la Facultad de origen y destino, a la Dirección de registros académicos, a la Jefatura de finanzas y al estudiante interesado.
> 4. **Escuelas profesionales que no admiten traslado interno:**
>    - No resulta procedente el traslado interno hacia las escuelas profesionales de **Medicina humana** y **Enfermería**.
>
> Para iniciar la gestión o realizar consultas adicionales sobre tu caso, puedes ingresar a tu Campus Virtual o comunicarte a través de **informes@uss.edu.pe**.

| Caso #23 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Normativa y Trámites`)**        |   [X]   |   [ ]   |   [ ]   |

---

### Caso #24

- **Módulo:** Normativa y Trámites | **Tipo:** multiturno | **Fuente oficial:** Reglamento del Estudiante 2025 (Título XI, Artículos 45° y 46°)

**Pregunta del usuario:**

> [Historial de Conversación Previo]
> Usuario: Buenas tardes, quisiera saber si al obtener una Beca Total en la USS quedo exonerado de pagar la matrícula y el derecho de beca, además de qué requisitos académicos exige el reglamento si ya soy estudiante de pregrado.
>
> Asistente: En el **Título XI (Artículos 45° y 46°)** del Reglamento del Estudiante (PP1-RE.01) se detallan tanto los conceptos cubiertos por la Beca Total como las condiciones académicas y económicas. ¿Eres estudiante que ya cursa ciclos regulares de pregrado y te encuentras dentro del tercio superior o programa PAD?
>
> [Consulta Final del Usuario a Responder]
> Sí, ya curso pregrado y estoy en el tercio superior con promedio aprobatorio. ¿La Beca Total cubre mi matrícula y qué requisitos adicionales establece el artículo 46°?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los **artículos 45° (inciso a) y 46°** del Reglamento del Estudiante (PP1-RE.01):
>
> 1. **Cobertura de la Beca Total (Art. 45° a):** Aplica **únicamente a la exoneración del pago de pensiones**. **No** exonera el pago de la **matrícula** (por ser un derecho de registro y no de enseñanza) ni el **derecho de beca** por semestre académico.
> 2. **Condiciones generales y académicas para estudiantes de pregrado (Art. 46° b):** Las becas totales o parciales de reinversión se otorgan únicamente a estudiantes con **bajos recursos económicos** que tengan alto rendimiento académico o deportivo, cumpliendo además con:
>    - Haber obtenido **promedio aprobatorio** en el periodo lectivo anterior.
>    - Ubicarse en el **tercio superior** de rendimiento académico en el periodo lectivo anterior o pertenecer al menos al **PAD del Instituto Peruano del Deporte**.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento del Estudiante (PP1-RE.01, Versión 05)**, Título XI: De las Becas y Categorías, se establece lo siguiente respecto a tu consulta:
>
> ### 1. Cobertura de la Beca Total (Artículo 45°, literal a)
>
> - **No cubre la matrícula ni el derecho de beca:** La Beca Total es una subvención que exonera únicamente el pago de las **pensiones** de enseñanza.
> - Por disposición normativa, no exonera el pago de la **matrícula** (considerada un derecho de registro y no de enseñanza) ni el **derecho de beca** por semestre académico.
>
> ### 2. Requisitos para estudiantes de pregrado (Artículo 46°, literal b y disposición final)
>
> Además de haber obtenido **promedio aprobatorio** y ubicarte en el **tercio superior** de rendimiento académico en el periodo lectivo anterior (o pertenecer, al menos, al PAD del Instituto Peruano del Deporte), debes cumplir con las siguientes condiciones:
>
> - **Situación económica:** El ingreso per cápita mensual de tu núcleo familiar durante el último año no debe superar dos (2) veces el valor de la línea de pobreza monetaria vigente al momento de otorgarse la beca.
> - **Condición de invicto:** Para todos los casos, es obligatorio no registrar cursos desaprobados ni inhabilitados en el ciclo lectivo anterior, lo cual incluye las actividades extracurriculares de **Actividades Integradoras** y **Tutoría**.
>
> _(Nota: Según el Artículo 48° del mismo reglamento, los detalles y procedimientos específicos sobre becas y categorías se rigen por el **Reglamento de Apoyo Estudiantil**. Para consultas sobre convocatorias o trámites vigentes, puedes comunicarte a través de **informes@uss.edu.pe** o los canales oficiales de atención)._

| Caso #24 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Normativa y Trámites`)**        |   [X]   |   [ ]   |   [ ]   |

---

### Caso #25

- **Módulo:** Normativa y Trámites | **Tipo:** monoturno | **Fuente oficial:** Reglamento del Estudiante 2025 (Título XIII, Capítulos I y II, Artículos 52° al 60°)

**Pregunta del usuario:**

> Hola SipánGPT, según el Régimen Disciplinario del Reglamento del Estudiante, ¿en qué categoría de falta (leve, grave o muy grave) se tipifican: 1) el plagio parcial o total, 2) suplantar a otro estudiante o usar smartwatch/audífonos para copiarse y 3) fumar o copiar sin dispositivos; y qué sanción corresponde a cada clase de falta?

**Respuesta Oficial de Referencia (_Ground Truth_):**

> De acuerdo con los **artículos 52° al 60°** del Reglamento del Estudiante (PP1-RE.01), la tipificación y las sanciones correspondientes son:
>
> 1. **Faltas Leves (Art. 53°) -> Sanción: Amonestación escrita (Art. 57° a y 58°):** Incluye copiar o facilitar copia en evaluaciones sin medios tecnológicos prohibidos (inc. a) y fumar tabaco en instalaciones prohibidas (inc. c).
> 2. **Faltas Graves (Art. 54°) -> Sanción: Suspensión temporal de 1 a 2 semestres académicos sin convalidación de cursos llevados fuera durante la sanción (Art. 57° b y 59°):** Incluye cometer **plagio total o parcial** en trabajos académicos (inc. f), falsificar/adulterar documentos o ingresar/consumir alcohol o estupefacientes.
> 3. **Faltas Muy Graves (Art. 55°) -> Sanción: Expulsión (separación definitiva sin derecho a readmisión, Art. 57° c y 60°):** Incluye **suplantar o hacerse suplantar** en exámenes (inc. d) y **copiarse empleando dispositivos tecnológicos** como smartwatches, audífonos, cámaras en lentes, doble celular o lapiceros con cámara (inc. i), además de la reincidencia en faltas graves.

**Respuesta Generada por Sipán-STAIR RAG (a evaluar):**

> Conforme al **Reglamento del Estudiante** (Versión 05), **Título XIII: Del Régimen Disciplinario**, la tipificación de las conductas consultadas y sus respectivas sanciones son las siguientes:
>
> ### 1. Tipificación de las faltas (Capítulo I: De las Faltas)
>
> 1. **Plagio total o parcial:**
>    - **Categoría:** **Falta Grave** (Artículo 54°, inciso f).
>    - **Detalle:** Se tipifica como falta grave cometer plagio total o parcial en la elaboración de los trabajos académicos.
> 2. **Suplantar a otro estudiante o usar smartwatch/audífonos para copiarse:**
>    - **Categoría:** **Falta Muy Grave** (Artículo 55°, incisos d e i).
>    - **Detalle:**
>      - **Inciso d):** Suplantar a otro estudiante o hacerse suplantar en los exámenes de las diferentes modalidades de enseñanza en la USS.
>      - **Inciso i):** Copiarse empleando dispositivos tecnológicos (como cámaras en lentes, audífonos, doble celular, lapiceros con cámara, _smartwatches_, entre otros).
> 3. **Fumar o copiar sin dispositivos:**
>    - **Categoría:** **Falta Leve** (Artículo 53°, incisos a y c).
>    - **Detalle:**
>      - **Inciso a):** Copiar o facilitar que otro se copie en los procesos de evaluación en los exámenes de las diferentes modalidades de estudio en la USS. _(Nota: El Artículo 55°, inciso j, también tipifica como falta muy grave copiarse mediante métodos como notas escondidas en la ropa, datos escritos en el cuerpo o ropa, copiar respuestas del compañero cercano o compartir respuestas por señas o códigos)._
>      - **Inciso c):** Fumar tabaco en las instalaciones de la USS donde esté prohibido hacerlo, de acuerdo con la Ley N.° 28705 modificada por la Ley N.° 29517.
>
> ---
>
> ### 2. Sanciones correspondientes (Capítulo II: De las Sanciones)
>
> De acuerdo con el **Artículo 57° (Clases de Sanciones)**, las sanciones aplicables según la clase de falta cometida son:
>
> - **Faltas Leves:** **Amonestación escrita** (comunicación escrita dirigida al estudiante, según el Artículo 58°).
> - **Faltas Graves:** **Suspensión temporal**.
> - **Faltas Muy Graves:** **Expulsión**.
>
> _Nota:_ La imposición de cualquier sanción disciplinaria queda registrada en el **Expediente del estudiante**.

| Caso #25 — Veredicto Manual `tesista_1` (marca `[X]`) | C (1.0) | P (0.5) | I (0.0) |
| :---------------------------------------------------- | :-----: | :-----: | :-----: |
| **Evaluación humana (`Normativa y Trámites`)**        |   [ ]   |   [X]   |   [ ]   |

---

## Resumen de Consolidación — Tesista 1 (`tesista_1`)

- **Total de casos calificados:** `25 / 25`
- **Conteo manual (`C / P / I`):** `20 C / 5 P / 0 I`
- **Exactitud humana calculada:** `90,00%`
- **Informe de concordancia generado:** [INFORME_METAEVALUACION_HUMANA.md](INFORME_METAEVALUACION_HUMANA.md)
