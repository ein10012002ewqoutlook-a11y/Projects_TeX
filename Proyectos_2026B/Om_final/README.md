# Proyecto final de Organización y Métodos: BSC y mejora de procesos en SEDAPAR S.A.

Informe funcional-técnico y prototipo ejecutable del proyecto final del curso **Organización y Métodos** (Escuela Profesional de Ingeniería de Sistemas, UNSA, semestre 2026-B). El trabajo lo hizo un equipo de cinco estudiantes y se entrega el **09/12/2026**.

---

## 1. Proyecto

Es una **consultoría empresarial académica** sobre **SEDAPAR S.A.**, la empresa de agua potable y alcantarillado de la región Arequipa. El estudio se centra en el **Área de Servicio al Cliente y Reclamos**, que es donde el usuario nota directamente la calidad del servicio y donde SUNASS, el regulador, fija plazos y sanciona incumplimientos.

El problema de partida, tomado de fuentes públicas, es que SEDAPAR acumula observaciones, multas y medidas correctivas de SUNASS por **facturación**, **avisos de cortes** y **metas de gestión**. Detrás de esas observaciones hay causas operativas: el 37 % de los micromedidores es obsoleto y el agua no facturada supera el 30 %.

El proyecto responde con una propuesta integrada en cinco etapas:

```
 Diagnóstico            Planeamiento         Gestión por        Automatización     Calidad y
 organizacional   ──►   estratégico    ──►   procesos     ──►   (RPA)        ──►   mejora continua
 FODA · PESTEL          Balanced             BPMN AS-IS /       2 robots sobre     ISO 9001 · ISO/IEC 25010
 hallazgos con          Scorecard:           TO-BE del          Camunda 8          roadmap PDCA · Gantt
 evidencia (EV-xx)      objetivos, mapa,     proceso crítico                       matriz RACI
                        KPI, metas           + prototipo
```

El **proceso crítico** elegido es la *atención de reclamos por facturación*. Se modeló en su estado actual (AS-IS) y en el propuesto (TO-BE). El TO-BE se ejecuta en **Camunda 8**, con formularios para el personal y un robot de software que valida y consolida datos y luego notifica y controla los plazos.

> **Carácter simulado.** El diagnóstico usa fuentes públicas citadas. No hubo trabajo de campo en la empresa, así que las líneas base, metas, tiempos, costos y datos del prototipo son **simulados o supuestos** y el informe los marca como tales. No representan información real de SEDAPAR.

---

## 2. Estructura de la carpeta

```
Om_final/
├── main.tex, preambulo.tex, portada.tex   Documento principal, paquetes/macros y portada
├── referencias.bib                        Bibliografía (biblatex, estilo autor-año)
├── .latexmkrc                             Configuración de compilación
├── main.pdf                               Informe compilado
├── capitulos/                             Un archivo .tex por capítulo y anexos
├── figuras/                               Figuras en TikZ (BPMN, mapas, Gantt, KPI…)
├── img/                                   Capturas de evidencia del prototipo
├── imagenes/                              Escudo de la UNSA
├── prototipo/
│   ├── bpmn/                              Modelos AS-IS (descriptivo) y TO-BE (ejecutable)
│   ├── formularios/                       3 formularios de Camunda (.form)
│   └── rpa/                               Robot (workers_rpa.mjs) y su README
├── hojas_calculo/                         Excel del BSC y plan de trabajo
├── herramientas/                          gen_bpmn.py y respaldos de BPMN/formularios
├── revision/                              Rúbrica, diagnósticos de revisión y prompts
└── build/                                 Archivos auxiliares de LaTeX (generados)
```

---

## 3. El informe (LaTeX)

### 3.1 Compilar

```bash
latexmk -pdf main.tex
```

Hace falta una distribución TeX con `biber`, porque la bibliografía usa biblatex. Los auxiliares van a `build/` y el PDF queda en la raíz (`main.pdf`, unas 87 páginas). Para empezar desde cero, borra `build/`.

### 3.2 Contenido

