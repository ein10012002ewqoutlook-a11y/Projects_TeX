#!/usr/bin/env node
/**
 * Robots (job workers) del prototipo TO-BE de SEDAPAR S.A.
 * Proceso: "Atención de reclamos por facturación" (Process_TOBE).
 *
 *   validar-historial  -> TOBE_t3 "Validar datos y consolidar historial (RPA)"
 *   notificar-plazos   -> TOBE_t8 "Notificar y controlar plazos (RPA)"
 *
 * Sin dependencias: usa la API REST v2 de Camunda 8 con fetch (Node >= 18).
 *   node prototipo/rpa/workers_rpa.mjs
 *
 * IMPORTANTE - DATOS SIMULADOS (SUPUESTOS):
 *   El consumo, el historial, el umbral de alerta y el plazo de respuesta
 *   se generan aquí solo para la demostración. NO son datos reales de
 *   SEDAPAR ni de su sistema comercial. El "padrón" no se consulta: el
 *   titular se toma del nombre registrado en el formulario.
 */

const BASE = process.env.CAMUNDA_REST ?? 'http://localhost:8080/v2';
const AUTH = 'Basic ' + Buffer.from(process.env.CAMUNDA_AUTH ?? 'demo:demo').toString('base64');
const WORKER = 'rpa-sedapar-prototipo';

// ---- Parámetros SUPUESTOS (ajustables; no provienen de SEDAPAR) ----
const UMBRAL_ALERTA_PCT = 30;      // variación sobre el promedio que dispara alerta
const PLAZO_DIAS_HABILES = 15;     // plazo de respuesta asumido para el prototipo
const MESES_HISTORIAL = 6;         // meses de historial simulado

// ---------------------------------------------------------------------
async function api(path, body) {
  const res = await fetch(BASE + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: AUTH },
    body: JSON.stringify(body ?? {}),
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`${path} -> HTTP ${res.status}: ${text}`);
  return text ? JSON.parse(text) : {};
}

const hoyISO = (d = new Date()) => d.toISOString().slice(0, 10);

function sumarDiasHabiles(desde, dias) {
  const d = new Date(desde);
  let n = 0;
  while (n < dias) {
    d.setDate(d.getDate() + 1);
    const w = d.getDay();
    if (w !== 0 && w !== 6) n++; // no descuenta feriados (simplificación)
  }
  return d;
}

// Generador pseudoaleatorio determinista: el mismo suministro y periodo
// producen siempre los mismos números (útil para capturas reproducibles).
function semilla(str) {
  let h = 2166136261;
  for (const c of String(str)) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    return ((h ^= h >>> 16) >>> 0) / 4294967296;
  };
}

// ---- validar-historial (TOBE_t3) ----
function validarHistorial(v) {
  const errores = [];
  const dni = String(v.dni ?? '').trim();
  const suministro = String(v.suministro ?? '').trim();
  const periodo = String(v.periodo ?? '').trim();
  if (!String(v.nombre ?? '').trim()) errores.push('nombre vacío');
  if (!/^\d{8}$/.test(dni)) errores.push('DNI debe tener 8 dígitos');
  if (!/^\d{4,}$/.test(suministro)) errores.push('suministro debe ser numérico');
  if (!periodo) errores.push('periodo vacío');

  const rnd = semilla(suministro + '|' + periodo);
  const historial = Array.from({ length: MESES_HISTORIAL }, () => Math.round(12 + rnd() * 10)); // m³
  const consumoPromedio = +(historial.reduce((a, b) => a + b, 0) / historial.length).toFixed(1);
  // Si el motivo apunta a medidor o fuga, el consumo simulado tiende a ser más alto.
  const factor = ['medidor', 'fuga'].includes(v.motivo) ? 1.4 + rnd() * 0.8 : 0.9 + rnd() * 0.5;
  const consumoPeriodo = Math.round(consumoPromedio * factor);
  const variacionPct = +(((consumoPeriodo - consumoPromedio) / consumoPromedio) * 100).toFixed(1);
  const hayAlerta = variacionPct >= UMBRAL_ALERTA_PCT;
  const sugiere = hayAlerta || v.motivo === 'medidor' || v.motivo === 'fuga';

  const fechaRegistro = new Date();
  return {
    titular: String(v.nombre ?? '').trim() || '(sin nombre)',
    datosValidos: errores.length === 0,
    mensajeValidacion: errores.length === 0
      ? 'Datos completos y con formato correcto (validación de formato; padrón no consultado).'
      : 'Observaciones: ' + errores.join('; ') + '.',
    consumoPeriodo,
    consumoPromedio,
    variacionPct,
    alertaConsumo: hayAlerta
      ? `Sí: la variación supera el ${UMBRAL_ALERTA_PCT} % (umbral supuesto)`
      : `No: variación menor al ${UMBRAL_ALERTA_PCT} % (umbral supuesto)`,
    sugerenciaInspeccion: sugiere
      ? 'Se sugiere inspección' + (hayAlerta ? ' por consumo atípico' : ` por motivo "${v.motivo}"`)
      : 'No se sugiere inspección',
    fechaRegistro: hoyISO(fechaRegistro),
    fechaLimite: hoyISO(sumarDiasHabiles(fechaRegistro, PLAZO_DIAS_HABILES)),
    resumenHistorial:
      `[DATOS SIMULADOS - supuesto] Últimos ${MESES_HISTORIAL} meses (m³): ${historial.join(', ')}. ` +
      `Plazo de respuesta asumido: ${PLAZO_DIAS_HABILES} días hábiles.`,
  };
}

