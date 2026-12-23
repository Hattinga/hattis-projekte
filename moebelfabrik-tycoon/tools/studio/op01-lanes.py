"""Print both lanes of the OP-01 village traffic loop as x,y in centimetres (Blender world frame).
The loop runs along roads 8, 1, 4 and 0. Heights are added in Studio by raycast."""
import json, math
from pathlib import Path
root = Path(__file__).resolve().parents[2]
roads = json.loads((root / "assets/wm01/network.json").read_text())["roads"]
OFFSET, TRIM, STEP = 1.65, 7.5, 4.0

def resample(points, step):
    out, carry = [points[0]], 0
    for a, b in zip(points, points[1:]):
        d = math.dist(a, b)
        while d and carry + d >= step:
            t = (step - carry) / d
            a = (a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t)
            out.append(a); d = math.dist(a, b); carry = 0
        carry += d
    return out

def cut(road, start, end):
    line = resample([tuple(p) for p in roads[road]], .5)
    i, j = (min(range(len(line)), key=lambda k: math.dist(line[k], q)) for q in (start, end))
    return line[i:j+1] if i < j else line[j:i+1][::-1]

J = [roads[8][-1], roads[8][0], roads[4][-1], roads[4][0]]  # south-east, north-east, north-west, south-west
legs = [cut(8, J[0], J[1]), cut(1, J[1], J[2]), cut(4, J[2], J[3]), cut(0, J[3], J[0])]

def lane(legs):
    sides = []
    for leg in legs:
        n = round(TRIM / .5); part = []
        for k in range(n, len(leg) - n):
            a, b = leg[max(0, k-2)], leg[min(len(leg)-1, k+2)]
            l = math.dist(a, b)
            part.append((leg[k][0] + (b[1]-a[1])/l*OFFSET, leg[k][1] - (b[0]-a[0])/l*OFFSET))
        sides.append(part)
    out = []
    for i, part in enumerate(sides):
        out += part
        nxt = sides[(i+1) % len(sides)]
        p, q = part[-1], nxt[0]
        u = (p[0]-part[-5][0], p[1]-part[-5][1]); v = (nxt[4][0]-q[0], nxt[4][1]-q[1])
        det = u[0]*v[1] - u[1]*v[0]
        t = ((q[0]-p[0])*v[1] - (q[1]-p[1])*v[0]) / det
        c = (p[0]+u[0]*t, p[1]+u[1]*t)
        out += [tuple((1-s)**2*p[m] + 2*s*(1-s)*c[m] + s*s*q[m] for m in (0, 1)) for s in (k/16 for k in range(1, 16))]
    even = resample(out + [out[0]], .5)
    count = round(len(even) * .5 / STEP)
    return [even[round(k*len(even)/count) % len(even)] for k in range(count)]

def lanes():
    return [lane(legs), lane([leg[::-1] for leg in legs[::-1]])]

if __name__ == "__main__":
    print("|".join(";".join(f"{x*100:.0f},{y*100:.0f}" for x, y in l) for l in lanes()))