| N.º | Archivo | Capítulo | Qué aporta |
|---|---|---|---|
| 1 | `01_introduccion` | Introducción | Objetivos, alcance, metodología y nota sobre datos simulados |
| 2 | `02_marco_conceptual` | Marco conceptual | BSC, FODA/PESTEL, BPM, BPMN 2.0, RPA, ISO 9001 e ISO/IEC 25010, mejora continua |
| 3 | `03_ficha_empresarial` | Ficha empresarial | Datos de la empresa con su tipo (público / supuesto) y estructura supuesta |
| 4 | `04_mapa_procesos` | Mapa de procesos | Procesos estratégicos, misionales y de apoyo |
| 5 | `05_mision_vision` | Misión y visión | Texto institucional y su relación con las perspectivas del BSC |
| 6 | `06_diagnostico` | Diagnóstico | PESTEL, FODA con evidencias y hallazgos ubicados en el mapa |
| 7 | `07_asuntos_estrategicos` | Asuntos estratégicos | 7 asuntos derivados del FODA |
| 8 | `08_objetivos_estrategias` | Objetivos y estrategias | 10 objetivos en 4 perspectivas, mapa estratégico y causa-efecto |
| 9 | `09_kpi` | KPI y metas | 20 KPI, iniciativas INI1–INI9, medición simulada y semáforo |
| 10 | `10_bpm` + `10_bpm_prototipo` | BPM | Proceso crítico, AS-IS, TO-BE, comparación, requisitos y prototipo |
| 11 | `11_rpa` | RPA | Actividades automatizables, diseño de los robots, arquitectura, pruebas y beneficios |
| 12 | `12_calidad_iso9001` | Calidad / ISO 9001 | Documentos, puntos de control, riesgos e ISO/IEC 25010 |
| 13 | `13_roadmap` | Roadmap | Plan PDCA de 24 meses con Gantt |
| 14 | `14_matriz_raci` | RACI | Responsabilidades por actividad del roadmap |
| 15 | `14b_trazabilidad` | Trazabilidad | Tres cadenas completas, de la evidencia a la verificación |
| 16 | `15_conclusiones` | Conclusiones | Conclusiones, controles futuros, lecciones y participación |
| A–E | `anexos` | Anexos | Fuentes (EV-01…EV-11), supuestos, archivos, plan de trabajo y actas, evidencias |

Todos los capítulos siguen una misma cadena de códigos, y así se rastrea cada decisión de principio a fin:

```
Evidencia EV-xx → Hallazgo FODA (D/O/A) → Asunto estratégico → Objetivo BSC → KPI y meta
              → Problema del proceso (PA) → Mejora TO-BE (M) → Control ISO (PC) → Actividad del roadmap (A)
```

### 3.3 Convenciones

- **Marcas de datos** en tablas: `(*)` dato documentado · `(sim.)` simulado · `(sup.)` supuesto del equipo · `(prop.)` propuesta del equipo.
- **Capturas:** `\evidencia[opciones]{archivo}{pie}{etiqueta}` (definida en `preambulo.tex`) inserta una imagen de `img/` con marco. Si el archivo no existe, muestra un recuadro "Insertar captura". Las opciones permiten recortar, por ejemplo `trim=265 0 234 0, clip` (1 px = 0,75 bp).
- **Mapa de procesos:** `\mapahallazgostrue` muestra las etiquetas de hallazgos. Solo se activa en el capítulo 6.
- **Idioma:** babel en español con `es-tabla`, para que los pies digan "Tabla" y no "Cuadro".
- **Bibliografía:** autor-año, sin guiones para autores repetidos (`dashed=false`).

---

## 4. El prototipo (Camunda 8 + RPA)

### 4.1 Arquitectura

```
 Usuario (simulado con curl)                 Personal (navegador)
   │  mensaje "reclamo-recibido"                 │  Tasklist: formularios
   ▼                                             ▼
 ┌─────────────────────────────────────────────────────────┐
 │  Camunda 8 (c8run, localhost:8080)                      │
 │  Zeebe (motor) · Tasklist · Operate · API REST v2       │
 └─────────────────────────────────────────────────────────┘
   ▲  trabajos pendientes / resultados (API REST v2)
   │
 ┌─────────────────────────────────────────────────────────┐
 │  Robot RPA: prototipo/rpa/workers_rpa.mjs (Node.js ≥18) │
 │  validar-historial · notificar-plazos                   │
 │  historial de consumo simulado dentro del robot         │
 └─────────────────────────────────────────────────────────┘
```

### 4.2 Flujo del proceso TO-BE

```
Reclamo recibido ─► Asistir y registrar (👤 form 1) ─► Validar datos y consolidar historial (🤖)
   ─► Analizar caso (👤 form 2) ─► ¿Requiere inspección?
          ├─ Sí ─► Inspeccionar (manual) ─► Registrar informe (👤 form 3) ─┐
          └─ No ───────────────────────────────────────────────────────────┤
                                                                           ▼
          Elaborar y emitir resolución (manual) ─► Notificar y controlar plazos (🤖) ─► Fin
```