// ---- notificar-plazos (TOBE_t8) ----
async function notificarPlazos(v) {
  const hoy = hoyISO();
  const dentroDePlazo = v.fechaLimite ? hoy <= v.fechaLimite : null;
  // requiereInspeccion es BOOLEANO (checkbox); nunca se compara con "si".
  const conInspeccion = v.requiereInspeccion === true;

  // Representa el flujo de mensaje "Notificación digital" (TOBE_t8 -> TOBE_c1).
  // El pool Usuario no se ejecuta, así que con TTL 0 nadie lo recibe; se publica
  // solo para dejar constancia del mensaje con su correlationKey (= suministro).
  let mensajePublicado = false;
  try {
    await api('/messages/publication', {
      name: 'notificacion-resolucion',
      correlationKey: String(v.suministro ?? ''),
      timeToLive: 0,
      variables: { fechaNotificacion: hoy },
    });
    mensajePublicado = true;
  } catch (e) {
    console.warn('  aviso: no se pudo publicar notificacion-resolucion:', e.message);
  }

  return {
    notificacionEnviada: true,
    canalNotificacion: 'Correo electrónico / Oficina Virtual (simulado)',
    fechaNotificacion: hoy,
    dentroDePlazo,
    mensajePublicado,
    resumenNotificacion:
      `Resolución del suministro ${v.suministro} notificada el ${hoy} ` +
      `(${conInspeccion ? 'con' : 'sin'} inspección de campo). ` +
      (dentroDePlazo === null ? 'Sin fecha límite registrada.'
        : dentroDePlazo ? `Dentro del plazo (límite ${v.fechaLimite}).`
        : `FUERA de plazo (límite ${v.fechaLimite}).`),
  };
}

// ---------------------------------------------------------------------
const HANDLERS = { 'validar-historial': validarHistorial, 'notificar-plazos': notificarPlazos };

async function sondear(type, handler) {
  for (;;) {
    try {
      const { jobs = [] } = await api('/jobs/activation', {
        type, worker: WORKER, timeout: 30000, maxJobsToActivate: 5, requestTimeout: 20000,
      });
      for (const job of jobs) {
        const k = job.jobKey;
        try {
          const vars = await handler(job.variables ?? {});
          await api(`/jobs/${k}/completion`, { variables: vars });
          console.log(`[${type}] job ${k} (instancia ${job.processInstanceKey}) completado`, vars);
        } catch (e) {
          console.error(`[${type}] job ${k} falló:`, e.message);
          await api(`/jobs/${k}/failure`, {
            retries: Math.max((job.retries ?? 1) - 1, 0),
            errorMessage: e.message, retryBackOff: 5000,
          }).catch(() => {});
        }
      }
    } catch (e) {
      console.error(`[${type}] error de conexión:`, e.message);
      await new Promise(r => setTimeout(r, 3000));
    }
  }
}

console.log(`Robots RPA (simulados) escuchando en ${BASE}: ${Object.keys(HANDLERS).join(', ')}`);
for (const [t, h] of Object.entries(HANDLERS)) sondear(t, h);
