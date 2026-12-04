# Diagnóstico del informe final frente a `criterios.md`

Revisión de todo el proyecto `Om_final/`: `main.tex`, la portada, los 17 archivos de `capitulos/`, las 12 figuras de `figuras/`, `referencias.bib` y el PDF compilado (51 páginas). Fecha: 2026-12-04.

**Leyenda:** ✅ cumple · ⚠️ cumple a medias / riesgo de bajar de nivel · ❌ no cumple o no aparece en el PDF

---

## 1. Hallazgos críticos (resolver primero)

| # | Problema | Dónde | Criterios afectados |
|---|----------|-------|---------------------|
| C1 | **Los capítulos 1 a 7 no están en el PDF.** `main.tex` solo incluye del 08 en adelante. Por eso faltan la introducción, el marco conceptual, la ficha empresarial, el mapa de procesos, la misión y visión, el diagnóstico (PESTEL/FODA) y los asuntos estratégicos. El PDF empieza en "1 Formulación de objetivos y estrategias". | `main.tex` | Todo el bloque 1 (20 %), G2, 2.6, 8.1 |
| C2 | **La numeración del texto no coincide con la del PDF.** Como faltan los capítulos 1 a 7, el capítulo de objetivos queda como sección 1, el de KPI como 2, etc. Aun así, el texto menciona "Cap. 8", "Cap. 9", "capítulos 6 y 7", "capítulos 8 y 9", "capítulo anterior", y la columna "Capítulo" del anexo B usa números que no existen. | `10_bpm.tex` (tabla ciclo BPM), `12_calidad_iso9001.tex` (tabla de cláusulas), `08_objetivos_estrategias.tex` l.3, `15_conclusiones.tex` (tabla de cumplimiento), `anexos.tex` (tabla de supuestos) | 8.4, G2 |
| C3 | **Hay 6 recuadros "Insertar captura" en el PDF.** La carpeta `evidencias/` no existe, así que la macro `\evidencia` dibuja un marcador vacío en lugar de la imagen. Afecta las capturas de Tasklist, del formulario de análisis, de Operate, de la consola del robot, de la notificación y de la Oficina Virtual. El informe dice que hay evidencias que no se ven. | `10_bpm_prototipo.tex`, `11_rpa.tex`, `anexos.tex` | 8.3, 4.x, 3.3, G1 (aspecto de borrador) |
| C4 | **Solo 5 de los 10 objetivos BSC tienen KPI.** I1, I2, P4, F1 y F2 no tienen indicador, línea base, meta ni responsable. La rúbrica 2.3 lo pide para *cada* objetivo, y la nota "Excelente" pide "cuatro perspectivas correctas… indicadores, metas". Las perspectivas financiera y de aprendizaje no tienen ningún KPI. | `09_kpi.tex` | 2.3, nivel Excelente del bloque 2 |
| C5 | **El BPMN tiene problemas de notación que pueden costar los −5 pts de G6:** (a) no hay pool con nombre: el "Usuario" va como carril dentro de la misma organización, cuando debería ser un pool aparte unido por flujos de mensaje (las conclusiones lo reconocen como trabajo futuro); (b) la compuerta exclusiva abre dos ramas pero no las cierra con una compuerta de unión: las dos llegan directo a la tarea "Elaborar y emitir resolución" (unión implícita, que se considera mala práctica); (c) el plazo regulatorio no se modela con eventos de temporizador. | `figuras/bpmn_asis.tex`, `figuras/bpmn_tobe.tex` | G6, 3.4 |
| C6 | **El texto de los diagramas BPMN es muy pequeño.** Las tareas van a 5,6 pt y las etiquetas a 6 pt, en página horizontal. En pantalla se leen, pero impresos quedan al límite. Pasa lo mismo con el Gantt (números de mes en `\tiny`) y con la arquitectura RPA, que se reduce con `\resizebox`. | `figuras/bpmn_*.tex`, `figuras/roadmap_gantt.tex`, `figuras/rpa_arquitectura.tex` | G5 (−2 pts) |

---

## 2. Revisión criterio por criterio

