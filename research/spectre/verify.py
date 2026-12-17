"""Standalone certificate checker. --rebuild also checks panel provenance."""
from collections import Counter
import csv
from hashlib import sha256, shake_256
from itertools import combinations
from pathlib import Path
import sys

def slash(seed):
    # Row-major 24 by 24 board, least significant bit first in each byte.
    array = int.from_bytes(shake_256(str(seed).encode("ascii")).digest(72), "little")
    for r in range(20):
        for c in range(20):
            bits = [(array >> (24 * (r+y) + c+x)) & 1
                    for y in range(5) for x in range(5)]
            for _ in range(4):
                yield sum(b << i for i,b in enumerate(bits))
                bits = [1 - bits[(4-x)*5+y] for y in range(5) for x in range(5)]


def unique(words):
    seen = set()
    for w in words:
        for b in (0,) + tuple(1 << i for i in range(25)):
            old = len(seen)
            seen.add(w ^ b)
            if len(seen) == old:
                return False
    return True



PANEL = Path(__file__).with_name("panel.csv")
N = 34649
TOTAL = (-47704364, -8656556, -49020196, -59523079)
DOTS = {20986,20989,21044,21096,21160,21161,21162,21230,21236,21293,
        21295,21311,21480,21506,21508,21512,21514,32141,32146,32152,
        32153,32158,32159,32177,32187}

# Each row is an integer weight followed by a set of equal-view centres.
PROOF = [
    (18949, 19859, 21288, 32184),
    (18678, 19859, 32184),
    (14834, 19862, 21291),
    (2273, 20958, 21047),
    (24255, 20959, 21545),
    (5739, 20963, 21292),
    (1515, 20963, 21292, 32188),
    (24255, 20969, 21209, 21484),
    (5143, 20970, 21210),
    (18949, 20970, 21210, 21485),
    (15863, 20980, 21220),
    (13752, 20987, 21147, 21227, 21502),
    (11532, 20989, 21229, 21504),
    (13752, 21011, 32146),
    (3789, 21014, 32069, 32158),
    (17217, 21014, 32069, 32158, 32238),
    (13589, 21029, 21535),
    (6334, 21040, 21280),
    (7255, 21040, 21280, 32176),
    (24255, 21043, 32339),
    (5143, 21049, 21475),
    (5360, 21053, 21293),
    (4385, 21065, 21136),
    (15646, 21068, 21139),
    (8608, 21069, 21140),
    (6388, 21072, 21143),
    (7255, 21089, 21160),
    (14726, 21091, 21162),
    (21981, 21092, 21163),
    (15646, 21097, 21168),
    (13589, 21098, 21169),
    (19003, 21176, 21460, 32072, 32161),
    (5197, 21176, 21460, 32161),
    (11099, 21178, 32163),
    (6009, 21180, 21464),
    (3573, 21181, 21465),
    (37520, 21184, 21468),
    (3681, 21186, 21470),
    (5197, 21187, 21471),
    (649, 21207, 21482),
    (13968, 21211, 21486),
    (9637, 21213, 21488),
    (8608, 21218, 21298),
    (9637, 21225, 21500),
    (4168, 21227, 21502),
    (8662, 21239, 21514, 32135),
    (3627, 21278, 32174),
    (7146, 21279, 32175),
    (19220, 21285, 32181),
    (8662, 21286, 32182),
    (17325, 21306, 32202),
    (12127, 21307, 32203),
    (9691, 21312, 32208),
    (5955, 21459, 32071, 32160),
    (5035, 21460, 32072, 32161),
    (19761, 21467, 32257),
    (1407, 21547, 32337),
    (1191, 32075, 32164),
    (1191, 32165, 32325),
    (30644, 32166, 32326),
]


def check(test, label):
    if not test:
        raise ValueError(label)


def negative(a, b):
    """Exact test a + b sqrt(3) < 0."""
    if b >= 0:
        return a < 0 and a*a > 3*b*b
    return a <= 0 or a*a < 3*b*b


def inside(q, radius_num, radius_den, count=1):
    """q is 14 * count times a displacement in unnormalised tile units."""
    a,b,c,d = q
    t = (28*count*radius_num)**2 * 3
    for u,v in ((2*a+c,b), (2*d+b,c)):
        u *= radius_den
        v *= radius_den
        if not negative(u*u + 3*v*v - t, 2*u*v - t):
            return False
    return True


