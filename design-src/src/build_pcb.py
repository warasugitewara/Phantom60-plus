"""Runs inside the kicad/kicad:9.0 container (pcbnew Python).
python3 build_pcb.py <half>   -> build/<half>_unrouted.kicad_pcb, build/<half>.dsn, build/<half>_mech.json
"""
import json, math, os, sys
import pcbnew as P

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SYS = '/usr/share/kicad/footprints'
MYLIB = os.path.join(ROOT, 'lib', 'kb.pretty')
OX, OY = 80.0, 60.0          # move the drawing onto the sheet
MM = P.FromMM


def V(x, y):
    return P.VECTOR2I(MM(x + OX), MM(y + OY))


def load(lib, name):
    fp = P.FootprintLoad(lib, name)
    assert fp is not None, (lib, name)
    return fp


class Builder:
    def __init__(self, half):
        self.half = half
        self.d = json.load(open(os.path.join(ROOT, 'build', half + '.json')))
        self.b = P.CreateEmptyBoard()
        self.nets = {}
        self.refs = {}
        ds = self.b.GetDesignSettings()
        ds.SetCopperLayerCount(2)
        nc = ds.m_NetSettings.GetDefaultNetclass()
        nc.SetTrackWidth(MM(0.25)); nc.SetClearance(MM(0.2))
        nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
        ds.m_TrackMinWidth = MM(0.15); ds.m_ViasMinSize = MM(0.5); ds.m_MinThroughDrill = MM(0.3)
        ds.m_CopperEdgeClearance = MM(0.4)

    def net(self, name):
        if name is None:
            return None
        if name not in self.nets:
            n = P.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def place(self, fp, prefix, x, y, rot=0, back=False, padnets=None, value=None):
        n = self.refs.get(prefix, 0) + 1
        self.refs[prefix] = n
        fp.SetReference(f'{prefix}{n}')
        if value:
            fp.SetValue(value)
        self.b.Add(fp)
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        if back:
            fp.Flip(V(x, y), P.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in fp.Pads():
            nm = (padnets or {}).get(pad.GetNumber())
            if nm:
                pad.SetNet(self.net(nm))
        return fp

    def build(self):
        d = self.d
        # switches + diodes (COL2ROW: COL -> switch -> diode anode, cathode -> ROW)
        for s in d['switches']:
            dn = f"DN_{s['label']}"
            self.place(load(MYLIB, 'Choc_V2_Hotswap_B'), 'SW', s['x'], s['y'],
                       padnets={'1': s['col_net'], '2': dn}, value=s['label'])
            self.place(load(f'{SYS}/Diode_SMD.pretty', 'D_SOD-123'), 'D', s['x'], s['y'] + 6.6, back=True,
                       padnets={'1': s['row_net'], '2': dn}, value='1N4148W')
        e = d['encoder']
        self.place(load(f'{SYS}/Rotary_Encoder.pretty', 'RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm'), 'ENC',
                   e['x'] - 7.5, e['y'] - 2.5,
                   padnets={'A': 'ENC_A', 'B': 'ENC_B', 'C': 'GND', 'S1': e['col_net'], 'S2': 'DN_ENC'}, value='EC11')
        self.place(load(f'{SYS}/Diode_SMD.pretty', 'D_SOD-123'), 'D', e['x'] + 7.0, e['y'] + 6.6, rot=90, back=True,
                   padnets={'1': e['row_net'], '2': 'DN_ENC'}, value='1N4148W')
        # XIAO
        pins = d['pins']
        xn = {}
        for i in range(11):
            xn[str(i + 1)] = pins.get(f'D{i}')
        xn.update({'12': '3V3', '13': 'GND', '27': 'GND', '29': 'GND', '28': 'VBAT'})
        for i, dn in enumerate(range(11, 20)):
            xn[str(15 + i)] = pins.get(f'D{dn}')
        x = d['xiao']
        self.place(load(MYLIB, 'XIAO_nRF52840_Plus_SMD'), 'U', x['x'], x['y'], rot=x['rot'], padnets=xn,
                   value='XIAO nRF52840 Plus')
        v = d['view']
        self.place(load(MYLIB, 'nice_view_socket'), 'DISP', v['x'], v['y'], rot=180,
                   padnets={'1': 'VIEW_MOSI', '2': 'VIEW_SCK', '3': '3V3', '4': 'GND', '5': 'VIEW_CS'}, value='nice!view')
        p = d['pwr']
        self.place(load(f'{SYS}/Button_Switch_SMD.pretty', 'SW_SPDT_PCM12'), 'SWP', p['x'], p['y'], rot=180,
                   padnets={'2': 'BAT+', '1': 'VBAT'}, value='PCM12SMTR power')
        j = d['jst']
        self.place(load(f'{SYS}/Connector_JST.pretty', 'JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal'), 'J',
                   j['x'], j['y'], rot=180, back=True, padnets={'1': 'BAT+', '2': 'GND'}, value='battery JST PH')
        self.outline('outline_final' if 'outline_final' in self.d else 'outline')
        self.holes()
        self.power_netclass()

    def outline(self, key='outline'):
        pts = self.d[key]
        for a, b in zip(pts, pts[1:]):
            sh = P.PCB_SHAPE(self.b)
            sh.SetShape(P.SHAPE_T_SEGMENT)
            sh.SetStart(V(*a)); sh.SetEnd(V(*b))
            sh.SetLayer(P.Edge_Cuts); sh.SetWidth(MM(0.1))
            self.b.Add(sh)

    # --- mechanical: screw holes and case support pillars ---------------------------------
    def inside(self, x, y, poly):
        c = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c

    def edge_dist(self, x, y, poly):
        best = 1e9
        for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy or 1)))
            best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
        return best

    def pad_boxes(self, layers=None):
        out = []
        for fp in self.b.GetFootprints():
            for pad in fp.Pads():
                if layers and not any(pad.IsOnLayer(l) for l in layers) and pad.GetAttribute() not in (P.PAD_ATTRIB_NPTH, P.PAD_ATTRIB_PTH):
                    continue
                bb = pad.GetBoundingBox()
                out.append((P.ToMM(bb.GetLeft()) - OX, P.ToMM(bb.GetTop()) - OY, P.ToMM(bb.GetRight()) - OX, P.ToMM(bb.GetBottom()) - OY))
        return out

    def fp_boxes(self, refs_prefix):
        out = []
        for fp in self.b.GetFootprints():
            ref = fp.GetReference()
            if any(ref.startswith(p) and ref[len(p):].isdigit() for p in refs_prefix):
                bb = fp.GetBoundingBox(False)
                out.append((P.ToMM(bb.GetLeft()) - OX, P.ToMM(bb.GetTop()) - OY, P.ToMM(bb.GetRight()) - OX, P.ToMM(bb.GetBottom()) - OY))
        return out

    @staticmethod
    def box_dist(x, y, b):
        dx = max(b[0] - x, 0, x - b[2]); dy = max(b[1] - y, 0, y - b[3])
        return math.hypot(dx, dy)

    def holes(self):
        U = self.d['U']
        poly = self.d['outline']
        sw = self.d['switches']
        # candidate points: corners of every key cell
        cand = set()
        for s in sw:
            hw = s['w'] * U / 2
            for cx in (s['x'] - hw, s['x'] + hw):
                for cy in (s['y'] - U / 2, s['y'] + U / 2):
                    cand.add((round(cx, 3), round(cy, 3)))
        corners = set(cand)
        # plus a grid inside the controller strip, outside XIAO / display / switches
        allpads = self.pad_boxes()
        bodies = self.fp_boxes(['U', 'DISP', 'ENC', 'SWP', 'J'])
        battery = self.battery_rect()
        def ok(x, y, rpad, redge):
            if not self.inside(x, y, poly) or self.edge_dist(x, y, poly) < redge:
                return False
            if any(self.box_dist(x, y, b) < rpad for b in allpads):
                return False
            if any(self.box_dist(x, y, b) < 2.4 for b in bodies):
                return False
            return True
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        gx = math.floor(min(xs))
        while gx < max(xs):
            gy = math.floor(min(ys))
            while gy < max(ys):
                cand.add((float(gx), float(gy)))
                gy += 1.0
            gx += 1.0
        # screw head (M2, about 3.8 mm) must clear every switch housing (15 x 15 mm) by 0.3 mm
        bodies_sw = [(s['x'] - 7.5, s['y'] - 7.5, s['x'] + 7.5, s['y'] + 7.5) for s in sw]
        bat = (battery[0] - 3, battery[1] - 3, battery[2] + 3, battery[3] + 3)
        good = [c for c in sorted(cand) if ok(c[0], c[1], 2.3, 2.6)
                and not (bat[0] < c[0] < bat[2] and bat[1] < c[1] < bat[3])
                and all(self.box_dist(c[0], c[1], b) >= 2.2 for b in bodies_sw)]
        # greedy spread: start from the corner most distant from centroid, then farthest-point
        chosen = []
        if good:
            cx = sum(p[0] for p in good) / len(good); cy = sum(p[1] for p in good) / len(good)
            chosen.append(max(good, key=lambda p: math.hypot(p[0] - cx, p[1] - cy)))
            while len(chosen) < 8:
                nxt = max(good, key=lambda p: min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in chosen))
                if min(math.hypot(nxt[0] - q[0], nxt[1] - q[1]) for q in chosen) < 32:
                    break
                chosen.append(nxt)
        for (x, y) in chosen:
            fp = load(f'{SYS}/MountingHole.pretty', 'MountingHole_2.2mm_M2')
            self.place(fp, 'H', x, y)
        # pillars: other cell corners whose underside is clear (bottom pads/holes) by 2 mm, not over the battery
        bpads = self.pad_boxes([P.B_Cu])
        pillars = []
        for (x, y) in sorted(corners):
            if (x, y) in chosen or not self.inside(x, y, poly) or self.edge_dist(x, y, poly) < 2.0:
                continue
            if any(self.box_dist(x, y, b) < 2.0 for b in bpads):
                continue
            if battery[0] - 2 < x < battery[2] + 2 and battery[1] - 2 < y < battery[3] + 2:
                continue
            if any(math.hypot(x - p[0], y - p[1]) < 15 for p in pillars + chosen):
                continue
            pillars.append((x, y))
        self.mech = dict(holes=chosen, pillars=pillars, battery=battery)

    def battery_rect(self):
        # DTP443442: 35 x 44 x 4.6 mm, under the controller strip (in the case, below the sockets)
        xs = [p[0] for p in self.d['outline']]
        if self.half == 'left':
            return (max(xs) - 36.2, -2.0, max(xs) - 1.2, 42.0)
        return (min(xs) + 1.2, -2.0, min(xs) + 36.2, 42.0)

    def power_netclass(self):
        ds = self.b.GetDesignSettings()
        ns = ds.m_NetSettings
        pwr = P.NETCLASS('Power')
        pwr.SetTrackWidth(MM(0.4)); pwr.SetClearance(MM(0.2)); pwr.SetViaDiameter(MM(0.7)); pwr.SetViaDrill(MM(0.35))
        ns.SetNetclass('Power', pwr)
        for n in ['GND', 'VBAT', 'BAT+', '3V3']:
            ns.SetNetclassPatternAssignment(n, 'Power')

    def save(self):
        out = os.path.join(ROOT, 'build')
        self.b.BuildListOfNets()
        P.SaveBoard(os.path.join(out, f'{self.half}_unrouted.kicad_pcb'), self.b)
        self.mech['switch_bodies'] = [(s['x'], s['y']) for s in self.d['switches']]
        # routing copy: same parts, edge moved 0.5 mm inward so Freerouting keeps copper off the edge
        for dw in list(self.b.GetDrawings()):
            if dw.GetLayer() == P.Edge_Cuts:
                self.b.Remove(dw)
        self.outline('route_outline')
        json.dump(self.mech, open(os.path.join(out, f'{self.half}_mech.json'), 'w'), indent=1)
        ok = P.ExportSpecctraDSN(self.b, os.path.join(out, f'{self.half}.dsn'))
        print(self.half, 'footprints', len(self.b.GetFootprints()), 'nets', len(self.nets),
              'holes', len(self.mech['holes']), 'pillars', len(self.mech['pillars']), 'dsn', ok)


if __name__ == '__main__':
    b = Builder(sys.argv[1])
    b.build()
    b.save()
