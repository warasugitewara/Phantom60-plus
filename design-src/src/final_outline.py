"""Host: fill the two empty notches on the right half's top edge (between the controller and the
number row, and the empty cell left of the encoder). Written as outline_final; the routing
boundary stays as it was, so the routed copper is unaffected."""
import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
FILL = {'left': [], 'right': [box(-10.5, -0.8, 0.5, 19.0), box(151.5, -0.8, 171.5, 19.0)]}
for h in ('left', 'right'):
    p = f'build/{h}.json'
    d = json.load(open(p))
    poly = unary_union([Polygon(d['outline'])] + FILL[h]).simplify(0.01)
    assert poly.geom_type == 'Polygon'
    d['outline_final'] = list(poly.exterior.coords)
    json.dump(d, open(p, 'w'), indent=1)
    print(h, len(d['outline']), '->', len(d['outline_final']), [round(v, 1) for v in poly.bounds])
