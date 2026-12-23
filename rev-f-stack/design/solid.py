import math
from pathlib import Path
from itertools import combinations
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

AX = (1,0,0)
AY = (0,1,0)
AZ = (0,0,1)

def block(x0,y0,z0,x1,y1,z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),x1-x0,y1-y0,z1-z0).Shape()

def tube(r,z1,z2,x=0,y=0,axis=AZ):
    start = (x,y,z1) if axis==AZ else (z1,y,x) if axis==AX else (x,z1,y)
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*start),gp_Dir(*axis)),r,z2-z1).Shape()

def diff(a,*tools):
    for b in tools:
        a=BRepAlgoAPI_Cut(a,b).Shape()
    return a

def union(a,*tools):
    for b in tools:
        op=BRepAlgoAPI_Fuse(a,b)
        op.SimplifyResult()
        a=op.Shape()
    return a

def ann(ro,ri,z1,z2,x=0,y=0):
    return diff(tube(ro,z1,z2,x,y),tube(ri,z1-1,z2+1,x,y))

def points(n,r,start=0):
    for i in range(n):
        phi=math.radians(start+i*360/n)
        yield r*math.cos(phi),r*math.sin(phi)

def pack(items):
    p=TopoDS_Compound()
    b=BRep_Builder()
    b.MakeCompound(p)
    for item in items:
        b.Add(p,item)
    return p

def volume(part):
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(part,props)
    return props.Mass()

def verify(s,n):
    if not BRepCheck_Analyzer(s).IsValid():
        raise RuntimeError('invalid B-rep')
    e=TopExp_Explorer(s,TopAbs_SOLID)
    count=0
    while e.More():
        count+=1
        e.Next()
    if count!=n or volume(s)<=0:
        raise RuntimeError(f'unexpected solid count {count} or empty geometry')

def step(s,name,n):
    f=str(name)+'.step'
    writer=STEPControl_Writer()
    assert writer.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
    assert writer.Write(f)==IFSelect_RetDone
    reader=STEPControl_Reader()
    assert reader.ReadFile(f)==IFSelect_RetDone
    reader.TransferRoots()
    recovered=reader.OneShape()
    verify(recovered,n)
    assert abs(volume(s)-volume(recovered))<0.01

import numpy as np
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
def mesh(s):
    BRepMesh_IncrementalMesh(s,.07,False,.11,True)
    e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        face=TopoDS.Face(e.Current())
        loc=TopLoc_Location()
        m=BRep_Tool.Triangulation_s(face,loc)
        nodes=np.array([m.Node(i+1).Transformed(loc.Transformation()).Coord() for i in range(m.NbNodes())])
        tri=np.array([m.Triangle(i+1).Get() for i in range(m.NbTriangles())])-1
        if face.Orientation()==TopAbs_REVERSED:
            tri=tri[:,::-1]
        yield nodes[tri]
        e.Next()
