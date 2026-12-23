"""Emit WM-01 test routes in metres. Pass Market or Dealer as argument."""
import json
import math
import sys
from pathlib import Path

network = json.loads((Path(__file__).resolve().parents[2] / "assets/wm01/network.json").read_text())


def section(index, start, end):
    road = network["roads"][index]
    distance = 0
    chosen = []
    for j, point in enumerate(road):
        if j:
            distance += math.dist(point, road[j-1])
        if min(start, end)-.01 <= distance <= max(start, end)+.01:
            chosen.append(point)
    return chosen if start < end else chosen[::-1]


def route(i, dealer):
    name, x, y, angle = network["lots"][i]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    yard = [(-19.5,-26), (-18,-31), (-13,-32.5), (17,-32.5), (23,-36)]
    points = [[x+c*u-s*v, y+s*u+c*v] for u,v in yard]
    points.extend(network["gates"][name])
    # Arc lengths at the driveway and spine junctions on this network revision.
    if i < 3:
        points.extend(section(1, [139.498,384.309,512.95][i], 650 if dealer else 0))
        spine = 536.535 if dealer else 20
    else:
        for leg in [[(2,61.656,82.766),(3,0,93)], [(2,260.307,221.224),(5,0,50)], [(9,37.907,139)]][i-3]:
            points.extend(section(*leg))
        spine = [95.27,201.655,435.378][i-3]
    points.extend(section(0, spine, 598.435 if dealer else 0))
    points.extend([[308,51.87],[308,111],[308,130],[315,143],[315,156]] if dealer else
                  [[-275,-55],[-290,-55],[-310,-55],[-321,-72],[-335,-72]])
    return [name, [[round(u,2),round(v,2)] for u,v in points]]


if __name__ == "__main__":
    if sys.argv[1:] not in (["Market"], ["Dealer"]):
        raise SystemExit("Expected Market or Dealer")
    print(json.dumps([route(i,sys.argv[1]=="Dealer") for i in range(6)]))
