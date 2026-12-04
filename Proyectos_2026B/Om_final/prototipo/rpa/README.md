# Prototipo TO-BE en Camunda 8 — Atención de reclamos por facturación (SEDAPAR S.A.)

Prototipo académico (curso Organización y Métodos, UNSA) que ejecuta la versión
mejorada (TO-BE) del proceso **"Atención de reclamos por facturación"** en un motor
Camunda 8 local. Esta carpeta contiene el **robot RPA simulado** (`workers_rpa.mjs`)
que atiende las tareas de servicio del proceso.

> **Aviso:** el historial de consumo, el umbral de alerta (30 %), el plazo de
> respuesta (15 días hábiles) y el canal de notificación son **datos simulados y
> supuestos** del prototipo. No son datos reales de SEDAPAR ni provienen de su
> sistema comercial.

---

## 1. Estructura de archivos

```
Om_final/prototipo/
├── bpmn/
│   ├── SEDAPAR_reclamos_TOBE.bpmn   # modelo ejecutable (se despliega)
│   └── SEDAPAR_reclamos_ASIS.bpmn   # modelo descriptivo (NO se despliega)
├── formularios/
│   ├── form-registro-reclamo.form   # tarea TOBE_t2
│   ├── form-analisis-caso.form      # tarea TOBE_t4
│   └── form-informe-tecnico.form    # tarea TOBE_t6
└── rpa/
    ├── workers_rpa.mjs              # robot RPA (job workers)
    └── README.md                    # este archivo
```

## 2. Componentes y quién hace qué

| Papel en la realidad | En el prototipo |
|---|---|
| Ciudadano / Oficina Virtual (cliente) | El comando `curl` que publica el mensaje `reclamo-recibido` |
| Motor de procesos (servidor) | **c8run** (Zeebe) en `http://localhost:8080` |
| Personal de Atención al Cliente, Gestión Comercial y Área Técnica | Usuario en **Tasklist** (`/tasklist`) |
| Robot RPA | `workers_rpa.mjs` (este directorio) |
| Supervisión y seguimiento | **Operate** (`/operate`) |
| Sistema comercial (historial de consumo) | Datos simulados dentro del worker |

| Servicio | Dirección / puerto |
|---|---|
| API REST del motor | `http://localhost:8080/v2/` |
| gRPC (Zeebe) | puerto `26500` |
| Conectores | puerto `8086` |
| Operate | `http://localhost:8080/operate` |
| Tasklist | `http://localhost:8080/tasklist` |
| Credenciales | usuario `demo`, contraseña `demo` |
| Worker RPA | no abre puertos: es un cliente que consulta al motor en `:8080` |

## 3. Flujo del proceso (pool ejecutable `Process_TOBE`)

```
[Reclamo recibido] ──► Asistir y registrar ──► Validar datos y consolidar ──► Analizar caso con
  (mensaje)             en sistema único        historial (RPA)  🤖            información consolidada
  TOBE_s2               TOBE_t2  👤 form 1       TOBE_t3                       TOBE_t4  👤 form 2
                                                                                    │
                                                                        ¿Requiere inspección? (TOBE_g1)
                                                                          │ Sí                 │ No (por defecto)
                                                                          ▼                    │
                                                          Inspeccionar con orden digital       │
                                                          TOBE_t5 (manual, automática)         │
                                                                          ▼                    │
                                                          Registrar informe en el sistema      │
                                                          TOBE_t6  👤 form 3                   │
                                                                          ▼                    ▼
                                                                         (unión TOBE_g2) ◄─────┘
                                                                          ▼
                                    Elaborar y emitir resolución con plantilla  TOBE_t7 (manual, automática)
                                                                          ▼
                                    Notificar y controlar plazos (RPA)  TOBE_t8  🤖
                                                                          ▼
                                    [Reclamo resuelto y notificado]  TOBE_e2
```

👤 = tarea de usuario (aparece en Tasklist) · 🤖 = tarea de servicio (la hace el worker).
Las tareas manuales (`TOBE_t5`, `TOBE_t7`) las completa el motor automáticamente; no
aparecen en Tasklist.

