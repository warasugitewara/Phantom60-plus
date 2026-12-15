"""Key layout, matrix, pin map and placement for both halves.

Units: U = 19.0 mm key pitch. Coordinates in mm, x right, y down (KiCad).
Key tuples: (label, x_u, y_u, w_u) with x/y the top-left corner in units.
Writes build/<half>.json for the pcbnew builder and the case generator.
"""
import json, os
from shapely.geometry import box, Point
from shapely.ops import unary_union

U = 19.0
OUT = os.path.join(os.path.dirname(__file__), '..', 'build')

LEFT_KEYS = [
    # row 0
    ('Esc', 0, 0, 1), ('1', 1, 0, 1), ('2', 2, 0, 1), ('3', 3, 0, 1), ('4', 4, 0, 1), ('5', 5, 0, 1), ('6', 6, 0, 1),
    # row 1
    ('Tab', 0, 1, 1.5), ('Q', 1.5, 1, 1), ('W', 2.5, 1, 1), ('E', 3.5, 1, 1), ('R', 4.5, 1, 1), ('T', 5.5, 1, 1), ('L+1', 6.5, 1, 1),
    # row 2
    ('Caps', 0, 2, 1.75), ('A', 1.75, 2, 1), ('S', 2.75, 2, 1), ('D', 3.75, 2, 1), ('F', 4.75, 2, 1), ('G', 5.75, 2, 1), ('L+2', 6.75, 2, 1),
    # row 3 (Shift 2.25u split into 1.25u + 1u)
    ('Shift', 0, 3, 1.25), ('L+S', 1.25, 3, 1), ('Z', 2.25, 3, 1), ('X', 3.25, 3, 1), ('C', 4.25, 3, 1), ('V', 5.25, 3, 1), ('B', 6.25, 3, 1), ('L+3', 7.25, 3, 1),
    # row 4 (Space 2.25u split into 1.25u + 1u)
    ('Ctrl', 0, 4, 1.25), ('Win', 1.25, 4, 1.25), ('Alt', 2.5, 4, 1.25), ('Spc1', 3.75, 4, 1.25), ('Spc2', 5.0, 4, 1), ('Mac', 6.0, 4, 1),
    # outer side column
    ('Side1', -1, 1, 1), ('Side2', -1, 2, 1), ('Side3', -1, 3, 1),
]
RIGHT_KEYS = [
    ('7', 0, 0, 1), ('8', 1, 0, 1), ('9', 2, 0, 1), ('0', 3, 0, 1), ('-', 4, 0, 1), ('=', 5, 0, 1), ('BS1', 6, 0, 1), ('BS2', 7, 0, 1),
    ('R+1', -0.5, 1, 1), ('Y', 0.5, 1, 1), ('U', 1.5, 1, 1), ('I', 2.5, 1, 1), ('O', 3.5, 1, 1), ('P', 4.5, 1, 1), ('[', 5.5, 1, 1), (']', 6.5, 1, 1), ('\\', 7.5, 1, 1.5),
    ('R+2', -0.25, 2, 1), ('H', 0.75, 2, 1), ('J', 1.75, 2, 1), ('K', 2.75, 2, 1), ('L', 3.75, 2, 1), (';', 4.75, 2, 1), ("'", 5.75, 2, 1), ('Ent1', 6.75, 2, 1.25), ('Ent2', 8.0, 2, 1),
    ('R+3', 0.25, 3, 1), ('N', 1.25, 3, 1), ('M', 2.25, 3, 1), (',', 3.25, 3, 1), ('.', 4.25, 3, 1), ('/', 5.25, 3, 1), ('Shft1', 6.25, 3, 1.75), ('Shft2', 8.0, 3, 1),
    ('RMac', 0, 4, 1), ('Spc1', 1.0, 4, 1.25), ('Spc2', 2.25, 4, 1), ('Alt', 3.25, 4, 1.25), ('Fn', 4.5, 4, 1.25), ('Ctrl', 5.75, 4, 1.25),
    ('Side1', 9, 1, 1), ('Side2', 9, 2, 1), ('Side3', 9, 3, 1),
]

# XIAO nRF52840 Plus pins (Seeed wiki pin map). D16 = P0.31 battery sense, never used.
GPIO = {'D0': 'P0.02', 'D1': 'P0.03', 'D2': 'P0.28', 'D3': 'P0.29', 'D4': 'P0.04', 'D5': 'P0.05',
        'D6': 'P1.11', 'D7': 'P1.12', 'D8': 'P1.13', 'D9': 'P1.14', 'D10': 'P1.15',
        'D11': 'P0.15', 'D12': 'P0.19', 'D13': 'P1.01', 'D14': 'P0.09', 'D15': 'P0.10',
        'D17': 'P1.03', 'D18': 'P1.05', 'D19': 'P1.07'}

