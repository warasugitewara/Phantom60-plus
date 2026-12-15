"""Inside container: import Freerouting SES, add GND pours, save final board.
python3 finish_pcb.py <half>"""
import os, sys
import pcbnew as P

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
half = sys.argv[1]
b = P.LoadBoard(os.path.join(ROOT, 'build', f'{half}_unrouted.kicad_pcb'))
assert P.ImportSpecctraSES(b, os.path.join(ROOT, 'build', f'{half}.ses')), 'SES import failed'

# Freerouting sometimes necks a track down at a pad; bring those back to 0.2 mm
thin = 0
for t in b.GetTracks():
    if t.Type() == P.PCB_TRACE_T and t.GetWidth() < P.FromMM(0.2):
        t.SetWidth(P.FromMM(0.2)); thin += 1
print('widened tracks', thin)

import json
d = json.load(open(os.path.join(ROOT, 'build', f'{half}.json')))
OX, OY = 80.0, 60.0
pts = d.get('outline_final', d['outline'])

gnd = b.FindNet('GND')
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
L, T, R, B = (P.FromMM(min(xs) + OX - 2), P.FromMM(min(ys) + OY - 2), P.FromMM(max(xs) + OX + 2), P.FromMM(max(ys) + OY + 2))
for layer in (P.F_Cu, P.B_Cu):
    z = P.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(gnd)
    z.SetLocalClearance(P.FromMM(0.3))
    z.SetMinThickness(P.FromMM(0.25))
    z.SetPadConnection(P.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(P.FromMM(0.3))
    z.SetThermalReliefSpokeWidth(P.FromMM(0.4))
    for x, y in [(L, T), (R, T), (R, B), (L, B)]:
        z.AppendCorner(P.VECTOR2I(int(x), int(y)), -1)
    b.Add(z)
for fp in b.GetFootprints():
    if fp.GetReference() == 'U1':
        for pad in fp.Pads():
            if pad.GetNetname() == 'GND':
                pad.SetLocalZoneConnection(P.ZONE_CONNECTION_FULL)
P.ZONE_FILLER(b).Fill(b.Zones())

# hide value fields on the copper/silk side to keep silk clean; title block text
for fp in b.GetFootprints():
    fp.Value().SetVisible(False)
tb = b.GetTitleBlock()
tb.SetTitle(f'Split keyboard ({half} half)')
tb.SetRevision('v0.1')
tb.SetDate('2026-12-15')

out = os.path.join(ROOT, 'out', 'pcb', half)
os.makedirs(out, exist_ok=True)
P.SaveBoard(os.path.join(out, f'{half}.kicad_pcb'), b)
tracks = [t for t in b.GetTracks() if t.Type() == P.PCB_TRACE_T]
vias = [t for t in b.GetTracks() if t.Type() == P.PCB_VIA_T]
open(os.path.join(out, f'{half}.kicad_dru'), 'w').write(
    '(version 1)\n(rule "one spoke is enough for GND pads with a track"\n  (constraint min_resolved_spokes (min 1)))\n')
print(half, 'tracks', len(tracks), 'vias', len(vias))