| Id | Paso | Carril | Quién lo hace |
|---|---|---|---|
| `TOBE_s2` | Reclamo recibido (inicio de mensaje `reclamo-recibido`) | Atención al Cliente | `curl` (simula la Oficina Virtual) |
| `TOBE_t2` | Asistir y registrar en sistema único | Atención al Cliente | Persona en Tasklist — `form-registro-reclamo` |
| `TOBE_t3` | Validar datos y consolidar historial (RPA) | Sistema y RPA | Worker, job type `validar-historial` |
| `TOBE_t4` | Analizar caso con información consolidada | Gestión Comercial | Persona en Tasklist — `form-analisis-caso` |
| `TOBE_g1` | ¿Requiere inspección? | Gestión Comercial | Motor: `=requiereInspeccion = true` → Sí; si no → No |
| `TOBE_t5` | Inspeccionar con orden digital | Área Técnica | Motor (tarea manual) |
| `TOBE_t6` | Registrar informe en el sistema | Área Técnica | Persona en Tasklist — `form-informe-tecnico` |
| `TOBE_g2` | Unión de las ramas Sí / No | Gestión Comercial | Motor |
| `TOBE_t7` | Elaborar y emitir resolución con plantilla | Gestión Comercial | Motor (tarea manual) |
| `TOBE_t8` | Notificar y controlar plazos (RPA) | Sistema y RPA | Worker, job type `notificar-plazos` |
| `TOBE_e2` | Reclamo resuelto y notificado | Sistema y RPA | Motor (fin) |

El pool **"Usuario"** (`Process_TOBE_Usuario`) es solo descriptivo
(`isExecutable="false"`): no corre en el motor.

### Variables principales

| Origen | Variables |
|---|---|
| Formulario 1 (`TOBE_t2`) | `nombre`, `dni`, `suministro`, `periodo`, `motivo` (`medidor`/`fuga`/`lectura`/`otro`), `descripcion` |
| Robot `validar-historial` (`TOBE_t3`) | `titular`, `datosValidos`, `mensajeValidacion`, `consumoPeriodo`, `consumoPromedio`, `variacionPct`, `alertaConsumo`, `sugerenciaInspeccion`, `fechaRegistro`, `fechaLimite`, `resumenHistorial` |
| Formulario 2 (`TOBE_t4`) | `observaciones`, `requiereInspeccion` (**booleano**, checkbox), `justificacion` |
| Formulario 3 (`TOBE_t6`) | `estadoMedidor` (`operativo`/`defectuoso`/`obsoleto`), `lecturaActual`, `conclusion` |
| Robot `notificar-plazos` (`TOBE_t8`) | `notificacionEnviada`, `canalNotificacion`, `fechaNotificacion`, `dentroDePlazo`, `mensajePublicado`, `resumenNotificacion` |

## 4. Qué hace el robot (`workers_rpa.mjs`)

El motor no ejecuta las tareas de servicio por sí mismo: las deja pendientes como
*jobs*. El worker consulta al motor cada pocos segundos (API REST v2:
`/jobs/activation`), procesa los jobs que encuentra y los devuelve completados
(`/jobs/{key}/completion`) con nuevas variables. Atiende hasta 5 jobs a la vez y
puede quedarse encendido todo el día atendiendo cualquier número de reclamos.

### `validar-historial` → `TOBE_t3`
1. Lee los datos del registro (nombre, DNI, suministro, periodo, motivo).
2. Valida formato: nombre no vacío, DNI de 8 dígitos, suministro numérico de al menos
   4 dígitos (regla supuesta), periodo no vacío → `datosValidos`, `mensajeValidacion`.
3. Toma el titular del nombre registrado (no consulta un padrón real) → `titular`.
4. Genera 6 meses de historial de consumo **simulado** (determinista: el mismo
   suministro y periodo dan siempre los mismos números) → `consumoPromedio`,
   `consumoPeriodo`, `resumenHistorial`.
5. Calcula la variación del periodo frente al promedio → `variacionPct`.
6. Emite alerta si la variación es ≥ 30 % (**umbral supuesto**) → `alertaConsumo`.
7. Sugiere inspección si hay alerta o el motivo es `medidor` o `fuga` →
   `sugerenciaInspeccion` (solo es una sugerencia; decide el analista con el checkbox).
8. Registra la fecha de hoy y la fecha límite a 15 días hábiles (**plazo supuesto**;
   no descuenta feriados) → `fechaRegistro`, `fechaLimite`.

