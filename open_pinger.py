# SPDX-License-Identifier: CERN-OHL-S-2.0
# Open Pinger 0.1.0-alpha. Copyright 2026 Pingcoin.
# Source location: https://github.com/Pingcoin/open-pinger
"""Open Pinger 0.1.0-alpha: flat, and plucked by the thumb. Millimetres. Run with: python open_pinger.py
Print lying on its side, as exported. Needs numpy, scipy, shapely, trimesh and manifold3d."""
import numpy as np, trimesh as tm, manifold3d as m
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
from shapely.validation import explain_validity
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from pathlib import Path
import json
M=m.Manifold
# Print X is down in use, Y points to the coin, Z is build height. The export is mirrored,
# so that the thumb tab ends up on the left of the tool, for a right hand. LEFT_HANDED
# leaves it unmirrored, with the tab on the right.
LEFT_HANDED=False
DEPTH=16
# Jaws. The web bends when the grips are squeezed. It stands in a pocket in the lower rail,
# so it is long enough to bend although the rails are close together.
PIVOT,WEB=58.0,2.4
POCKET=8.6
GAP,LOW,PIN=.45,.36,117
MAX_OPEN=7.05
# Each pad touches the coin on two small ridges, LOW_ARM or UP_ARM to either side of the
# centre. They hold it level when the tap comes, and are not opposite each other, so they
# are less likely to fuse in the print.
LOW_ARM,UP_ARM,RIDGE,GROOVE=2.5,1.5,.4,.35
LOW_PTS,UP_PTS=(PIN-LOW_ARM,PIN+LOW_ARM),(PIN-UP_ARM,PIN+UP_ARM)
# Striker leaf: its root, end, height, thickness, and width at the root and end.
ROOT,END,X0=65.0,79.0,4.2
LEAF=1.25
ROOT_WIDTH,TIP_WIDTH=16.0,12.0
C=(ROOT+END)/2
# The tab's thumb end stands out from the side by TAB_OUT. The rail stops it at STOP_DEG.
TAB_FROM,TAB_TO,TAB_OUT=81.0,88.0,3.0
STOP_DEG=7.5
def curve(*pts):
    out=[]
    for p in pts:
        if len(p)==2: out.append(p)
        else:
            a,b,c,d=map(np.array,[out[-1],p[:2],p[2:4],p[4:]])
            out.extend([tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in np.arange(1,25)/24])
    return out
def smooth(s,r): return s.buffer(-r,quad_segs=10).buffer(2*r,quad_segs=12).buffer(-r,quad_segs=12)
def solid(s,h=DEPTH,z=0):
    s=orient(s.simplify(.009))
    return m.CrossSection([np.array(r.coords[:-1]) for r in [s.exterior,*s.interiors]]).extrude(h).translate((0,0,z))
def ease(v):
    u=np.clip(v,0,1); return u*u*(3-2*u)
def rolled(profile,stations,keep):
    """Extrude an outline with rounded long edges. The radius follows the stations along
    the tool, times keep(x,y). The bed side leans at most 42 degrees, so it needs no support."""
    xy=np.array(orient(profile.simplify(.013).segmentize(2.3)).exterior.coords[:-1])
    e=np.roll(xy,-1,axis=0)-xy
    nn=e[:,::-1]*[-1,1]/np.linalg.norm(e,axis=1)[:,None]
    avg=(nn+np.roll(nn,1,axis=0))/2
    delta=avg/(avg*avg).sum(axis=1)[:,None]
    x,y=xy.T
    radius=PchipInterpolator(*zip(*stations))(y)*keep(x,y)
    layers=[(4.8*t,.71*(1-t)**1.67) for t in np.linspace(0,1,6)]+[(DEPTH-5.6+5.6*np.sin(a),1-np.cos(a)) for a in np.linspace(0,np.pi/2,10)]
    rings=[np.c_[xy+delta*(radius*r)[:,None],np.full(len(xy),z)] for z,r in layers]
    n=len(xy);j=np.arange(n);k=(j+1)%n;tri=[]
    for q in range(len(layers)-1):
        a,b=q*n+j,q*n+k
        tri+=[np.c_[a,b,b+n],np.c_[a,b+n,a+n]]
    for q in (0,len(rings)-1):
        p=rings[q][:,:2]
        if not Polygon(p).is_valid: raise ValueError(explain_validity(Polygon(p)))
        f=m.triangulate([p])+q*n
        tri.append(f if q else f[:,::-1])
    g=M(m.Mesh(np.array(np.vstack(rings),dtype='f'),np.array(np.vstack(tri),dtype=np.uint32)))
    assert g.status()==m.Error.NoError
    return g