👤 tarea de usuario en Tasklist · 🤖 tarea de servicio que atiende el robot.

### 4.3 Qué hace el robot

| Trabajo | Qué hace |
|---|---|
| `validar-historial` | Valida el formato (nombre, DNI de 8 dígitos, suministro numérico, periodo). Genera 6 meses de historial simulado y reproducible a partir de suministro y periodo. Calcula la variación del consumo, marca una alerta si es de 30 % o más, sugiere inspección y fija la fecha límite a 15 días hábiles. |
| `notificar-plazos` | Determina si la respuesta está dentro del plazo, publica el mensaje `notificacion-resolucion` (clave: suministro) y deja el resumen de la notificación. |

El umbral de 30 %, el plazo de 15 días hábiles y el historial son **supuestos del prototipo**.

### 4.4 Puesta en marcha (resumen)

```bash
# 1. Motor (si está apagado)
cd ~/Camunda/c8run-8.10.0-alpha5 && ./start.sh

# 2. Desplegar desde Camunda Modeler (botón Deploy, no Run):
#    prototipo/bpmn/SEDAPAR_reclamos_TOBE.bpmn y los 3 .form de prototipo/formularios/

# 3. Robot (dejar la terminal abierta; un solo robot a la vez)
node prototipo/rpa/workers_rpa.mjs

# 4. Crear un reclamo
curl -u demo:demo -X POST http://localhost:8080/v2/messages/publication \
  -H 'Content-Type: application/json' \
  -d '{"name":"reclamo-recibido","correlationKey":"","timeToLive":0}'
```

Después, las tareas se trabajan en `http://localhost:8080/tasklist` y la instancia se sigue en `http://localhost:8080/operate` (usuario y contraseña `demo`). La guía completa paso a paso, con variables, puertos y solución de problemas, está en [`prototipo/rpa/README.md`](prototipo/rpa/README.md).

> El modelo AS-IS (`SEDAPAR_reclamos_ASIS.bpmn`) es solo descriptivo y no se despliega.

---

## 5. Herramientas

**`herramientas/gen_bpmn.py`** genera, a partir de un mismo layout, las figuras TikZ de los BPMN (`figuras/bpmn_asis.tex`, `figuras/bpmn_tobe.tex`) y los archivos `.bpmn` del prototipo.

```bash
python3 herramientas/gen_bpmn.py .            # desde Om_final/
```

Guarda un hash de cada archivo generado en `herramientas/.bpmn_generado.sha256`. Si un archivo se modificó a mano, por ejemplo desde Camunda Modeler, el script se detiene sin escribir nada.

> ⚠️ **No usar `--force`:** sobrescribiría los cambios hechos en el Modeler a los `.bpmn` del prototipo.

**`herramientas/respaldos/`** guarda las versiones originales de los BPMN y formularios, anteriores a las correcciones para Camunda 8.

---

## 6. Hojas de cálculo

| Archivo | Contenido |
|---|---|
| `hojas_calculo/BSC_SEDAPAR.xlsx` | Cuadro de mando: misión y visión, objetivos, mapa, matriz de 20 KPI, metas, tablero, fichas y supuestos y fuentes |
| `hojas_calculo/Plan_de_trabajo_SEDAPAR.xlsx` | Actividades, responsables, cronograma y reuniones (corresponde al anexo D) |

---

## 7. Revisión de calidad

| Archivo | Uso |
|---|---|
| `revision/criterios.md` | Rúbrica del informe desglosada en criterios verificables |
| `revision/diagnostico.md` | Primera revisión del informe frente a la rúbrica |
| `revision/resultados.md` | Revisión posterior: estado por criterio y registro de cambios |
| `revision/prompts/` | Prompts usados para continuar el BSC y el prototipo con otros asistentes |

---

## 8. Equipo

| Integrante | Aporte principal |
|---|---|
| Apaza Chambi, Willian Elmer | Modelos BPMN AS-IS y TO-BE, asuntos estratégicos, compilación del informe |
| Capatinta Almanza, Camilo Bladimir Alexander | RPA, revisión de modelos en Camunda, requisitos, matriz RACI |
| Cruz Kana, Pamela Greis | Calidad de software e ISO 9001, organización del Drive, presentación |
| Quispe Balcon, Martha Beatriz | Diagnóstico (PESTEL y FODA), objetivos y mapa estratégico, Excel del BSC, conclusiones, ensayo de sustentación |
| Velo Poma, Yamira Yesica | Fuentes y evidencias, indicadores y metas, roadmap y Gantt, plan de trabajo y actas |

Docente: Bornas Rios, William Milton.