### 0. Requisitos generales
| Criterio | Estado | Observación |
|---|---|---|
| G1 PDF/DOCX | ✅ | El PDF compila sin errores. Los recuadros vacíos de C3 lo hacen ver inacabado. |
| G2 Secuencia Diagnóstico → … → Calidad | ❌ | Falta el Diagnóstico en el PDF (C1). El orden del resto también difiere: la rúbrica pone Mejora continua antes que Calidad, y el informe pone Calidad (cap. 12) antes que Roadmap (cap. 13). Conviene justificarlo o reordenar. |
| G3 Verificado / estimado / propuesta | ✅ | Muy bien resuelto: marcas `(*)` y `(sim.)`, notas sobre los datos en cada capítulo y anexo B de supuestos. Falta la tercera categoría de la rúbrica, "**propuesta del equipo**", como etiqueta homogénea; hoy aparece en prosa ("propuesta del equipo"). |
| G4 Fuentes y bibliografía | ⚠️ | Las citas funcionan con biblatex. Pero `\nocite{*}` hace que la bibliografía muestre fuentes que el PDF no cita: `kaplan`, `rcd066`, `rcd003`, `rcd061` y `sedapar-memoria` solo se citan en los capítulos 6 o 7, que están excluidos, y `kaplan` y `sedapar-memoria` no se citan en ningún capítulo. Al incluir los capítulos 1–7 se resuelve en parte. Faltan citas en el marco conceptual (BSC → `kaplan`; BPM → `cbok`) y en la ficha empresarial (→ `sedapar-memoria`). |
| G5 Diagramas legibles | ⚠️ | Ver C6. |
| G6 BPMN 2.0 correcto | ⚠️/❌ | Ver C5. |

### 1. Diagnóstico organizacional (20 %): hoy fuera del PDF
Los puntos siguientes evalúan el contenido de los capítulos 01–07 *suponiendo que se incluyan*.

| Criterio | Estado | Observación |
|---|---|---|
| 1.1 Ficha: misión, visión, clientes, estructura, fuentes | ⚠️ | Tiene misión, visión, servicios y usuarios. **Falta la estructura organizacional** (organigrama o descripción de gerencias). La ficha no cita fuentes y la misión y la visión no indican de dónde salen (portal o memoria anual). |
| 1.2 Cada dato marcado público / campo / supuesto | ⚠️ | El diagnóstico solo usa datos públicos con cita. No hay una columna o etiqueta explícita "público / levantado en campo / supuesto" en la ficha ni en el mapa de procesos. |
| 1.3 FODA / PESTEL justificado | ✅/⚠️ | FODA completo con fuentes. El PESTEL omite los factores Social y Tecnológico; está justificado, pero queda incompleto. Se puede completar con fuentes públicas (INEI, penetración de internet, etc.). |
| 1.4 ≥2 problemas y ≥2 oportunidades con evidencia | ✅ | 6 debilidades y 2 oportunidades, todas con fuente. |
| 1.5 Hallazgos con ID, evidencia codificada e implicación | ⚠️ | Tienen ID (F1, D1…) y cita, pero **no hay un código de evidencia propio** (p. ej. EV-01 con URL y fecha de consulta). La implicación estratégica está en la tabla de asuntos, no junto a cada hallazgo. El anexo A, "Matriz de fuentes", sirve de base: falta numerar EV-xx y agregar la fecha de consulta. |
| 1.6 Objetivos alineados con misión, visión y hallazgos | ✅ | Matriz asuntos→objetivos y tabla misión→perspectivas. |
| 1.7 Mapa de procesos señalando los que influyen en hallazgos | ⚠️ | Solo resalta "Atención al cliente y reclamos". No marca los otros procesos ligados a los hallazgos: Gestión comercial/facturación (D1, D4), Distribución (D3, D6), Relación con SUNASS (A1). |

