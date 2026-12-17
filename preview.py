"""Rebuild the static GitHub network preview with Python 3.10+."""
from collections import Counter
from html import escape
from math import hypot
from pathlib import Path
from random import Random
import json

ROOT = Path(__file__).resolve().parent
W, H = 1480, 990
BG = "#10121b"
PALETTE = {"公理": "#ffcc77", "概念": "#8fb8fb", "结论": "#c4a2ff",
           "工具": "#54dec6", "现实": "#ff957b", "构想": "#f2acd7"}
# Soft anchors keep related neighborhoods in familiar positions across edits.
ANCHORS = {
    "ktheory": (135, 180), "telescope": (235, 176),
    "classical": (420, 135), "sat": (490, 195),
    "f_metric": (140, 460), "deriv": (215, 390),
    "w_ode": (178, 300), "f_euclidean_distance": (310, 600),
    "f_inner_product": (526, 556), "matrix": (586, 338),
    "f_projection": (505, 643), "sig_fourier": (422, 721),
    "sig_wavelet": (730, 698), "sig_enso": (567, 745),
    "f_ordered_pair": (1140, 184), "f_relation": (1024, 245),
    "f_graph": (975, 355), "w_graph": (965, 425),
    "w_walk": (959, 570), "w_diffusion": (796, 479),
    "torus": (1255, 289), "use_camera": (1145, 462),
    "f_probability": (1150, 675), "f_expectation": (915, 680),
    "f_random_variable": (1223, 709), "case-客流统计": (1377, 671),
    "case-航空服务": (1180, 820), "use_stage": (786, 797),
    "f_extensionality": (1280, 135), "f_pairing": (1370, 215),
    "case-线上零售": (874, 495), "case-地质勘探": (738, 580),
    "case-钢材质检": (433, 434), "sig_mars": (773, 846),
    "f_vector_space": (510, 381), "f_finite_add": (1066, 792),
    "case-水果分选": (864, 349),
}
FEATURED = """sig_fourier sig_wavelet w_walk f_probability f_inner_product f_relation
f_metric matrix w_graph sig_enso case-地质勘探 case-线上零售 case-客流统计
f_graph f_expectation f_vector_space f_orthogonal w_ode case-生产排程 case-钢材质检
sig_mars use_hat f_pairing f_extensionality case-水果分选 case-铁路运营
f_random_variable f_weighted_inner w_diffusion sig_buoy use_archive use_camera
use_match ktheory schur kakeya case-航空服务 w_variance
f_linearity w_pgf w_binomial f_ordered_pair hd f_cauchy f_complement
case-饮料包装 case-体育科研 sig_audio dedekind w_poisson""".split()


def layout(ids, links):
    """Spring layout with finite-range repulsion and gently confined boundaries."""
    rng = Random(92)
    count = len(ids)
    index = {name: i for i, name in enumerate(ids)}
    pairs = [(index[a], index[b]) for a,b,_ in links]
    pin = {index[key]: p for key,p in ANCHORS.items() if key in index}
    coords = [pin.get(i, (rng.uniform(120,1360), rng.uniform(155,830)))
              for i in range(count)]
    for step in range(300):
        dx, dy = [0.0]*count, [0.0]*count
        for i,(x,y) in enumerate(coords):
            for j in range(i):
                u, v = coords[j]
                a, b = x-u, y-v
                dd = a*a + b*b
                if dd > 245**2:
                    continue
                d = max(0.1, dd**.5)
                k = 370 * (1-d/245)**2 / (d*d)
                k += max(0, 38-d)*0.2/d
                dx[i] += k*a
                dy[i] += k*b
                dx[j] -= k*a
                dy[j] -= k*b
        for i,j in pairs:
            a, b = coords[i][0]-coords[j][0], coords[i][1]-coords[j][1]
            k = .084*(1-52/max(.1,hypot(a,b)))
            dx[i] -= k*a
            dy[i] -= k*b
            dx[j] += k*a
            dy[j] += k*b
        for i,(x,y) in enumerate(coords):
            if i in pin:
                dx[i] += .126*(pin[i][0]-x)
                dy[i] += .126*(pin[i][1]-y)
            dx[i] += .22*(max(0,99-x)-max(0,x-1381))
            dy[i] += .22*(max(0,147-y)-max(0,y-842))
            k = min(1, (28-step*.09)/max(.1,hypot(dx[i],dy[i])))
            coords[i] = (x+dx[i]*k, y+dy[i]*k)
    # Fit the entire result, including any disconnected components.
    xmin, ymin = map(min, zip(*coords))
    xmax, ymax = map(max, zip(*coords))
    return {name:(round(64+(x-xmin)*1352/(xmax-xmin)),
                  round(122+(y-ymin)*747/(ymax-ymin)))
            for name,(x,y) in zip(ids,coords)}


def place_labels(nodes, pos, radius, links):
    """Reject label–node and label–label collisions, minimize covered line length."""
    reserved = []
    samples = []
    for a,b,_ in links:
        x,y = pos[a]
        u,v = pos[b]
        n = max(2,round(hypot(x-u,y-v)/6))
        samples.extend((x+(u-x)*i/n,y+(v-y)*i/n) for i in range(1,n))
    for name in FEATURED:
        if name not in nodes:
            continue
        s = nodes[name]["name"]
        weight = FEATURED.index(name) < 9
        size = 24 if weight else 21
        w = sum(1 if ord(c)>127 else .62 for c in s)*size + 8
        x,y = pos[name]
        gap = radius[name]+10
        options = []
        for vx,vy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
            cx = round(x+vx*(w/2+gap-6*abs(vy)))
            cy = round(y+vy*(size/2+gap-5*abs(vx)))
            l,t,r,b = cx-w/2,cy-size/2-3,cx+w/2,cy+size/2+3
            if l<22 or r>W-22 or t<99 or b>897:
                continue
            if any(l<e+4 and r>a-4 and t<f+6 and b>d-6 for a,d,e,f in reserved):
                continue
            if any(l-radius[j]-4<u<r+radius[j]+4 and t-radius[j]-4<v<b+radius[j]+4
                   for j,(u,v) in pos.items() if j!=name):
                continue
            score = sum(l<u<r and t<v<b for u,v in samples)
            options.append((score+abs(vy)+2*abs(vx*vy), cx,cy,(l,t,r,b)))
        if options:
            _,cx,cy,box = min(options)
            reserved.append(box)
            yield name,cx,cy,size,weight


