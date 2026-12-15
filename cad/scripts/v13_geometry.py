"""Pure geometry shared by the native checks and drawing generator (mm)."""
import math

def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def scale(a,k):return [x*k for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return scale(a,1/norm(a))

def filleted_path(points,radius=8,step=.75):
    corners=[]
    for prev,p,nxt in zip(points,points[1:],points[2:]):
        u=unit(sub(p,prev));v=unit(sub(nxt,p));angle=math.acos(max(-1,min(1,dot(u,v))))
        trim=radius*math.tan(angle/2);entry=sub(p,scale(u,trim));leave=add(p,scale(v,trim))
        inward=unit(sub(v,scale(u,dot(u,v))));center=add(entry,scale(inward,radius))
        aa=scale(inward,-1)
        arc=[add(center,scale(add(scale(aa,math.cos(t)),scale(u,math.sin(t))),radius)) for t in [angle*i/max(1,math.ceil(radius*angle/step)) for i in range(max(1,math.ceil(radius*angle/step))+1)]]
        corners.append((entry,leave,arc,trim))
    trims=[0]+[c[3] for c in corners]+[0]
    for i,(a,b) in enumerate(zip(points,points[1:])):assert trims[i]+trims[i+1]<=math.dist(a,b)+1e-8,(i,trims,math.dist(a,b))
    result=[points[0]]
    for entry,leave,arc,trim in corners:
        begin=result[-1];n=max(1,math.ceil(math.dist(begin,entry)/step))
        result += [add(begin,scale(sub(entry,begin),i/n)) for i in range(1,n+1)]
        result += arc[1:]
    begin=result[-1];end=points[-1];n=max(1,math.ceil(math.dist(begin,end)/step))
    result += [add(begin,scale(sub(end,begin),i/n)) for i in range(1,n+1)]
    return result

def power_path(exit_z=135):
    return filleted_path([[88,40.9,exit_z],[79,40.9,exit_z],[79,22,exit_z],[120,-4.2,106.2],[132,7.8,106.2],[120,19.8,106.2],[111.1,19.8,106.2]])