def flare(x1,x2,y,w,r):
    h=w/2
    return Polygon(curve((x1,y-h-r),(x1,y-h-.45*r,x1+.45*r,y-h,x1+r,y-h),
     (x2-r,y-h),(x2-.45*r,y-h,x2,y-h-.45*r,x2,y-h-r),
     (x2,y+h+r),(x2,y+h+.45*r,x2-.45*r,y+h,x2-r,y+h),
     (x1+r,y+h),(x1+.45*r,y+h,x1,y+h+.45*r,x1,y+h+r)))

# The striker's edge meets the rim of any coin first, from 51 to 16 mm. NEAR and FAR are
# the swings, in radians, that bring it to those two rims from rest.
NEAR,FAR=.036,.042
def swing(y): return NEAR+(FAR-NEAR)*(y-91.5)/17.5
def depth(y): return LOW+swing(y)*(y-C)
def ridge(y): return depth(y)+1.6
def swing_shape(p,t):
    """Pose a striker outline at leaf angle t in radians, positive when pushed down."""
    b=END-ROOT; dx=b*t/2*np.sinc(t/2/np.pi)**2; dy=b*np.sinc(t/np.pi)-b
    return affinity.translate(affinity.rotate(p,-t,origin=(X0,END),use_radians=True),dx,dy)
# The striker: a block on the end of the leaf that carries the tab, then a beam to the rim.
TAB_TOP,TAB_LOW=2.0,6.9
block=smooth(Polygon([(TAB_TOP,END-.6),(TAB_TOP,TAB_TO),(TAB_LOW,TAB_TO),(TAB_LOW,END-.6)]),.5)
beam=smooth(Polygon(curve((ridge(86),86),(ridge(111.7),111.7),(5.25,111.7),(5.4,110.5),(6.1,97),(TAB_LOW,86),(ridge(86),86))),.5)
leaf=affinity.affine_transform(flare(ROOT-1,END+1,0,LEAF,1.5),[0,1,1,0,X0,0])
taper=M.hull_points(np.array([(x,y,z) for x in (-5,20) for y,z in [(60,-1),(60,ROOT_WIDTH),(ROOT+1,ROOT_WIDTH),(END-1,TIP_WIDTH),(END+3,TIP_WIDTH),(END+3,-1)]]))
spring=solid(leaf)^taper
# The tab tapers outwards. Its upper face slopes, so the thumb can ride off it.
def ring(p,z): return [(x,y,z) for x,y in p]
tab=M.hull_points(np.array(ring([(TAB_TOP+.3,TAB_FROM),(TAB_TOP+.3,TAB_TO-.3),(TAB_LOW-.3,TAB_TO-.3),(TAB_LOW-.3,TAB_FROM)],DEPTH-1)
    +ring([(TAB_TOP+1.0,TAB_FROM+.5),(TAB_TOP+1.0,TAB_TO-.8),(TAB_LOW-.6,TAB_TO-.8),(TAB_LOW-.6,TAB_FROM+.5)],DEPTH+TAB_OUT-.9)
    +ring([(TAB_TOP+1.9,TAB_FROM+1.3),(TAB_TOP+1.9,TAB_TO-1.6),(TAB_LOW-1.3,TAB_TO-1.6),(TAB_LOW-1.3,TAB_FROM+1.3)],DEPTH+TAB_OUT)))
edge=M.hull_points(np.array([(x,y,z) for y in [90.2,111.25] for x,z in
 [(ridge(y)+.65,3.2),(ridge(y),4.6),(depth(y),7.6),(depth(y),8.4),(ridge(y)+.5,8.8)]]))
striker=solid(block)+solid(beam,8.8)+edge+tab

# Lower rail: grip, pocket for the web, root block for the leaf, and a solid floor under
# the striker. Nothing hangs below it.
BOTTOM=16.0
def floor(y): return np.interp(y,[79,84,90,112],[9.0,9.5,10.0,11.6])
lower=Polygon(curve((5.34,25),(5.34,10,5.64,0,9.1,0),(12.6,0,13.4,12.4,13.7,25.6),(14.0,37,BOTTOM,46,BOTTOM,58),
    (BOTTOM,109),(BOTTOM,117.5,14.0,120.4,10.2,120.4),(6.3,120.4,4.7,119.65,4.7,117.2),(4.7,114.4,5.7,113.2,8.25,113.2),
    (floor(112),112.6),(floor(90),90),(floor(84),84),(floor(79),79),(9.0,69),(9.0,66.6,7.6,ROOT,6.4,ROOT),(1.6,ROOT),(1.6,61.9),
    (POCKET,61.9),(POCKET,54.1),(5.3,54.1),(5.3,42,5.34,34,5.34,25)))