### 2. Balanced Scorecard (20 %)
| Criterio | Estado | Observación |
|---|---|---|
| 2.1 Cuatro perspectivas | ✅ | |
| 2.2 ≥2 objetivos por perspectiva | ✅ | 10 objetivos (I 2, P 4, C 2, F 2), en infinitivo y con origen. |
| 2.3 KPI, línea base, meta, plazo, responsable, iniciativa y **código de evidencia** por objetivo | ❌ | Ver C4. Los 10 KPI que sí existen tienen todo **menos el código de evidencia**. |
| 2.4 Mapa estratégico gráfico | ✅ | En el título y el subtítulo dice "**preliminar**": quitar esa palabra en el informe final. |
| 2.5 Explicación de por qué cada relación causa-efecto es plausible | ❌ | Solo hay un párrafo genérico ("de abajo hacia arriba…"). Hacen falta una tabla o lista con las 12 flechas del mapa (I1→P1, I2→C2, P3→F2, …) y la razón de cada una en SEDAPAR. |
| 2.6 Justificación hallazgos → objetivos | ✅ | Existe la matriz de trazabilidad (asuntos × objetivos), pero depende del capítulo 7, hoy ausente. |

### 3. BPM (15 %)
| Criterio | Estado | Observación |
|---|---|---|
| 3.1 Proceso crítico justificado y ligado a objetivo BSC | ✅ | Matriz ponderada con criterios y enlace a P1/E1. Ajuste menor: "Solicitud de nueva conexión" da 2,55 y se muestra como 2,5; con redondeo normal sería 2,6. |
| 3.2 AS-IS documentado (inicio/fin, actores, E/S, actividades, decisiones, **controles**, problemas, evidencia) | ⚠️ | Tiene casi todo en la ficha del proceso y la tabla PA1–PA7. **Faltan los controles del AS-IS** (qué se verifica hoy y quién lo hace) y una evidencia real del proceso actual: los problemas son "simulados" y no hay levantamiento. |
| 3.3 Diagramas exportados y legibles | ⚠️ | Están en TikZ, no exportados desde Camunda o Bizagi. Ver C6. Los `.bpmn` que se mencionan (`SEDAPAR_reclamos_ASIS.bpmn`, `_TOBE.bpmn`) no están en la carpeta. Si se entregan aparte, conviene decirlo. |
| 3.4 Eventos, ≥5 tareas, decisión, compuertas, carriles | ⚠️ | Cumple los mínimos (9 tareas, una compuerta, carriles). Los defectos de notación de C5 pueden restar puntos. |
| 3.5 Comparación AS-IS / TO-BE: causa, cambio, KPI de control, documentación | ⚠️ | La información está repartida en tres tablas (problemas, mejoras, tiempos) y un párrafo. Falta **una tabla única** con las columnas Problema → Cambio → KPI de control → Documento (PR-ATC-01, F-ATC-0x). |
| 3.6 Cambios con justificación, beneficios y KPI | ⚠️ | El KPI de cada mejora (M1–M6) solo aparece en un párrafo y no tiene beneficio esperado por mejora. Agregar dos columnas a la tabla de mejoras. |
| 3.7 Ciclo BPM y BPM CBOK | ✅ | La tabla del ciclo BPM tiene números de capítulo incorrectos (C2) y menciona "Capítulos siguientes" sin referencias. |
| 3.8 Requisitos HW/SW | ✅ | Hay una contradicción: la tabla de modelado dice "Bizagi Modeler u otras" y "Windows 10/11", mientras que el prototipo se hizo en Camunda Modeler y el robot corre en cualquier sistema. Unificar. |

### 4. RPA (10 %)
| Criterio | Estado | Observación |
|---|---|---|
| 4.1 Actividades automatizables | ✅ | La tabla de evaluación es buena. El encabezado de la columna "Decisión" es ambiguo: ¿significa "se automatiza"? |
| 4.2 Sustento técnico | ✅ | Fichas de robot, reglas, parámetros y pruebas T1–T9. Comprobación: en T1, 41/17,2 da +138 %, no +139 %; revisar el promedio exacto. |
| 4.3 Arquitectura | ✅ | |
| 4.4 Beneficios cuantificables | ✅ | Revisé los cálculos y son coherentes (530 h, S/ 5 950, 5,0 meses, S/ 41 400). |
| Evidencias | ❌ | Ver C3: las capturas del robot y de la notificación están vacías. |

