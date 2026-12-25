# Estatua de la Libertad, paso 1: del escaneo a la figura en metros. Paso 2: libertad.py
# Escaneo: 'Bronze replica Statue of Liberty', de jerryfisher, CC BY 4.0. https://sketchfab.com/models/8200b4562e494d0b8aed7e316303e0b8
# Parte de escaneo.blend: el .gltf del escaneo importado, unido en una malla y con vertices soldados.
# Del escaneo a la figura en metros: corta la base, saca los rayos quebrados, escala y simplifica.
import bpy,bmesh,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath='escaneo.blend'); sc=bpy.context.scene
o=[x for x in sc.objects if x.type=='MESH'][0]; me=o.data
HEEL,TOP=-2.50,7.6866; S=46.05/(TOP-HEEL); CX,CY=.01,.18
bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,HEEL),plane_no=(0,0,1),clear_inner=True)
def fuera(c):
    x,y,z=c
    if z<4.72 or z>5.45 or x<-.64: return False
    a=(x-.025)/.455; b=(y+.24)/.52
    return a*a+b*b>1
bmesh.ops.delete(bm,geom=[v for v in bm.verts if fuera(v.co)],context='VERTS')
# quedarse solo con la pieza grande
bm.verts.ensure_lookup_table(); seen=set(); best=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); comp=[]
    while st:
        a=st.pop(); comp.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    if len(comp)>len(best): best=comp
keep=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS')
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>HEEL+.05],sides=400)
for v in bm.verts: v.co=((v.co.x-CX)*S,(v.co.y-CY)*S,(v.co.z-HEEL)*S)
bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); print('escala',S,'tri',len(me.polygons))
base=me.copy()
for nombre,meta in(('fina',260000),('mapa',int(sys.argv[1]) if len(sys.argv)>1 else 24000)):
    o.data=base.copy(); o.modifiers.clear(); d=o.modifiers.new('d','DECIMATE'); d.ratio=meta/len(base.polygons)
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    n=len(m2.vertices); v=np.empty(n*3); m2.vertices.foreach_get('co',v); f=np.array([p.vertices[:] for p in m2.polygons if len(p.vertices)==3])
    np.savez(f'figura-{nombre}.npz',v=v.reshape(-1,3),f=f); print(nombre,len(f),v.reshape(-1,3).min(0),v.reshape(-1,3).max(0))
