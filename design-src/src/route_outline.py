"""Host: add a routing boundary 0.5 mm inside the board edge to build/<half>.json."""
import json, sys
from shapely.geometry import Polygon
for h in ('left', 'right'):
    p = f'build/{h}.json'
    d = json.load(open(p))
    inner = Polygon(d['outline']).buffer(-0.5, join_style=2).simplify(0.01)
    d['route_outline'] = list(inner.exterior.coords)
    json.dump(d, open(p, 'w'), indent=1)
    print(h, 'route outline', len(d['route_outline']))
