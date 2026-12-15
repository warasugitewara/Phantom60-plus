"""Writes the project's own footprints into lib/kb.pretty (KiCad 7+ s-expression format).

Geometry sources (read as data, not run):
- Choc hotswap socket pads/holes: ergogen 4.3.0 built-in choc.js and ceoloide switch_choc_v1_v2.js
  (both give holes at (0,-5.95) and (5,-3.75) d3.0, pads 2.6x2.6 at (-3.275,-5.95) and (8.275,-3.75)).
  Choc V2 centre hole 5.0 mm: ceoloide, confirmed by Kailh drawing CPG1353S01D01-21 (Purple Iris).
  Corner peg hole: 2x1.5 mm slot at (-5,5.15), long side along y, from that drawing (Pattern Side).
- XIAO nRF52840 Plus pads: Seeed OSHW-XIAO-Series KiCad library XIAO-nRF52840-Plus-SMD.
- nice!view header order MOSI,SCK,VCC,GND,CS and 14x36 outline: ceoloide display_nice_view.js.
"""
import os

LIB = os.path.join(os.path.dirname(__file__), '..', 'lib', 'kb.pretty')


def head(name, descr, layer='F.Cu'):
    return f'(footprint "{name}" (version 20221018) (generator kb) (layer "{layer}")\n  (descr "{descr}")\n' \
           f'  (attr through_hole)\n' \
           f'  (fp_text reference "REF**" (at 0 0) (layer "F.SilkS") hide (effects (font (size 1 1) (thickness 0.15))))\n' \
           f'  (fp_text value "{name}" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n'


def line(x1, y1, x2, y2, layer, w=0.12):
    return f'  (fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'


def rect(x1, y1, x2, y2, layer, w=0.12):
    return line(x1, y1, x2, y1, layer, w) + line(x2, y1, x2, y2, layer, w) + line(x2, y2, x1, y2, layer, w) + line(x1, y2, x1, y1, layer, w)


def npth(x, y, d):
    return f'  (pad "" np_thru_hole circle (at {x} {y}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask"))\n'


def choc_v2_hotswap():
    s = head('Choc_V2_Hotswap_B', 'Kailh Choc V2 (PG1353) switch with Kailh Choc hotswap socket on the back')
    s += npth(0, 0, 5.0)            # Choc V2 centre post (V1 would be 3.4)
    s += npth(5.5, 0, 1.9)          # V1 side legs (kept so V1 also fits)
    s += npth(-5.5, 0, 1.9)
    s += '  (pad "" np_thru_hole oval (at -5 5.15) (size 1.5 2) (drill oval 1.5 2) (layers "*.Cu" "*.Mask"))\n'  # V2 corner peg slot 2x1.5 (Kailh drawing)
    s += npth(0, -5.95, 3.0)        # socket holes (back side)
    s += npth(5, -3.75, 3.0)
    s += '  (pad "1" smd rect (at -3.275 -5.95) (size 2.6 2.6) (layers "B.Cu" "B.Paste" "B.Mask"))\n'
    s += '  (pad "2" smd rect (at 8.275 -3.75) (size 2.6 2.6) (layers "B.Cu" "B.Paste" "B.Mask"))\n'
    s += rect(-7, -7, 7, 7, 'F.SilkS')            # 14 mm switch body
    s += rect(-9, -9, 9, 9, 'Dwgs.User', 0.1)     # keycap (1u)
    # socket outline on the back
    s += rect(-4.6, -7.4, 9.6, -2.3, 'B.SilkS')
    s += rect(-7.3, -7.3, 7.3, 7.3, 'F.CrtYd', 0.05)
    s += ')\n'
    return s


XIAO_PADS = [  # number, x, y, w, h, shape (from Seeed library, footprint orientation 0, USB at +x)
    *[(str(i + 1), 7.62 - 2.54 * i, -8.255, 0.95, 2.032, 'rr') for i in range(7)],
    *[(str(i + 8), -7.62 + 2.54 * i, 8.255, 0.95, 2.032, 'rr') for i in range(7)],
    *[(str(i + 15), 6.35 - 2.54 * i, -8.655, 0.95, 1.232, 'rr') for i in range(6)],
    *[(str(i + 21), -6.35 + 2.54 * i, 8.655, 0.95, 1.232, 'rr') for i in range(3)],
    ('24', 8.5725, -1.27, 1.7, 1.7, 'c'), ('25', 8.5725, 1.27, 1.7, 1.7, 'c'),
    ('26', 6.0325, -1.27, 1.7, 1.7, 'c'), ('27', 6.0325, 1.27, 1.7, 1.7, 'c'),
    ('28', -5.517823, -0.993988, 2.5, 1.1, 'rr'), ('29', -5.517823, 1.006012, 2.5, 1.1, 'rr'),
]


def xiao_plus():
    s = head('XIAO_nRF52840_Plus_SMD', 'Seeed XIAO nRF52840 Plus, surface mounted on castellations; '
             'through holes under RST/GND/BAT back pads so they can be soldered from the board back')
    for (n, x, y, w, h, sh) in XIAO_PADS:
        if sh == 'c':
            s += f'  (pad "{n}" smd circle (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste"))\n'
        else:
            s += f'  (pad "{n}" smd roundrect (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.1))\n'
    # hand-solder holes from the back for RST (26), GND (27), VBAT (28), GND (29)
    for (n, x, y) in [('26', 6.0325, -1.27), ('27', 6.0325, 1.27), ('28', -5.517823, -0.993988), ('29', -5.517823, 1.006012)]:
        s += f'  (pad "{n}" thru_hole circle (at {x} {y}) (size 1.4 1.4) (drill 0.8) (layers "*.Cu" "*.Mask"))\n'
    s += rect(-10.5, -8.9, 10.5, 8.9, 'F.SilkS')
    s += rect(10.5, -4.5, 12.0, 4.5, 'F.SilkS')   # USB-C end (+x)
    s += rect(-10.8, -9.3, 12.3, 9.3, 'F.CrtYd', 0.05)
    s += '  (fp_text user "USB" (at 9 0 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    s += ')\n'
    return s


def nice_view():
    s = head('nice_view_socket', 'nice!view 5-pin header, pin order MOSI SCK VCC GND CS (left to right with the header at the bottom)')
    for i, nm in enumerate(['MOSI', 'SCK', 'VCC', 'GND', 'CS']):
        x = -5.08 + 2.54 * i
        shape = 'rect' if i == 0 else 'oval'
        s += f'  (pad "{i + 1}" thru_hole {shape} (at {x} 16.7) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))\n'
        s += f'  (fp_text user "{nm}" (at {x} 14.2 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    s += rect(-7, -18, 7, 18, 'F.SilkS')
    s += rect(-5.4, -11.9, 5.4, 13.4, 'F.Fab')
    s += rect(-7.2, -18.2, 7.2, 18.2, 'F.CrtYd', 0.05)
    s += ')\n'
    return s


def write_all():
    os.makedirs(LIB, exist_ok=True)
    for name, txt in [('Choc_V2_Hotswap_B', choc_v2_hotswap()), ('XIAO_nRF52840_Plus_SMD', xiao_plus()), ('nice_view_socket', nice_view())]:
        with open(os.path.join(LIB, name + '.kicad_mod'), 'w') as f:
            f.write(txt)


if __name__ == '__main__':
    write_all()
    print('footprints written to', LIB)
