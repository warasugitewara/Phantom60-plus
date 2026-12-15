"""Inside container, after finish_pcb.py: small fixes found by DRC after the 2026-12-16 slot reroute.
- ENC1 GND pads: solid zone connection (thermal spokes landed on an isolated island).
- Tracks that were widened back to 0.2 mm and now sit a few microns too close: 0.19 mm.
python3 post_fix.py <half>"""
import os, sys
import pcbnew as P
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
half = sys.argv[1]
p = os.path.join(ROOT, 'out', 'pcb', half, f'{half}.kicad_pcb')
b = P.LoadBoard(p)
for fp in b.GetFootprints():
    if fp.GetReference() == 'ENC1':
        for pad in fp.Pads():
            if pad.GetNetname() == 'GND':
                pad.SetLocalZoneConnection(P.ZONE_CONNECTION_FULL)
for x, y, net in [(198.2643, 73.0094, 'ENC_B'), (198.2490, 72.9941, 'ENC_B')] if half == 'left' else []:
    for t in b.GetTracks():
        if t.Type() == P.PCB_TRACE_T and t.GetNetname() == net:
            c = (P.ToMM(t.GetStart().x + t.GetEnd().x) / 2, P.ToMM(t.GetStart().y + t.GetEnd().y) / 2)
            if abs(c[0] - x) < 0.2 and abs(c[1] - y) < 0.2:
                t.SetWidth(P.FromMM(0.19)); print('narrowed', net, round(P.ToMM(t.GetLength()), 4))
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(p, b)