### `notificar-plazos` → `TOBE_t8`
1. Compara la fecha de hoy con `fechaLimite` → `dentroDePlazo`.
2. Publica el mensaje `notificacion-resolucion` con `correlationKey` = `suministro`
   (representa el flujo de mensaje "Notificación digital" hacia el pool Usuario; como
   ese pool no se ejecuta, nadie lo recibe) → `mensajePublicado`.
3. Registra la notificación (canal **simulado**) → `notificacionEnviada`,
   `canalNotificacion`, `fechaNotificacion`, `resumenNotificacion`.

`requiereInspeccion` se trata siempre como booleano (`=== true`); nunca se compara
con el texto `"si"`.

Si un job falla, el worker lo reporta al motor con un reintento menos (el BPMN define
3); al agotarse, aparece un **incidente** en Operate.

### Parámetros supuestos (al inicio de `workers_rpa.mjs`)

| Constante | Valor | Significado |
|---|---|---|
| `UMBRAL_ALERTA_PCT` | `30` | Variación (%) que dispara la alerta de consumo |
| `PLAZO_DIAS_HABILES` | `15` | Plazo de respuesta asumido |
| `MESES_HISTORIAL` | `6` | Meses de historial simulado |

Variables de entorno opcionales: `CAMUNDA_REST` (por defecto
`http://localhost:8080/v2`) y `CAMUNDA_AUTH` (por defecto `demo:demo`).

---

## 5. Puesta en marcha paso a paso

> En los comandos, la ruta va con `~` **fuera** de las comillas
> (`~/"Documentos/…"`): dentro de comillas bash no expande `~`. Las comillas son
> necesarias por el `(?)` del nombre de la carpeta.

### Paso 1 — Encender el motor (c8run)
**Para qué:** levanta Zeebe, Operate, Tasklist y los conectores en `localhost:8080`.
Solo si está apagado.
```bash
cd ~/Camunda/c8run-8.10.0-alpha5
./start.sh
```
Comprobar que responde:
```bash
curl -u demo:demo http://localhost:8080/v2/topology
```

### Paso 2 — Desplegar el BPMN y los formularios
**Para qué:** entrega el modelo y los formularios al motor. Desplegar **no** ejecuta
nada. Solo se repite si se modifica el `.bpmn` o algún `.form`; cada despliegue crea
una **versión nueva** del proceso.

En Camunda Modeler abre `prototipo/bpmn/SEDAPAR_reclamos_TOBE.bpmn` y los tres
`.form` de `prototipo/formularios/`, y despliega cada uno con el botón del cohete
(**Deploy**) hacia `http://localhost:8080`.

> No usar el botón **Run** del Modeler: el proceso empieza con un evento de
> **mensaje**, por lo que "Run" responde con error 409. Tampoco aparece en
> Tasklist → Processes por el mismo motivo.
>
> No regenerar los `.bpmn` con `herramientas/gen_bpmn.py --force`: sobrescribe los
> cambios guardados desde el Modeler.

### Paso 3 — Encender el robot RPA
**Para qué:** sin el worker, las instancias se quedan detenidas en `TOBE_t3`
(y luego en `TOBE_t8`). Dejar esta terminal abierta mientras se prueba.
```bash
cd ~/"Documentos/VS_ALT/LaTeX_Proyects(?)/Proyectos_2026B/Om_final"
node prototipo/rpa/workers_rpa.mjs
```
Salida esperada:
```
Robots RPA (simulados) escuchando en http://localhost:8080/v2: validar-historial, notificar-plazos
```
Cada job atendido se imprime con sus variables. Para detenerlo: `Ctrl+C`.

> Debe haber **un solo** worker encendido a la vez. Para ver si ya hay uno corriendo:
> `ps aux | grep workers_rpa | grep -v grep` y, si hace falta, `kill <PID>`.

### Paso 4 — Iniciar un reclamo
**Para qué:** publica el mensaje `reclamo-recibido`, que crea una instancia nueva
(siempre con la **última versión** desplegada). Este comando reemplaza a la
Oficina Virtual: en un sistema real, el portal web haría esta misma llamada.

Reclamo vacío (el agente llena todo en el formulario 1):
```bash
curl -u demo:demo -X POST http://localhost:8080/v2/messages/publication \
  -H 'Content-Type: application/json' \
  -d '{"name":"reclamo-recibido","correlationKey":"","timeToLive":0}'
```

