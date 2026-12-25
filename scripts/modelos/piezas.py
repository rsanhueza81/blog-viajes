# Piezas comunes para modelar con Blender (pip install bpy). Metros; x a lo largo del frente, y hacia el fondo, z arriba.
import bpy,math,sys,time
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
G={}
def add(m,vs,fs):
    V,F=G.setdefault(m,([],[])); o=len(V); V.extend(tuple(v) for v in vs); F.extend(tuple(i+o for i in f) for f in fs)
def caja(m,x0,x1,y0,y1,z0,z1):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1))
    add(m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def talud(m,cx,cy,a0,b0,z0,a1,b1,z1):     # bloque que se angosta: medio largo a, medio ancho b
    add(m,[(cx+s*a,cy+t*b,z) for a,b,z in((a0,b0,z0),(a1,b1,z1)) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def relleno(anillos):                      # triangula un poligono con hoyos
    return [t for t in tessellate_polygon([[Vector((x,y,0)) for x,y in a] for a in anillos])]
def placa(m,anillos,z,hacia=lambda x,y,z:(x,y,z)):
    P=[p for a in anillos for p in a]; add(m,[hacia(x,y,z) for x,y in P],relleno(anillos))
def prisma(m,anillo,z0,z1,hacia=lambda x,y,z:(x,y,z),tapas=(True,True)):
    n=len(anillo); add(m,[hacia(x,y,z) for z in(z0,z1) for x,y in anillo],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    if tapas[0]: placa(m,[anillo],z0,hacia)
    if tapas[1]: placa(m,[anillo],z1,hacia)
def vara(m,p,q,r,n=3):                     # barra sin tapas
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.cross(Vector((0,0,1))); u=(u if u.length>1e-3 else Vector((1,0,0))).normalized(); w=d.cross(u)
    add(m,[c+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*r for c in(p,q) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def tubo(m,P,r,n=4):
    V=[]
    for i,p in enumerate(P):
        d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized(); u=d.cross(Vector((0,0,1))).normalized(); w=d.cross(u); V+=[Vector(p)+(u*math.cos(2*math.pi*(k+.5)/n)+w*math.sin(2*math.pi*(k+.5)/n))*r for k in range(n)]
    add(m,V,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(P)-1) for k in range(n)])
def exportar(archivo):
    t=0
    for k,(V,F) in G.items():
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(bpy.data.materials.new(k)); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); n=sum(len(f)-2 for f in F); t+=n; print(' ',k,n)
    print('triangulos',t); bpy.ops.export_scene.gltf(filepath=archivo,export_yup=False,export_normals=False,export_texcoords=False,export_apply=True)
def imagen(colores,camara,mira,lente,ancho,alto,muestras,archivo,sol=(.6,.5,-.62),fondo=()):
    """Imagen de prueba. colores: {pieza: (rgb, rugosidad, brillo propio)}"""
    sc=bpy.context.scene
    def mat(n,c,r=.8,e=0,ruido=.18):
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
        if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
        elif ruido:
            g=t.nodes.new('ShaderNodeNewGeometry'); q=t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=.5; q.inputs['Detail'].default_value=8; a=t.nodes.new('ShaderNodeValToRGB'); a.color_ramp.elements[0].position=.3; a.color_ramp.elements[1].position=.7; a.color_ramp.elements[0].color=(*[x*(1-ruido) for x in c],1); a.color_ramp.elements[1].color=(*[min(1,x*(1+ruido)) for x in c],1); t.links.new(g.outputs['Position'],q.inputs['Vector']); t.links.new(q.outputs[0],a.inputs[0]); t.links.new(a.outputs[0],b.inputs['Base Color'])
        return m
    for k,(V,F) in list(G.items())+list(fondo):
        me=bpy.data.meshes.new(k); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(mat(k,*colores.get(k,((.4,.4,.4),.9)))); o=bpy.data.objects.new(k,me); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nn,ll=w.node_tree.nodes,w.node_tree.links; tc=nn.new('ShaderNodeTexCoord'); se=nn.new('ShaderNodeSeparateXYZ'); ll.new(tc.outputs['Generated'],se.inputs[0]); r1=nn.new('ShaderNodeValToRGB'); ll.new(se.outputs[2],r1.inputs[0]); e=r1.color_ramp.elements; e[0].color=(.72,.80,.88,1); e[1].position=.6; e[1].color=(.16,.33,.62,1); ll.new(r1.outputs[0],nn['Background'].inputs[0]); nn['Background'].inputs[1].default_value=.8
    s=bpy.data.lights.new('s','SUN'); s.energy=4; s.angle=.01; s.color=(1,.93,.82); so=bpy.data.objects.new('s',s); so.rotation_euler=Vector(sol).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
    c=bpy.data.cameras.new('c'); c.lens=lente; c.clip_end=9000; co=bpy.data.objects.new('c',c); co.location=camara; co.rotation_euler=(Vector(mira)-Vector(camara)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(co); sc.camera=co
    r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=muestras; sc.cycles.use_denoising=True; r.resolution_x=ancho; r.resolution_y=alto; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.filepath=archivo
    t=time.time(); bpy.ops.render.render(write_still=True); print('segundos',round(time.time()-t))
def ciudad(punto,rumbo,radio,fuera):
    """Edificios reales de Manhattan alrededor, sin detalle, para las imagenes. `fuera(x,y,alto)`: los que no van. Sin el archivo de datos, nada."""
    try: import edificios as ED
    except FileNotFoundError: return []
    a=math.radians(punto[1]); kx=111412.84*math.cos(a)-93.5*math.cos(3*a); ky=111132.92-559.82*math.cos(2*a)+1.175*math.cos(4*a); r=math.radians(rumbo); s,c=math.sin(r),math.cos(r); V,F=[],[]
    for g in ED.B:
        for q in g['P']:
            P=[((o-punto[0])*kx*s+(n-punto[1])*ky*c,-(o-punto[0])*kx*c+(n-punto[1])*ky*s) for o,n in(ED.inv(*p) for p in q[0])]; x=sum(p[0] for p in P)/len(P); y=sum(p[1] for p in P)/len(P)
            if math.hypot(x,y)>radio or len(P)<3 or fuera(x,y,g['h']): continue
            o,n=len(V),len(P); V+=[(*p,z) for z in(0,g['h']) for p in P]; F+=[(o+i,o+(i+1)%n,o+(i+1)%n+n,o+i+n) for i in range(n)]+[tuple(o+n+i for i in t) for t in relleno([P])]
    return [('ciudad',(V,F))]