lower=smooth(lower,.8)
# The tab lands on this seat, right under the thumb.
STOP_POSE=np.radians(STOP_DEG)
seat=swing_shape(block,STOP_POSE)
pad=Polygon([(12.5,TAB_FROM-.5),(12.5,TAB_TO-1.2),(7.0,TAB_TO-1.2),(7.0,TAB_FROM-.5)]).difference(seat.union(affinity.translate(seat,-6,0)))
pad=pad.buffer(-.3).buffer(.3)
spine=rolled(lower,[(0,.58),(1.8,1.38),(4,2.33),(10,3.0),(28,3.0),(40,2.7),(50,1.5),(66,1.2),(108,1.4),(121,1.8)],
    lambda x,y: 1-ease((y-46)/6)*(1-ease((x-12.6)/2)))
web=flare(-6.6,POCKET+.6,PIVOT,WEB,2.2)
# Upper rail. The palm presses it towards the fingers. It stays clear of the thickest coin.
TOP=-11.6
upper=Polygon(curve((-6.0,14),(-6.0,30),(-5.7,60),(-5.9,74,-6.6,80,-6.6,90),(-6.6,102,-4.7,108,-4.7,116.3),(-4.7,121.0,-7.6,121.4,-9.4,117.4),
    (-11.0,113.5,TOP,104,TOP,88),(-11.6,70,-11.2,60,-11.2,40),(-11.2,24,-11.1,16,-10.6,11.5),(-10.0,7.2,-6.0,8.0,-6.0,14)))
upper=smooth(upper,1.5)
crown=rolled(upper,[(7,.7),(10,1.4),(18,2.2),(40,2.2),(58,2.1),(98,2.1),(110,1.9),(117,1.4),(121,.9)],
    lambda x,y: (1-ease((x+8.9)/2)*ease((8-abs(y-PIVOT))/4))*(1-ease((x+8.2)/2.4)*ease((y-110)/4)))
# Side-grown, truncated contacts. Their first layer is inside the parent wall.
def tip(sign,end,y,arm,d):
    base=4.9; out=arm+RIDGE
    g=M.hull_points(np.array([(x*sign,y+i*a,DEPTH/2+j*b) for x,a,b in
        [(base+1.1,out-.3,7.48),(base,out+.05,6.1),(end,out,d/2)] for i in [-1,1] for j in [-1,1]]))
    a,b=sorted([(end-1)*sign,(end+GROOVE)*sign]); w=arm-RIDGE
    return g-M.cube((b-a,2*w,40)).translate((a,y-w,-10))
frame=spine+solid(pad)+tip(1,LOW,PIN,LOW_ARM,1.8)
jaw=solid(web)
top=crown+tip(-1,GAP-LOW,PIN,UP_ARM,1.8)
part=frame+jaw+top+spring+striker
def mesh(p):
    a=p.to_mesh()
    return tm.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False)
def export(part,stl,report):
    assert part.status()==m.Error.NoError
    mesh(part).export(stl)
    a=tm.load(stl)
    n=a.face_normals[:,2]
    down=(n<-.0001)&(a.triangles_center[:,2]>.001)
    edges=np.bincount(a.edges_unique_inverse.ravel())
    stats=dict(triangles=len(a.faces),connected_components=len(a.split(only_watertight=False)),watertight=a.is_watertight,consistent_winding=a.is_winding_consistent,positive_volume=a.is_volume,non_two_incident_edges=int(sum(edges!=2)),degenerate_faces=int(sum(a.area_faces<1.e-9)),bounds_mm=a.bounds.round(3).tolist(),extents_mm=a.extents.round(3).tolist(),solid_volume_cm3=round(a.volume/1000,2),max_downward_slope_from_vertical_deg=round(float(np.degrees(np.arcsin(-n[down])).max()),2),over_45_deg_mm2=float(a.area_faces[down&(n<-.707107)].sum()))
    print(stats)
    Path(report).write_text(json.dumps(stats,indent=2))
    assert stats['connected_components']==1 and a.is_volume and not stats['non_two_incident_edges'] and not stats['degenerate_faces']

if __name__=='__main__':
    export(part if LEFT_HANDED else part.mirror((1,0,0)),'open-pinger-0.1.0-alpha.stl','mesh-check.json')