def render(g):
    nodes = {n["id"]:n for n in g["nodes"]}
    joints, links = {}, []
    for i,e in enumerate(g["edges"]):
        target = e["to"]
        if len(e["from"])>1:
            joint = f"joint-{i}"
            joints[joint] = e
            links.append((joint,target,e["kind"]))
            target = joint
        links.extend((src,target,e["kind"]) for src in e["from"])
    pos = layout([*nodes,*joints],links)
    deg = Counter(key for u,v,_ in links for key in (u,v))
    radius = {k: min(14,6+deg[k]) if k in nodes else 7 for k in pos}
    labels = list(place_labels(nodes,pos,radius,links))
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        '<title id="title">定理待业局 · 数学关系网</title>',
        '<desc id="desc">全部关系的无向概览。菱形汇合多个前提，虚线表示构想或条件不符。精确方向见交互图。</desc>',
        '<defs><radialGradient id="sky"><stop stop-color="#1b2030"/><stop offset="1" stop-color="#0f111a"/></radialGradient></defs>',
        f'<rect width="{W}" height="{H}" rx="20" fill="url(#sky)"/>',
        '<g font-family="Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif">',
        '<text x="41" y="62" fill="#f2f3fb" font-weight="bold" font-size="32">数学关系网</text>',
        f'<text x="1436" y="59" font-size="22" fill="#b3bdcf" text-anchor="end">{len(nodes)} 个节点　 {len(g["edges"])} 条关系　 {len(joints)} 处联合输入</text>',
        '<path d="M42 910H1438" stroke="#323747"/>',
    ]
    for a,b,kind in links:
        x,y = pos[a]
        u,v = pos[b]
        style = {"实际采用":'#67c9b5','应用研究':'#468e8b','推导':'#8579ae',
                 '构想':'#d28cb8','条件不符':'#ff7d6e'}.get(kind,'#606c86')
        dash = {'构想':' stroke-dasharray="7 7"', '条件不符':' stroke-dasharray="2 7"'}.get(kind,'')
        out.append(f'<path d="M{x} {y}L{u} {v}" stroke="{style}" stroke-width="2" stroke-opacity=".75"{dash}/>')
    for name,e in joints.items():
        x,y = pos[name]
        info = ' + '.join(nodes[n]["name"] for n in e["from"]) + ' → ' + nodes[e["to"]]["name"]
        out.append(f'<path id="{name}" d="M{x} {y-7}l7 7-7 7-7-7Z" fill="#202433" stroke="#d0dae8" stroke-width="2"><title>{escape(info)}</title></path>')
    for name,n in nodes.items():
        x,y = pos[name]
        r = radius[name]
        c = PALETTE[n["kind"]]
        fill = BG if n["kind"]=="构想" else c
        out.append(f'<g id="node-{escape(name)}"><title>{escape(n["name"])}</title>')
        if deg[name]>=4:
            out.append(f'<circle cx="{x}" cy="{y}" r="{r+7}" fill="{c}" opacity=".12"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="{r+2}" fill="{BG}"/><circle cx="{x}" cy="{y}" r="{r-1}" stroke="{c}" stroke-width="2" fill="{fill}"/></g>')
    for name,x,y,size,heavy in labels:
        weight = "bold" if heavy else "normal"
        c = '#f1f4ff' if heavy else PALETTE[nodes[name]["kind"]]
        out.append(f'<text text-anchor="middle" x="{x}" y="{y+round(.35*size)}" font-size="{size}" font-weight="{weight}" fill="{c}" stroke="{BG}" stroke-width="6" stroke-linejoin="round" paint-order="stroke">{escape(nodes[name]["name"])}</text>')
    for i,(kind,c) in enumerate(PALETTE.items()):
        x = 54+133*i
        fill = BG if kind=="构想" else c
        out.append(f'<circle cx="{x}" cy="949" r="7" stroke-width="2" stroke="{c}" fill="{fill}"/><text x="{x+19}" y="957" fill="#e2e6eb" font-size="22">{kind}</text>')
    out += [
        '<path d="M880 941l8 8-8 8-8-8Z" fill="none" stroke="#d0dae8" stroke-width="2"/>',
        '<text x="902" y="957" fill="#e2e6eb" font-size="22">联合输入</text>',
        '<path d="M1072 949h43" stroke="#d28cb8" stroke-width="3" stroke-dasharray="7 6"/>',
        '<text x="1123" y="957" fill="#e2e6eb" font-size="22">待验证</text>',
        '<path d="M1256 949h43" stroke="#ff7d6e" stroke-width="3" stroke-dasharray="2 6"/>',
        '<text x="1312" y="957" fill="#e2e6eb" font-size="22">条件不符</text>',
        '</g></svg>',
    ]
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    graph = json.loads((ROOT/"data/network.json").read_text(encoding="utf-8"))
    preview = render(graph)
    (ROOT/"graph.svg").write_text(preview, encoding="utf-8", newline="\n")