### 5. Mejora continua y Roadmap (10 %)
| Criterio | Estado | Observación |
|---|---|---|
| 5.1 Roadmap con método | ✅ | PDCA. |
| 5.2 Cronograma, responsables, indicadores | ✅ | |
| 5.3 Relación con BPM y BSC | ⚠️ | Hay inconsistencias de códigos; ver la sección 3. |
| 5.4 Gantt | ✅ | Revisar el tamaño de letra (C6). |
| 5.5 RACI coherente con los responsables del BSC | ⚠️ | El rol "**Comunicaciones**", inductor de P2.01 y responsable de INI3, no aparece en la RACI. El rol "**Calidad**" sí aparece en la RACI pero no en ningún responsable anterior. Tampoco hay responsables para I1, I2, F1, F2 y P4 (consecuencia de C4). |

### 6. Calidad / ISO 9001 (10 %)
| Criterio | Estado | Observación |
|---|---|---|
| 6.1–6.4 | ✅ | Capítulo sólido: cláusulas 4–10, procesos, documentos codificados, puntos de control, matriz de riesgos e ISO/IEC 25010. Solo corregir los números de capítulo de la tabla de cláusulas (C2). |

### 7. Conclusiones y lecciones (15 %)
| Criterio | Estado | Observación |
|---|---|---|
| 7.1 Conclusiones críticas e integradoras | ⚠️ | Cubren todos los componentes, pero son mayormente **descriptivas y positivas**. Para el nivel "Excelente" faltan juicio crítico, tensiones y límites, por ejemplo: el área de reclamos no controla las causas raíz; el BSC solo mide 2 perspectivas; la validez depende de datos simulados. |
| 7.2 Controles futuros, seguimiento y **normalización organizacional** | ⚠️ | Hay "Trabajo futuro", pero no se habla de cómo institucionalizar el cambio: dueño del proceso, revisión por la dirección, auditoría interna, actualización del MOF o de los procedimientos. |
| 7.3 Lecciones aprendidas | ✅ | |
| 7.4 Evidencia de trabajo colaborativo | ⚠️ | La tabla de participación tiene **4 integrantes**, pero la portada lista **5**: falta **Cruz Kana, Pamela Greis**. Se mencionan actas y un plan de trabajo que no figuran en los anexos. |
| Tabla "Cumplimiento de los objetivos" | ❌ | Solo evalúa los 4 objetivos específicos del **diagnóstico**, porque la introducción sigue redactada como el "avance" de la etapa de diagnóstico. Hay que reescribir el objetivo general y los específicos para todo el proyecto (BSC, BPM, RPA, ISO, roadmap) y actualizar esta tabla. |

### 8. Trazabilidad y evidencias
| Criterio | Estado | Observación |
|---|---|---|
| 8.1 Cadena completa evidencia → … → verificación | ⚠️ | Los eslabones existen por separado (asuntos→objetivos, objetivos→KPI, actividades→iniciativas→mejoras→KPI), pero nunca se muestra la cadena completa. |
| 8.2 Matriz de trazabilidad de extremo a extremo (recomendado 3) | ❌ | No existe. Propuesta: una tabla con 3 filas (p. ej. D1 / D3 / D4) y columnas EV → Hallazgo → Asunto → Objetivo → KPI/meta → Proceso → Problema AS-IS → Mejora TO-BE → Verificación (prueba o hito). |
| 8.3 Evidencias del levantamiento en anexos | ❌ | No hubo trabajo de campo (se admite en las limitaciones) y las capturas están vacías (C3). Como mínimo hay que incluir las capturas fechadas de las fuentes web y de la Oficina Virtual, y las actas de reunión. |
| 8.4 Códigos, cifras y responsables consistentes | ⚠️ | Ver la sección 3. |
| 8.5 Sin datos de ejemplo de la guía como reales | ✅ | No aparece el ejemplo "48 h → 24 h" ni otro similar. Los datos simulados están marcados. |

---