def centred(q):
    return tuple(N*a-b for a,b in zip(q,TOTAL))


def rebuild():
    from einstein_tiling import spectre as sp
    patch = sp.spectre_supertile("Delta",5)
    raw = []
    for _,_,v in sp.spectre_outlines(patch):
        q = tuple(map(sum,zip(*v)))
        edge = tuple(a-b for a,b in zip(v[1],v[0]))
        raw.append((q,edge))
    check(len(raw)==N and tuple(map(sum,zip(*(q for q,_ in raw))))==TOTAL,"origin")
    dirs = sorted({v for _,v in raw})
    check(len(dirs)==12,"orientation alphabet")
    edges = sp.spectre_edges(patch)
    for a,b in edges:
        if (b,a) not in edges:
            # Every straight edge is shorter than one normalized unit.
            check(not inside(centred(tuple(14*x for x in a)),14,1,N),"outer boundary")
    return {i:(q,dirs.index(v)) for i,(q,v) in enumerate(raw)
            if inside(centred(q),13,1,N)}


def verify_panel():
    digest = sha256(PANEL.read_text(encoding="ascii").encode("ascii")).hexdigest()
    check(digest == "18dad34ca25db932b8cf5678925348f6db41a678e7c99aee212cdabbfdd99818",
          "unexpected panel data")
    with PANEL.open(encoding="ascii") as file:
        data = csv.reader(file)
        next(data)
        panel = {i:(tuple(q),r) for i,*q,r in (map(int,row) for row in data)}
    check(len(panel)==677 and DOTS <= panel.keys(),"panel")
    if "--rebuild" in sys.argv:
        check(rebuild()==panel,"geometry regeneration")
        print("Delta level 5 matches the bundled panel.")
    shapes, cells = {}, {}
    for i,(p,_) in panel.items():
        if not inside(centred(p),501,50,N):
            continue
        row = []
        for j,(q,r) in panel.items():
            delta = tuple(a-b for a,b in zip(q,p))
            if inside(delta,5,2):
                row.append(((delta,r),j))
        shapes[i], cells[i] = zip(*sorted(row))
    check(len(set().union(*cells.values()))==606,"visible cells")
    hist = Counter(shapes.values())
    check((len(shapes),len(hist),sum(v==1 for v in hist.values()))==(400,273,169),"windows")
    check(sum(v*(v-1)//2 for v in hist.values())==154,"conflicts")
    # Each mark contributes at most 100000 to the weighted sum.
    usage = Counter()
    total = 0
    for weight,*group in PROOF:
        check(weight>0 and len(set(group))==len(group)>=2,"certificate group")
        check(len({shapes[i] for i in group})==1,"unequal geometries")
        for i in group:
            for j in cells[i]:
                usage[j] += weight
        total += weight*(2*len(group)-1)
    check(max(usage.values())<=100000 and total>2400000,"dual certificate")
    # Independent upper bound: all possible received words, including no error.
    seen = set()
    for i,row in cells.items():
        bits = sum((j in DOTS) << k for k,j in enumerate(row))
        for flip in [0]+[1 << j for j in range(len(row))]:
            observation = shapes[i],bits^flip
            check(observation not in seen,"collision after one flip")
            seen.add(observation)
    check(len(DOTS)==25,"upper bound")
    print(f"Spectre: 400 locations, 273 geometries, {len(seen)} distinct readings.")
    print(f"Lower bound {total}/100000, largest load {max(usage.values())}. Exact minimum 25.")


def verify_slashes():
    seed = 249
    words = list(slash(seed))
    check(len(words)==1600 and unique(words),"slash certificate")
    distance = min((x^y).bit_count() for x,y in combinations(words,2))
    check(distance==3,"minimum distance")
    print(f"Slash seed {seed}: 400 locations x 4 rotations, d={distance}, 41600 distinct readings.")
    if "--search" in sys.argv:
        check(next(s for s in range(seed+1) if unique(slash(s))) == seed,"seed search")
    values = [list(slash(i)) for i in range(256)]
    fixed = sum(unique(w[::4]) for w in values)
    rotated = sum(unique(w) for w in values)
    clean = sum(len(set(w[::4]))==400 for w in values)
    check((clean,fixed,rotated)==(256,133,1),"seed scan")
    print(f"Seeds 0..255: fixed clean {clean}, fixed one flip {fixed}, unknown rotation one flip {rotated}.")


if __name__=="__main__":
    verify_panel()
    verify_slashes()