Reclamo con datos precargados (como si el ciudadano los hubiera enviado desde la web;
las variables quedan en la instancia y el formulario 1 las muestra):
```bash
curl -u demo:demo -X POST http://localhost:8080/v2/messages/publication \
  -H 'Content-Type: application/json' \
  -d '{"name":"reclamo-recibido","correlationKey":"","timeToLive":0,
       "variables":{"nombre":"Ana Pérez","dni":"40123456","suministro":"10234567",
                    "periodo":"2026-11","motivo":"medidor"}}'
```
Cada ejecución crea un reclamo nuevo.

### Paso 5 — Trabajar el reclamo en Tasklist
**Para qué:** completar las tareas de usuario (las personas del proceso).
Abrir `http://localhost:8080/tasklist` (demo / demo). En cada tarea: **Assign to me**
→ llenar → **Complete task**.

1. **Asistir y registrar en sistema único** (formulario 1). Usar DNI de 8 dígitos y
   suministro de 4 o más dígitos para que `datosValidos` sea `true`.
2. *(el robot valida y consolida en 1–2 segundos)*
3. **Analizar caso con información consolidada** (formulario 2). Revisar los datos
   del robot, escribir observaciones y decidir:
   - checkbox **marcado** → rama **Sí** → sigue al paso 4;
   - checkbox **sin marcar** → rama **No** → el robot notifica y la instancia termina.
4. **Registrar informe en el sistema** (formulario 3, solo rama Sí).
5. *(el robot notifica y controla plazos; la instancia termina)*

### Paso 6 — Seguir el avance en Operate
**Para qué:** ver cada instancia y en qué paso está.
Abrir `http://localhost:8080/operate` → Processes → proceso TO-BE.

- El **indicador verde** marca dónde hay instancias activas en este momento.
- Solo la última versión recibe instancias nuevas; las versiones anteriores
  aparecen sin indicadores. Para ver instancias terminadas o canceladas, marcar
  **Finished instances** en los filtros.
- Una instancia detenida en una tarea de servicio (🤖) significa que el worker
  no está encendido.

---

## 6. Comandos de mantenimiento

Ver instancias activas:
```bash
curl -s -u demo:demo -X POST http://localhost:8080/v2/process-instances/search \
  -H 'Content-Type: application/json' -d '{"filter":{"state":"ACTIVE"}}'
```

Cancelar una instancia (reemplazar `NUMERO` por la clave que muestra Operate o el
worker como "instancia …"). También se puede hacer en Operate con el botón **Cancel**.
```bash
curl -u demo:demo -X POST http://localhost:8080/v2/process-instances/NUMERO/cancellation \
  -H 'Content-Type: application/json' -d '{}'
```

Notificación manual al pool Usuario (solo ilustrativo; el worker ya la publica en
`TOBE_t8`):
```bash
curl -u demo:demo -X POST http://localhost:8080/v2/messages/publication \
  -H 'Content-Type: application/json' \
  -d '{"name":"notificacion-resolucion","correlationKey":"10234567","timeToLive":0}'
```

## 7. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| Completé el formulario 1 y "desapareció" todo de Tasklist | La siguiente tarea es del robot y el worker está apagado | Encender el worker (paso 3) |
| `Cannot find module …/workers_rpa.mjs` | Ruta equivocada | Ejecutar desde `Om_final` con `node prototipo/rpa/workers_rpa.mjs` |
| `cd: ~/Documentos/…: No existe el fichero` | `~` puesto dentro de las comillas | Usar `~/"Documentos/…"` |
| "Run" del Modeler da 409 | El proceso inicia por mensaje | Iniciar con el `curl` del paso 4 |
| `datosValidos` = `false` | DNI sin 8 dígitos o suministro con menos de 4 dígitos | Corregir los datos (es solo informativo, no detiene el flujo) |
| Incidente en Operate en `TOBE_t3` / `TOBE_t8` | El worker falló 3 veces | Revisar la salida del worker y reintentar desde Operate |
| `error de conexión` en el worker | c8run apagado | Encender c8run; el worker se reconecta solo cada 3 s |

## 8. Alcance del prototipo

El prototipo valida la lógica del flujo TO-BE en un entorno local. La plataforma
(Camunda 8) permite escalar horizontalmente el motor y ejecutar varias copias del
robot, pero un despliegue productivo requeriría integración con los sistemas de
SEDAPAR (Oficina Virtual, sistema comercial, correo), gestión de usuarios y roles por
área, y datos reales; todo ello queda fuera del alcance de este trabajo.