HALVES = {
    'left': dict(
        keys=LEFT_KEYS, ncols=7,
        cols=['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6'],
        rows=['D11', 'D12', 'D13', 'D18', 'D19', 'D14'],
        enc_a='D7', enc_b='D17', view={'SCK': 'D8', 'MOSI': 'D10', 'CS': 'D9'},
        encoder_cell=(-1, 0),
        ctrl_x=155.0,          # XIAO / nice!view centre x
        ctrl_rect=(133.5, -4.2, 170.0, 57.0),
        pwr=(139.0, -2.5), rst=(139.0, 10.0), jst=(158.0, 49.0),
    ),
    'right': dict(
        keys=RIGHT_KEYS, ncols=8,
        cols=['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D15'],
        rows=['D11', 'D12', 'D13', 'D18', 'D19', 'D14'],
        enc_a='D7', enc_b='D17', view={'SCK': 'D8', 'MOSI': 'D10', 'CS': 'D9'},
        encoder_cell=(9, 0),
        ctrl_x=-28.5,
        ctrl_rect=(-46.0, -4.2, -10.0, 57.0),
        pwr=(-14.5, -2.5), rst=(-41.5, 10.0), jst=(-28.5, 49.0),
    ),
}

XIAO_CY = 5.5       # XIAO centre y (USB-C points up, module end flush with the board edge at y=-5.0)
VIEW_CY = 38.0      # nice!view centre y (36 mm tall, header at the top)


def assign_matrix(keys, nrows, ncols):
    """Physical rows 0-4 -> logical rows 0-4; side keys, encoder push and overflow -> row 5."""
    out = {}
    extra = []
    for r in range(5):
        row = sorted([k for k in keys if k[2] == r and not k[0].startswith('Side')], key=lambda k: k[1])
        for i, k in enumerate(row):
            if i < ncols:
                out[k[0]] = (r, i)
            else:
                extra.append(k[0])
    extra = [k[0] for k in keys if k[0].startswith('Side')] + ['EncPush'] + extra
    assert len(extra) <= ncols, extra
    for i, name in enumerate(extra):
        out[name] = (5, i)
    return out


def build(half):
    h = HALVES[half]
    keys = h['keys']
    mat = assign_matrix(keys, 6, h['ncols'])
    sw = []
    for (lab, xu, yu, wu) in keys:
        cx, cy = (xu + wu / 2) * U, (yu + 0.5) * U
        r, c = mat[lab]
        sw.append(dict(label=lab, x=cx, y=cy, w=wu, row=r, col=c,
                       row_net='ROW%d' % r, col_net='COL%d' % c))
    ex, ey = h['encoder_cell']
    enc = dict(x=(ex + 0.5) * U, y=(ey + 0.5) * U)
    r, c = mat['EncPush']
    enc.update(row_net='ROW%d' % r, col_net='COL%d' % c)

    caps = [box(xu * U + 0.5, yu * U + 0.5, (xu + wu) * U - 0.5, (yu + 1) * U - 0.5) for (_, xu, yu, wu) in keys]
    cells = [box(xu * U, yu * U, (xu + wu) * U, (yu + 1) * U) for (_, xu, yu, wu) in keys]
    cells.append(box(ex * U, ey * U, (ex + 1) * U, (ey + 1) * U))
    cr = h['ctrl_rect']
    cells.append(box(*cr))
    outline = unary_union(cells).buffer(4, join_style=2).buffer(-4, join_style=2)
    outline = outline.buffer(0.8, join_style=2)  # 0.8 mm outside the key grid so socket pads clear the edge
    outline = outline.simplify(0.01)
    assert outline.geom_type == 'Polygon', outline.geom_type

    pins = {}
    for i, n in enumerate(h['cols']):
        pins[n] = 'COL%d' % i
    for i, n in enumerate(h['rows']):
        pins[n] = 'ROW%d' % i
    pins[h['enc_a']] = 'ENC_A'
    pins[h['enc_b']] = 'ENC_B'
    for k, n in h['view'].items():
        pins[n] = 'VIEW_' + k
    assert len(pins) == len(set(pins)), 'pin reused'

    data = dict(
        half=half, U=U, switches=sw, encoder=enc,
        xiao=dict(x=h['ctrl_x'], y=XIAO_CY, rot=90),
        view=dict(x=h['ctrl_x'], y=VIEW_CY),
        pwr=dict(x=h['pwr'][0], y=h['pwr'][1]),
        rst=dict(x=h['rst'][0], y=h['rst'][1]),
        jst=dict(x=h['jst'][0], y=h['jst'][1]),
        pins=pins, gpio={k: GPIO[k] for k in pins},
        outline=list(outline.exterior.coords),
        caps=[list(c.exterior.coords) for c in caps],
        matrix={s['label']: [s['row'], s['col']] for s in sw} | {'EncPush': list(mat['EncPush'])},
    )
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, half + '.json'), 'w') as f:
        json.dump(data, f, indent=1)
    print(half, 'keys', len(sw), '+enc push; pins used', len(pins), 'of 19;',
          'outline bbox', [round(v, 1) for v in outline.bounds])


if __name__ == '__main__':
    for half in HALVES:
        build(half)
