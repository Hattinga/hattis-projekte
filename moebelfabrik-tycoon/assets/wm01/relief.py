from shapely import Point,STRtree
from functools import lru_cache
from math import *
from districts import paved,raw
def grade(y):return .028*y
def terrain(river,drive):
    idx=STRtree(paved)
    pads=[p.centroid.y for p in paved]
    @lru_cache(None)
    def height(x,y):
        z=grade(y)
        if -390<x<397 and -230<y<280:
            p=Point(x,y)
            i=idx.nearest(p)
            dist=paved[i].distance(p)
            if dist<26:
                # A level foundation meets the street grade across its forecourt.
                span=24 if i<8 else 10
                z+=(grade(pads[i])-z)*max(0,1-dist/span)
        r=max(0,abs(x)-393, (y-274)*(.09+min(1,abs(x-64)/405)**3),-y-282)
        z+=r**1.19*.29*(1+.29*sin(x/21+y/36)+.18*cos(y/14-x/36)+.2*sin(x/43))
        if y<-219:
            dist=river.distance(Point(x,y))
            blend=max(0,min(1,(dist-10)/60))
            z=grade(-245)+(z-grade(-245))*blend*blend*(3-2*blend)
            z-=min(1,(-y-219)/11)*1.8+max(0,min(1,(10-dist)/4))*1.65
        if z>65:z=65+108*tanh((z-65)/131)
        if y>280:
            t=min(1,(y-280)/62,max(0,(x+362)/106),max(0,(438-x)/106))
            z+=(10-z)*t*t*(3-2*t)
        return z
    return height