## 3. Inconsistencias de códigos y contenido (8.4)

1. **INI2 / E1** dice "Automatizar con RPA el **registro** de reclamos". El robot real no registra: valida y consolida el historial, y notifica y controla plazos. Ajustar la redacción de la iniciativa en `09_kpi.tex` y en la tabla de iniciativas de `13_roadmap.tex`.
2. **M6** (notificación de la *resolución* del reclamo) aparece ligada a la estrategia **E2**, que trata de *interrupciones del servicio*. Lo mismo pasa en la ficha del proceso ("E2 en el aviso de resultados"), en la actividad A6 (KPI P2.01, que mide cortes programados) y en A7 ("Registro de interrupciones", mejora M6). Hay que separar la notificación de reclamos de la notificación de cortes.
3. **Introducción** (`01_introduccion.tex`): dice "El alcance del presente **avance** abarca la Etapa de diagnóstico" y "se prevé complementar con entrevistas". Es texto de una entrega anterior.
4. **Marco conceptual** (`02`): no define RPA, BPMN 2.0 ni ISO 9001 / ISO 25010, que son la mitad del informe.
5. **Portada**: los nombres llevan porcentajes, "(100)", "(0)", "(90)". Si es la coevaluación interna, no debería ir en la portada del informe.
6. La RACI dice que sus roles "coinciden con los responsables de las iniciativas y con los inductores". No es del todo cierto: ver 5.5.
7. "**Mapa estratégico preliminar**" en un informe final.
8. El capítulo `06` sigue citando `rcd066/003/061`, pero si queda excluido esas fuentes aparecen en la bibliografía sin cita (`\nocite{*}`).

---

## 4. Plan de corrección sugerido (por impacto en nota)

| Prioridad | Acción | Criterios | Esfuerzo |
|---|---|---|---|
| 1 | Incluir los capítulos 01–07 en `main.tex` y reemplazar los números de capítulo escritos a mano por `\ref{}` | C1, C2, G2, bloque 1 | Bajo |
| 2 | Crear `evidencias/` con las 6 capturas, o eliminar las figuras que no se tengan | C3, 8.3 | Medio (depende del equipo) |
| 3 | Corregir el BPMN: pool del Usuario con flujos de mensaje, compuerta de unión y, opcionalmente, un temporizador de plazo; subir el tamaño de letra | C5, C6, G5, G6 | Medio |
| 4 | Definir KPI (con meta, responsable e iniciativa) para I1, I2, P4, F1 y F2, y agregar una columna "Código de evidencia" | C4, 2.3, 5.5 | Medio |
| 5 | Agregar una tabla de justificación de las relaciones causa-efecto del mapa estratégico y quitar "preliminar" | 2.4, 2.5 | Bajo |
| 6 | Crear la matriz de trazabilidad de extremo a extremo (3 cadenas) y codificar las evidencias EV-xx en el anexo A, con fecha de consulta | 8.1, 8.2, 1.5 | Medio |
| 7 | Reescribir los objetivos de la introducción para todo el proyecto y actualizar la tabla de cumplimiento | 7.1, G2 | Bajo |
| 8 | Unificar la tabla AS-IS/TO-BE (problema → cambio → KPI → documento → beneficio) y agregar los controles del AS-IS | 3.2, 3.5, 3.6 | Bajo |
| 9 | Corregir las inconsistencias de códigos de la sección 3 (INI2, M6/E2, A6, A7, roles de la RACI) | 8.4, 5.5 | Bajo |
| 10 | Completar la ficha (estructura organizacional y fuentes), marcar los datos como público/campo/supuesto y resaltar en el mapa los procesos ligados a los hallazgos | 1.1, 1.2, 1.7 | Bajo–medio |
| 11 | Hacer las conclusiones más críticas, agregar normalización organizacional e incluir a Pamela en la tabla de participación; revisar los porcentajes de la portada | 7.1, 7.2, 7.4 | Bajo |
| 12 | Completar el marco conceptual (RPA, BPMN, ISO) con citas y completar el PESTEL (S, T) | G4, 1.3 | Bajo |
