"""Write an OpenSCAD scene of the assembled keyboard (both halves) for a picture of the finished build.
Everything is approximate: keycaps, switch bodies, knob and modules are simple blocks."""
import json, os, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')   # design-src/
GAP = 30.0
PCB_Z = 9.0; PCB_T = 1.6; TOP = PCB_Z + PCB_T
LABEL = {'Spc1': '', 'Spc2': '', 'BS1': 'BS', 'BS2': 'BS', 'Ent1': 'Ent', 'Ent2': 'Ent',
         'Shft1': 'Shift', 'Shft2': 'Shift', 'Mac': '', 'RMac': '', 'Side1': '', 'Side2': '', 'Side3': '',
         'L+1': '', 'L+2': '', 'L+3': '', 'L+S': '', 'R+1': '', 'R+2': '', 'R+3': ''}
ACCENT = {'Mac', 'RMac', 'Side1', 'Side2', 'Side3', 'L+1', 'L+2', 'L+3', 'R+1', 'R+2', 'R+3', 'L+S'}
MOD = {'Esc', 'Tab', 'Caps', 'Shift', 'Ctrl', 'Win', 'Alt', 'Fn', 'BS1', 'BS2', 'Ent1', 'Ent2', 'Shft1', 'Shft2'}

def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')

def half(name, dx):
    d = json.load(open(f'{B}/build/{name}.json'))
    out = [f'// {name}', f'translate([{dx}, 0, 0]) mirror([0, 1, 0]) {{']
    out.append(f'  color("#34373c") mirror([0,1,0]) import("../out/case/{"case_left" if name == "left" else "case_right_assembled_check"}.stl", convexity=6);'.replace('mirror', 'mirror'))
    pts = d.get('outline_final', d['outline'])[:-1]
    out.append(f'  color("#1d4d36") translate([0,0,{PCB_Z}]) linear_extrude({PCB_T}) polygon({json.dumps(pts)});')
    for s, cap in zip(d['switches'], d['caps']):
        xs = [p[0] for p in cap]; ys = [p[1] for p in cap]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        out.append(f'  color("#202022") translate([{s["x"]-7.5},{s["y"]-7.5},{TOP}]) cube([15,15,3]);')
        col = '#e07a3a' if s['label'] in ACCENT else ('#9aa0a6' if s['label'] in MOD else '#ececE8')
        cz = TOP + 5.2
        out.append(f'  color("{col}") translate([{x0+0.3},{y0+0.3},{cz}]) '
                   f'hull() {{ cube([{x1-x0-0.6},{y1-y0-0.6},0.1]); translate([1.2,1.2,2.6]) cube([{x1-x0-3.0},{y1-y0-3.0},0.1]); }}')
        lab = LABEL.get(s['label'], s['label'])
        if lab:
            sz = 4.2 if len(lab) == 1 else 2.6
            out.append(f'  color("#2a2a2a") translate([{s["x"]},{s["y"]},{cz+2.65}]) mirror([0,1,0]) linear_extrude(0.25) '
                       f'text("{esc(lab)}", size={sz}, font="Liberation Sans:style=Bold", halign="center", valign="center");')
    e = d['encoder']
    out.append(f'  color("#202022") translate([{e["x"]-6},{e["y"]-6},{TOP}]) cube([12,12,6.5]);')
    out.append(f'  color("#b8bcc2") translate([{e["x"]},{e["y"]},{TOP+8}]) cylinder(d=15, h=9, $fn=64);')
    x = d['xiao']
    out.append(f'  color("#26292e") translate([{x["x"]-8.9},{x["y"]-10.5},{TOP}]) cube([17.8,21,1.2]);')
    out.append(f'  color("#c9ccd1") translate([{x["x"]-4.5},{x["y"]-10.5-1.2},{TOP+1.2}]) cube([9,7.5,3.2]);')
    out.append(f'  color("#b0b3b8") translate([{x["x"]-6},{x["y"]-4},{TOP+1.2}]) cube([12,9,1.6]);')
    v = d['view']
    out.append(f'  color("#111214") translate([{v["x"]-7},{v["y"]-18},{TOP+5}]) cube([14,36,1.6]);')
    out.append(f'  color("#7f8f86") translate([{v["x"]-5.4},{v["y"]-11.9},{TOP+6.6}]) cube([10.8,24,0.2]);')
    for i, t in enumerate(['85%', 'BT1']):
        out.append(f'  color("#202622") translate([{v["x"]},{v["y"]-5+i*9},{TOP+6.85}]) mirror([0,1,0]) rotate(-90) linear_extrude(0.2) '
                   f'text("{t}", size=3, font="Liberation Sans:style=Bold", halign="center", valign="center");')
    p = d['pwr']
    out.append(f'  color("#d0d3d8") translate([{p["x"]-1},{p["y"]-4.5},{PCB_Z+0.3}]) cube([2,3,1]);')
    out.append('}')
    bb = [min(q[0] for q in pts), max(q[0] for q in pts)]
    return '\n'.join(out), bb

lt, lbb = half('left', 0)
rt0, rbb = half('right', 0)
dx = lbb[1] + GAP - rbb[0]
rt, _ = half('right', dx)
os.makedirs(f'{B}/render', exist_ok=True)
open(f'{B}/render/scene.scad', 'w').write('$fn=24;\n' + lt + '\n' + rt + '\n')
print('right dx', dx, 'span', lbb[0], rbb[1] + dx)
