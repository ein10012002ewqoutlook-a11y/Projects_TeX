#!/usr/bin/env python3
"""Genera figuras TikZ y archivos BPMN 2.0 (XML) a partir de un mismo layout.

Uso: python3 gen_bpmn.py <dir_proyecto> [--force]

Escribe figuras/bpmn_asis.tex, figuras/bpmn_tobe.tex y prototipo/bpmn/*.bpmn.
Protección: guarda el hash de cada archivo generado en
herramientas/.bpmn_generado.sha256. Si un archivo destino fue modificado a mano
desde la última generación, el script se detiene sin escribir nada (salvo --force).
"""
import sys, os, hashlib, json
from xml.sax.saxutils import escape

ROOT = sys.argv[1]
FORCE = '--force' in sys.argv

TW, TH = 2.35, 1.5      # tarea (cm)
ER = 0.28                # radio de evento
GS = 0.36                # semidiagonal de compuerta
PH = 0.55                # franja del nombre del pool
LH = 0.55                # franja del nombre del carril
LANE_H = 2.25
UPOOL_H = 2.0
GAP = 0.35
PX = 50                  # px por cm en el DI
OFF = 20                 # margen en px


def X(x): return round(OFF + PX * x)
def Y(y): return round(OFF - PX * y)


class Diagram:
    def __init__(self, key, title, lanes, width, executable):
        self.key, self.title, self.lanes, self.W = key, title, lanes, width
        self.executable = executable
        self.nodes = {}          # id -> dict
        self.flows = []          # (id, src, tgt, waypoints, label, labelpos, cond)
        self.mflows = []         # (id, src, tgt, waypoints)
        self.uy = -UPOOL_H / 2
        self.stop = -(UPOOL_H + GAP)
        self.lane_c = {}
        for i, ln in enumerate(lanes):
            top = self.stop - i * LANE_H
            self.lane_c[ln] = (top, top - LANE_H)
        self.sbot = self.stop - len(lanes) * LANE_H

    def cy(self, lane):
        if lane == 'U':
            return self.uy
        t, b = self.lane_c[lane]
        return (t + b) / 2

    def node(self, nid, kind, x, lane, name, **kw):
        self.nodes[nid] = dict(id=nid, kind=kind, x=x, y=self.cy(lane), lane=lane, name=name, **kw)

    # puntos de anclaje
    def pt(self, nid, side):
        n = self.nodes[nid]
        x, y, k = n['x'], n['y'], n['kind']
        if k in ('task', 'user', 'service', 'manual'):
            dx, dy = TW / 2, TH / 2
        elif k == 'gateway':
            dx = dy = GS
        else:
            dx = dy = ER
        return {'L': (x - dx, y), 'R': (x + dx, y), 'T': (x, y + dy), 'B': (x, y - dy)}[side]

    def flow(self, fid, src, s_side, tgt, t_side, via=(), label=None, labelpos=None, cond=None, default=False):
        pts = [self.pt(src, s_side)] + list(via) + [self.pt(tgt, t_side)]
        self.flows.append(dict(id=fid, src=src, tgt=tgt, pts=pts, label=label, lp=labelpos, cond=cond, default=default))

    def mflow(self, fid, src, s_side, tgt, t_side, name=None):
        pts = [self.pt(src, s_side), self.pt(tgt, t_side)]
        self.mflows.append(dict(id=fid, src=src, tgt=tgt, pts=pts, name=name))

    # ------------------------------------------------------------------ TikZ
    def tikz(self):
        o = []
        o.append(r"""% Generado automáticamente: no editar a mano (ver bpmn/ para el modelo editable).
\begin{tikzpicture}[x=1cm,y=1cm,
  every node/.style={font=\fontsize{7.3pt}{8.3pt}\selectfont, execute at begin node={\hyphenpenalty=10000 \exhyphenpenalty=10000 }},
  tk/.style={draw=azulsed, rounded corners=3pt, fill=white, align=center, text width=2.16cm, minimum width=2.35cm, minimum height=1.5cm, inner sep=1pt},
  sv/.style={tk, fill=azulsed!14, thick},
  lbl/.style={align=center, text width=2.0cm, font=\fontsize{6.8pt}{7.6pt}\selectfont},
  sf/.style={-{Stealth[length=1.8mm]}, semithick, color=black!75},
  mf/.style={{Circle[open,length=1.4mm]}-{Triangle[open,length=2.2mm]}, semithick, dash pattern=on 2.2pt off 1.6pt, color=black!75}]""")
        W = self.W
        # pool del usuario
        o.append(r"\fill[gray!6] (0,0) rectangle (%.2f,%.2f);" % (W, -UPOOL_H))
        o.append(r"\fill[gray!22] (0,0) rectangle (%.2f,%.2f);" % (PH, -UPOOL_H))
        o.append(r"\draw[black!70, semithick] (0,0) rectangle (%.2f,%.2f);" % (W, -UPOOL_H))
        o.append(r"\draw[black!70, semithick] (%.2f,0) -- (%.2f,%.2f);" % (PH, PH, -UPOOL_H))
        o.append(r"\node[rotate=90, font=\fontsize{8pt}{9pt}\selectfont\bfseries] at (%.2f,%.2f) {Usuario};" % (PH / 2, -UPOOL_H / 2))
        # pool de SEDAPAR
        st, sb = self.stop, self.sbot
        for i, ln in enumerate(self.lanes):
            t, b = self.lane_c[ln]
            o.append(r"\fill[%s] (%.2f,%.2f) rectangle (%.2f,%.2f);" % ('azulsed!5' if i % 2 == 0 else 'gray!6', PH + LH, t, W, b))
            o.append(r"\fill[azulsed!22] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (PH, t, PH + LH, b))
            o.append(r"\node[rotate=90, align=center, text width=2.1cm, font=\fontsize{7.5pt}{8.3pt}\selectfont\bfseries] at (%.2f,%.2f) {%s};" % (PH + LH / 2, (t + b) / 2, ln))
        o.append(r"\fill[azulsed!40] (0,%.2f) rectangle (%.2f,%.2f);" % (st, PH, sb))
        o.append(r"\draw[black!70, semithick] (0,%.2f) rectangle (%.2f,%.2f);" % (st, W, sb))
        o.append(r"\draw[black!70, semithick] (%.2f,%.2f) -- (%.2f,%.2f);" % (PH, st, PH, sb))
        o.append(r"\draw[black!50] (%.2f,%.2f) -- (%.2f,%.2f);" % (PH + LH, st, PH + LH, sb))
        for ln in self.lanes[:-1]:
            b = self.lane_c[ln][1]
            o.append(r"\draw[black!55] (%.2f,%.2f) -- (%.2f,%.2f);" % (PH, b, W, b))
        o.append(r"\node[rotate=90, font=\fontsize{8pt}{9pt}\selectfont\bfseries] at (%.2f,%.2f) {SEDAPAR S.A.};" % (PH / 2, (st + sb) / 2))
        # flujos de secuencia
        for f in self.flows:
            path = " -- ".join("(%.2f,%.2f)" % p for p in f['pts'])
            o.append(r"\draw[sf] %s;" % path)
            if f['label']:
                lx, ly, anc = f['lp']
                o.append(r"\node[anchor=%s, inner sep=1.5pt, font=\fontsize{7pt}{8pt}\selectfont\bfseries] at (%.2f,%.2f) {%s};" % (anc, lx, ly, f['label']))
            if f['default']:
                (x0, y0), (x1, y1) = f['pts'][0], f['pts'][1]
                mx, my = x0 + 0.14 * (1 if x1 > x0 else 0), y0
                o.append(r"\draw[semithick, color=black!75] (%.2f,%.2f) -- (%.2f,%.2f);" % (mx - 0.05, my - 0.08, mx + 0.05, my + 0.08))
        # flujos de mensaje
        for m in self.mflows:
            (x0, y0), (x1, y1) = m['pts']
            o.append(r"\draw[mf] (%.2f,%.2f) -- (%.2f,%.2f);" % (x0, y0, x1, y1))
            if m['name']:
                o.append(r"\node[anchor=west, inner sep=1pt, font=\fontsize{6.8pt}{7.6pt}\selectfont\itshape] at (%.2f,%.2f) {%s};" % (x0 + 0.08, self.stop - 0.22, m['name']))
        # nodos
        for n in self.nodes.values():
            o.extend(self._tikz_node(n))
        o.append(r"\end{tikzpicture}")
        return "\n".join(o) + "\n"

    def _tikz_node(self, n):
        x, y, k, name = n['x'], n['y'], n['kind'], n['name']
        o = []
        if k in ('task', 'user', 'service', 'manual'):
            style = 'sv' if k == 'service' else 'tk'
            if k in ('user', 'service', 'manual'):
                style += ', text width=1.86cm'
            o.append(r"\node[%s] at (%.2f,%.2f) {%s};" % (style, x, y, name))
            ix, iy = x - TW / 2 + 0.17, y + TH / 2 - 0.17
            if k == 'user':
                o.append(r"\begin{scope}[shift={(%.2f,%.2f)}, thin] \draw (0,0.055) circle (0.05); \draw (-0.095,-0.13) -- (-0.095,-0.07) arc[start angle=180, end angle=0, radius=0.095] -- (0.095,-0.13) -- cycle; \end{scope}" % (ix, iy))
            elif k == 'service':
                o.append(r"\begin{scope}[shift={(%.2f,%.2f)}] \foreach \a in {0,45,...,315} \draw[line width=1.1pt] (\a:0.06) -- (\a:0.115); \draw[thin, fill=azulsed!14] (0,0) circle (0.075); \draw[thin] (0,0) circle (0.03); \end{scope}" % (ix, iy))
            elif k == 'manual':
                o.append(r"\begin{scope}[shift={(%.2f,%.2f)}, thin, rounded corners=0.4pt] \draw (-0.11,-0.08) rectangle (0.0,0.05); \draw (0,0.04) -- (0.14,0.04); \draw (0,0.0) -- (0.15,0.0); \draw (0,-0.04) -- (0.13,-0.04); \draw (-0.05,0.05) -- (0.02,0.11); \end{scope}" % (ix, iy))
        elif k == 'gateway':
            o.append(r"\draw[thick, fill=yellow!25] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;" % (x - GS, y, x, y + GS, x + GS, y, x, y - GS))
            o.append(r"\draw[line width=1.4pt] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);" % (x - .12, y - .12, x + .12, y + .12, x - .12, y + .12, x + .12, y - .12))
            if name:
                o.append(r"\node[lbl, anchor=south, text width=2.2cm] at (%.2f,%.2f) {%s};" % (x, y + GS + 0.02, name))
        else:
            if k in ('start', 'mstart'):
                o.append(r"\draw[semithick, fill=green!18] (%.2f,%.2f) circle (%.2f);" % (x, y, ER))
            elif k == 'mcatch':
                o.append(r"\draw[semithick, fill=white] (%.2f,%.2f) circle (%.2f);" % (x, y, ER))
                o.append(r"\draw[semithick] (%.2f,%.2f) circle (%.2f);" % (x, y, ER - 0.05))
            elif k == 'end':
                o.append(r"\draw[line width=2pt, fill=red!15] (%.2f,%.2f) circle (%.2f);" % (x, y, ER))
            if k in ('mstart', 'mcatch'):
                o.append(r"\draw[thin] (%.2f,%.2f) rectangle (%.2f,%.2f); \draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);" % (x - .12, y - .08, x + .12, y + .08, x - .12, y + .08, x, y, x + .12, y + .08))
            pos = n.get('label', 'below')
            lw = n.get('lw', 2.0)
            if pos == 'below':
                o.append(r"\node[lbl, text width=%.2fcm, anchor=north] at (%.2f,%.2f) {%s};" % (lw, x, y - ER - 0.03, name))
            else:
                o.append(r"\node[lbl, text width=%.2fcm, anchor=south] at (%.2f,%.2f) {%s};" % (lw, x, y + ER + 0.03, name))
        return o

    # ------------------------------------------------------------------- XML
    def xml(self, messages):
        k = self.key
        tags = {'task': 'task', 'user': 'userTask', 'service': 'serviceTask', 'manual': 'manualTask',
                'gateway': 'exclusiveGateway', 'start': 'startEvent', 'mstart': 'startEvent',
                'mcatch': 'intermediateCatchEvent', 'end': 'endEvent'}
        inc, out = {}, {}
        for f in self.flows:
            out.setdefault(f['src'], []).append(f['id'])
            inc.setdefault(f['tgt'], []).append(f['id'])
        L = []
        a = L.append
        a('<?xml version="1.0" encoding="UTF-8"?>')
        a('<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
          'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" '
          'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
          'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
          'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xmlns:zeebe="http://camunda.org/schema/zeebe/1.0" '
          'xmlns:modeler="http://camunda.org/schema/modeler/1.0" '
          'xmlns:bioc="http://bpmn.io/schema/bpmn/biocolor/1.0" '
          'xmlns:color="http://www.omg.org/spec/BPMN/non-normative/color/1.0" '
          f'id="Definitions_{k}" targetNamespace="http://bpmn.io/schema/bpmn" '
          'exporter="informe-sedapar (generado)" exporterVersion="2.0" '
          'modeler:executionPlatform="Camunda Cloud" modeler:executionPlatformVersion="8.8.0">')
        a(f'  <bpmn:collaboration id="Collab_{k}">')
        a(f'    <bpmn:participant id="Part_{k}_Usuario" name="Usuario" processRef="Process_{k}_Usuario"/>')
        a(f'    <bpmn:participant id="Part_{k}" name="{escape(self.title)}" processRef="Process_{k}"/>')
        for m in self.mflows:
            nm = f' name="{escape(m["name"])}"' if m['name'] else ''
            a(f'    <bpmn:messageFlow id="{m["id"]}"{nm} sourceRef="{m["src"]}" targetRef="{m["tgt"]}"/>')
        a('  </bpmn:collaboration>')

        def write_process(pid, name, executable, nodes, lanes):
            a(f'  <bpmn:process id="{pid}" name="{escape(name)}" isExecutable="{"true" if executable else "false"}">')
            if lanes:
                a(f'    <bpmn:laneSet id="LaneSet_{k}">')
                for i, ln in enumerate(lanes):
                    a(f'      <bpmn:lane id="Lane_{k}_{i}" name="{escape(ln)}">')
                    for n in nodes:
                        if n['lane'] == ln:
                            a(f'        <bpmn:flowNodeRef>{n["id"]}</bpmn:flowNodeRef>')
                    a('      </bpmn:lane>')
                a('    </bpmn:laneSet>')
            for n in nodes:
                tag = tags[n['kind']]
                extra = ''
                if n['kind'] == 'gateway':
                    d = [f for f in self.flows if f['src'] == n['id'] and f['default']]
                    if d:
                        extra = f' default="{d[0]["id"]}"'
                a(f'    <bpmn:{tag} id="{n["id"]}" name="{escape(n["name"].replace(chr(92)+chr(92), " "))}"{extra}>')
                ext = []
                if n.get('form'):
                    ext.append('<zeebe:userTask/>')
                    ext.append(f'<zeebe:formDefinition formId="{n["form"]}"/>')
                if n.get('job'):
                    ext.append(f'<zeebe:taskDefinition type="{n["job"]}" retries="3"/>')
                if ext:
                    a('      <bpmn:extensionElements>' + ''.join(ext) + '</bpmn:extensionElements>')
                for fid in inc.get(n['id'], []):
                    a(f'      <bpmn:incoming>{fid}</bpmn:incoming>')
                for fid in out.get(n['id'], []):
                    a(f'      <bpmn:outgoing>{fid}</bpmn:outgoing>')
                if n['kind'] in ('mstart', 'mcatch'):
                    a(f'      <bpmn:messageEventDefinition id="{n["id"]}_med" messageRef="{n["msg"]}"/>')
                a(f'    </bpmn:{tag}>')
            ids = {n['id'] for n in nodes}
            for f in self.flows:
                if f['src'] not in ids:
                    continue
                nm = f' name="{escape(f["label"])}"' if f['label'] else ''
                if f['cond']:
                    a(f'    <bpmn:sequenceFlow id="{f["id"]}"{nm} sourceRef="{f["src"]}" targetRef="{f["tgt"]}">')
                    a(f'      <bpmn:conditionExpression xsi:type="bpmn:tFormalExpression">{escape(f["cond"])}</bpmn:conditionExpression>')
                    a('    </bpmn:sequenceFlow>')
                else:
                    a(f'    <bpmn:sequenceFlow id="{f["id"]}"{nm} sourceRef="{f["src"]}" targetRef="{f["tgt"]}"/>')
            a('  </bpmn:process>')

        unodes = [n for n in self.nodes.values() if n['lane'] == 'U']
        snodes = [n for n in self.nodes.values() if n['lane'] != 'U']
        write_process(f'Process_{k}_Usuario', 'Usuario', False, unodes, None)
        write_process(f'Process_{k}', self.title, self.executable, snodes, self.lanes)
        # Zeebe exige la suscripción (correlationKey) dentro del bpmn:message,
        # no en el evento intermedio que lo captura.
        corr = {n['msg']: n['corr'] for n in self.nodes.values()
                if n.get('corr') and n.get('msg')}
        for mid, mname in messages:
            if mid in corr:
                a(f'  <bpmn:message id="{mid}" name="{mname}">')
                a(f'    <bpmn:extensionElements><zeebe:subscription correlationKey="{escape(corr[mid])}"/></bpmn:extensionElements>')
                a('  </bpmn:message>')
            else:
                a(f'  <bpmn:message id="{mid}" name="{mname}"/>')

        # DI
        a(f'  <bpmndi:BPMNDiagram id="Diagram_{k}">')
        a(f'    <bpmndi:BPMNPlane id="Plane_{k}" bpmnElement="Collab_{k}">')

        def bounds(x0, y0, x1, y1):
            return f'<dc:Bounds x="{X(x0)}" y="{Y(y0)}" width="{X(x1) - X(x0)}" height="{Y(y1) - Y(y0)}"/>'
        a(f'      <bpmndi:BPMNShape id="Part_{k}_Usuario_di" bpmnElement="Part_{k}_Usuario" isHorizontal="true">{bounds(0, 0, self.W, -UPOOL_H)}</bpmndi:BPMNShape>')
        a(f'      <bpmndi:BPMNShape id="Part_{k}_di" bpmnElement="Part_{k}" isHorizontal="true">{bounds(0, self.stop, self.W, self.sbot)}</bpmndi:BPMNShape>')
        for i, ln in enumerate(self.lanes):
            t, b = self.lane_c[ln]
            a(f'      <bpmndi:BPMNShape id="Lane_{k}_{i}_di" bpmnElement="Lane_{k}_{i}" isHorizontal="true">{bounds(PH, t, self.W, b)}</bpmndi:BPMNShape>')
        for n in self.nodes.values():
            x, y = n['x'], n['y']
            if n['kind'] in ('task', 'user', 'service', 'manual'):
                bb = bounds(x - TW / 2, y + TH / 2, x + TW / 2, y - TH / 2)
                col = ''
                if n.get('color'):
                    st_, fi_ = n['color']
                    col = f' bioc:stroke="{st_}" bioc:fill="{fi_}" color:background-color="{fi_}" color:border-color="{st_}"'
                a(f'      <bpmndi:BPMNShape id="{n["id"]}_di" bpmnElement="{n["id"]}"{col}>{bb}</bpmndi:BPMNShape>')
            elif n['kind'] == 'gateway':
                bb = bounds(x - GS, y + GS, x + GS, y - GS)
                a(f'      <bpmndi:BPMNShape id="{n["id"]}_di" bpmnElement="{n["id"]}" isMarkerVisible="true">{bb}</bpmndi:BPMNShape>')
            else:
                bb = bounds(x - ER, y + ER, x + ER, y - ER)
                if n.get('label', 'below') == 'below':
                    lb = bounds(x - 1.0, y - ER - 0.05, x + 1.0, y - ER - 0.75)
                else:
                    lb = bounds(x - 1.0, y + ER + 0.75, x + 1.0, y + ER + 0.05)
                a(f'      <bpmndi:BPMNShape id="{n["id"]}_di" bpmnElement="{n["id"]}">{bb}<bpmndi:BPMNLabel>{lb}</bpmndi:BPMNLabel></bpmndi:BPMNShape>')
        for f in self.flows + self.mflows:
            wps = ''.join(f'<di:waypoint x="{X(px)}" y="{Y(py)}"/>' for px, py in f['pts'])
            a(f'      <bpmndi:BPMNEdge id="{f["id"]}_di" bpmnElement="{f["id"]}">{wps}</bpmndi:BPMNEdge>')
        a('    </bpmndi:BPMNPlane>')
        a('  </bpmndi:BPMNDiagram>')
        a('</bpmn:definitions>')
        return "\n".join(L) + "\n"


# ============================================================== AS-IS
# IDs: se conservan los del modelo original (ASIS_s1, ASIS_t1..t8, ASIS_g1, ASIS_e1);
# los elementos nuevos usan ASIS_s2, ASIS_c1, ASIS_g2 y ASIS_e2.
A = Diagram('ASIS', 'SEDAPAR S.A. - Atención de reclamos por facturación (AS-IS)',
            ['Atención al Cliente', 'Gestión Comercial', 'Área Técnica'], 23.4, False)
At, Co, Te = 'Atención al Cliente', 'Gestión Comercial', 'Área Técnica'
A.node('ASIS_s1', 'start', 1.6, 'U', 'Observa facturación elevada')
A.node('ASIS_t1', 'task', 3.9, 'U', 'Presentar reclamo en ventanilla')
A.node('ASIS_c1', 'mcatch', 20.0, 'U', 'Resolución recibida', msg='Msg_ASIS_resolucion', label='above', corr='=suministro')
A.node('ASIS_e1', 'end', 22.3, 'U', 'Usuario recibe respuesta', lw=2.2)
A.node('ASIS_s2', 'mstart', 3.9, At, 'Reclamo recibido', msg='Msg_ASIS_reclamo')
A.node('ASIS_t2', 'task', 6.3, At, 'Registrar reclamo manualmente')
A.node('ASIS_t3', 'task', 8.8, At, 'Derivar expediente físico a Gestión Comercial')
A.node('ASIS_t4', 'task', 8.8, Co, 'Revisar historial de facturación y consumo')
A.node('ASIS_g1', 'gateway', 11.0, Co, '¿Requiere inspección?')
A.node('ASIS_t5', 'task', 13.1, Te, 'Inspeccionar predio y medidor')
A.node('ASIS_t6', 'task', 15.7, Te, 'Emitir informe técnico en físico')
A.node('ASIS_g2', 'gateway', 17.8, Co, '')
A.node('ASIS_t7', 'task', 20.0, Co, 'Elaborar y emitir resolución')
A.node('ASIS_t8', 'task', 20.0, At, 'Notificar resolución en físico')
A.node('ASIS_e2', 'end', 22.3, At, 'Reclamo resuelto y notificado', lw=2.2)
cTe, cCo = A.cy(Te), A.cy(Co)
A.flow('ASIS_F0', 'ASIS_s1', 'R', 'ASIS_t1', 'L')
A.flow('ASIS_F11', 'ASIS_t1', 'R', 'ASIS_c1', 'L')
A.flow('ASIS_F12', 'ASIS_c1', 'R', 'ASIS_e1', 'L')
A.flow('ASIS_F1', 'ASIS_s2', 'R', 'ASIS_t2', 'L')
A.flow('ASIS_F2', 'ASIS_t2', 'R', 'ASIS_t3', 'L')
A.flow('ASIS_F3', 'ASIS_t3', 'B', 'ASIS_t4', 'T')
A.flow('ASIS_F4', 'ASIS_t4', 'R', 'ASIS_g1', 'L')
A.flow('ASIS_F5', 'ASIS_g1', 'B', 'ASIS_t5', 'L', via=[(11.0, cTe)], label='Sí', labelpos=(11.05, cCo - GS - 0.1, 'north west'))
A.flow('ASIS_F6', 'ASIS_g1', 'R', 'ASIS_g2', 'L', label='No', labelpos=(11.0 + GS + 0.4, cCo + 0.02, 'south west'))
A.flow('ASIS_F7', 'ASIS_t5', 'R', 'ASIS_t6', 'L')
A.flow('ASIS_F8', 'ASIS_t6', 'R', 'ASIS_g2', 'B', via=[(17.8, cTe)])
A.flow('ASIS_F13', 'ASIS_g2', 'R', 'ASIS_t7', 'L')
A.flow('ASIS_F9', 'ASIS_t7', 'T', 'ASIS_t8', 'B')
A.flow('ASIS_F10', 'ASIS_t8', 'R', 'ASIS_e2', 'L')
A.mflow('ASIS_M1', 'ASIS_t1', 'B', 'ASIS_s2', 'T', 'Formato de reclamo')
A.mflow('ASIS_M2', 'ASIS_t8', 'T', 'ASIS_c1', 'B', 'Resolución en físico')

# ============================================================== TO-BE
# IDs originales: TOBE_s1, TOBE_t1..t8, TOBE_g1, TOBE_e1 (mismo significado que en el
# modelo entregado); nuevos: TOBE_s2, TOBE_c1, TOBE_g2, TOBE_e2.
T = Diagram('TOBE', 'SEDAPAR S.A. - Atención de reclamos por facturación (TO-BE)',
            ['Atención al Cliente', 'Sistema y RPA', 'Gestión Comercial', 'Área Técnica'], 21.2, True)
Si = 'Sistema y RPA'
T.node('TOBE_s1', 'start', 1.6, 'U', 'Observa facturación elevada')
T.node('TOBE_t1', 'task', 3.9, 'U', 'Presentar reclamo (Oficina Virtual o ventanilla)', color=('#0d4372', '#bbdefb'))
T.node('TOBE_c1', 'mcatch', 17.6, 'U', 'Notificación recibida', msg='Msg_TOBE_notificacion', label='above', corr='=suministro')
T.node('TOBE_e1', 'end', 19.9, 'U', 'Usuario recibe respuesta', lw=2.4)
T.node('TOBE_s2', 'mstart', 3.9, At, 'Reclamo recibido', msg='Msg_TOBE_reclamo')
T.node('TOBE_t2', 'user', 6.3, At, 'Asistir y registrar en sistema único', form='form-registro-reclamo')
T.node('TOBE_t3', 'service', 6.3, Si, 'Validar datos y consolidar historial (RPA)', job='validar-historial')
T.node('TOBE_t4', 'user', 6.3, Co, 'Analizar caso con información consolidada', form='form-analisis-caso', color=('#5b176d', '#e1bee7'))
T.node('TOBE_g1', 'gateway', 8.6, Co, '¿Requiere inspección?')
T.node('TOBE_t5', 'manual', 10.7, Te, 'Inspeccionar con orden digital')
T.node('TOBE_t6', 'user', 13.3, Te, 'Registrar informe en el sistema', form='form-informe-tecnico')
T.node('TOBE_g2', 'gateway', 15.4, Co, '')
T.node('TOBE_t7', 'manual', 17.6, Co, 'Elaborar y emitir resolución con plantilla')
T.node('TOBE_t8', 'service', 17.6, Si, 'Notificar y controlar plazos (RPA)', job='notificar-plazos')
T.node('TOBE_e2', 'end', 19.9, Si, 'Reclamo resuelto y notificado', lw=2.4)
cTe, cCo = T.cy(Te), T.cy(Co)
T.flow('TOBE_F0', 'TOBE_s1', 'R', 'TOBE_t1', 'L')
T.flow('TOBE_F11', 'TOBE_t1', 'R', 'TOBE_c1', 'L')
T.flow('TOBE_F12', 'TOBE_c1', 'R', 'TOBE_e1', 'L')
T.flow('TOBE_F1', 'TOBE_s2', 'R', 'TOBE_t2', 'L')
T.flow('TOBE_F2', 'TOBE_t2', 'B', 'TOBE_t3', 'T')
T.flow('TOBE_F3', 'TOBE_t3', 'B', 'TOBE_t4', 'T')
T.flow('TOBE_F4', 'TOBE_t4', 'R', 'TOBE_g1', 'L')
T.flow('TOBE_F5', 'TOBE_g1', 'B', 'TOBE_t5', 'L', via=[(8.6, cTe)], label='Sí', labelpos=(8.65, cCo - GS - 0.1, 'north west'),
       cond='=requiereInspeccion = true')
T.flow('TOBE_F6', 'TOBE_g1', 'R', 'TOBE_g2', 'L', label='No', labelpos=(8.6 + GS + 0.4, cCo + 0.02, 'south west'), default=True)
T.flow('TOBE_F7', 'TOBE_t5', 'R', 'TOBE_t6', 'L')
T.flow('TOBE_F8', 'TOBE_t6', 'R', 'TOBE_g2', 'B', via=[(15.4, cTe)])
T.flow('TOBE_F13', 'TOBE_g2', 'R', 'TOBE_t7', 'L')
T.flow('TOBE_F9', 'TOBE_t7', 'T', 'TOBE_t8', 'B')
T.flow('TOBE_F10', 'TOBE_t8', 'R', 'TOBE_e2', 'L')
T.mflow('TOBE_M1', 'TOBE_t1', 'B', 'TOBE_s2', 'T', 'Datos del reclamo')
T.mflow('TOBE_M2', 'TOBE_t8', 'T', 'TOBE_c1', 'B', 'Notificación digital')

os.makedirs(os.path.join(ROOT, 'prototipo', 'bpmn'), exist_ok=True)
HASHF = os.path.join(ROOT, 'herramientas', '.bpmn_generado.sha256')
prev = json.load(open(HASHF)) if os.path.exists(HASHF) else {}
outputs = {}
for D, fig, bp, msgs in [
    (A, 'figuras/bpmn_asis.tex', 'prototipo/bpmn/SEDAPAR_reclamos_ASIS.bpmn',
     [('Msg_ASIS_reclamo', 'reclamo-recibido'), ('Msg_ASIS_resolucion', 'resolucion-notificada')]),
    (T, 'figuras/bpmn_tobe.tex', 'prototipo/bpmn/SEDAPAR_reclamos_TOBE.bpmn',
     [('Msg_TOBE_reclamo', 'reclamo-recibido'), ('Msg_TOBE_notificacion', 'notificacion-resolucion')]),
]:
    outputs[fig] = D.tikz()
    outputs[bp] = D.xml(msgs)
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
blocked = []
for rel in outputs:
    path = os.path.join(ROOT, rel)
    if os.path.exists(path) and rel in prev:
        if sha(open(path).read()) != prev[rel]:
            blocked.append(rel)
if blocked and not FORCE:
    sys.exit('No se escribió nada: estos archivos cambiaron a mano desde la última generación: '
             + ', '.join(blocked) + '. Revísalos o usa --force.')
for rel, txt in outputs.items():
    open(os.path.join(ROOT, rel), 'w').write(txt)
json.dump({rel: sha(t) for rel, t in outputs.items()}, open(HASHF, 'w'), indent=1)
print('ok')
