"""Light calculation. Two light maps are made for each place: one from the open sky, one from
the lamps. The site mixes them live, so any hour of the day uses real bounced light."""
import bpy, numpy as np, math, os, json, time
from mathutils import Matrix, Vector
from kit import *
from PIL import Image

TO_B = np.array([[1,0,0],[0,0,-1],[0,1,0.]])   # site axes to Blender axes
def bv(p): return Vector((TO_B@np.asarray(p,float)).tolist())

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); s.world=w; return s

def material(name, d, full=False, img=None, lamp=1.0, sky=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); c=tuple(d.get('c',(.8,.8,.8)))+(1,)
    if d.get('glass'):
        g=nt.nodes.new('ShaderNodeBsdfTransparent'); g.inputs[0].default_value=(.93,.96,.95,1); nt.links.new(g.outputs[0],out.inputs[0])
    elif d.get('day') and not full:
        e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1); e.inputs[1].default_value=1.15 if lamp==0 else .10; nt.links.new(e.outputs[0],out.inputs[0])
    elif d.get('e'):
        e=nt.nodes.new('ShaderNodeEmission'); ec=d.get('ec',(1,.78,.5)); e.inputs[0].default_value=tuple(ec)+(1,); e.inputs[1].default_value=d['e']*lamp; nt.links.new(e.outputs[0],out.inputs[0])
    elif full:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=d.get('r',.6); b.inputs['Metallic'].default_value=d.get('m',0); nt.links.new(b.outputs[0],out.inputs[0])
    else:
        b=nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=c; nt.links.new(b.outputs[0],out.inputs[0])
    if img is not None:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.nodes.active=t; t.select=True
    return m

def mesh_object(name, patches, mats, full=False, img=None, lamp=1.0):
    names=sorted({p['mat'] for p in patches}); idx={m:i for i,m in enumerate(names)}
    P=np.concatenate([p['P'] for p in patches])@TO_B.T; N=np.concatenate([p['N'] for p in patches])@TO_B.T
    o=0;T=[];MI=[]
    for p in patches: T.append(p['T']+o); MI.append(np.full(len(p['T']),idx[p['mat']])); o+=len(p['P'])
    T=np.concatenate(T).astype(np.int32); MI=np.concatenate(MI).astype(np.int32)
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.ravel()); me.polygons.add(len(T))
    me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32)); me.polygons.foreach_set('material_index',MI)
    if 'uv2' in patches[0]:
        U=np.concatenate([p['uv2'] for p in patches]); uv=me.uv_layers.new(name='lm'); uv.uv.foreach_set('vector',U[T.ravel()].astype(np.float32).ravel())
    me.update(); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    for m in names: me.materials.append(material(name+'_'+m,mats.get(m,{}),full,img,lamp))
    return ob

def lights(ls, k=1.0):
    for i,l in enumerate(ls):
        t=l.get('t','AREA'); d=bpy.data.lights.new(f'L{i}',t); d.energy=l['w']*k; d.color=l.get('c',(1,.78,.52))
        if t=='AREA':
            s=l.get('s',(.3,.3)); d.shape='RECTANGLE'; d.size,d.size_y=s
        else: d.shadow_soft_size=l.get('rad',.05)
        if t=='SPOT': d.spot_size=l.get('a',1.2); d.spot_blend=l.get('bl',.6)
        o=bpy.data.objects.new(f'L{i}',d); o.location=bv(l['p']); q=bv(l.get('d',(0,-1,0))); o.rotation_euler=q.to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)

TWO={'clear','frost','sheer','frond','beam','water','shade','glass','palm','leaf','leaf2'}
def orient(patches, eyes, rng=None, n=16, both=True, quiet=False, max_eyes=170):
    """Turn every surface towards the people who will see it. Looks at each one from the places where a
    visitor can stand; a surface seen from behind is turned round, one seen from both sides gets a second face."""
    from mathutils.bvhtree import BVHTree
    rng=rng or np.random.default_rng(1); eyes=np.asarray(eyes,float); eyes=eyes[rng.permutation(len(eyes))[:max_eyes]]
    V=[];F=[];own=[];o=0
    for i,p in enumerate(patches):
        if p['mat'] in TWO: continue
        V.append(p['P']);F.append(p['T']+o);own+= [i]*len(p['T']);o+=len(p['P'])
    V=np.concatenate(V);F=np.concatenate(F);own=np.array(own); tree=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True,epsilon=0.)
    A,B,C=V[F[:,0]],V[F[:,1]],V[F[:,2]]; G=np.cross(B-A,C-A); ar=np.linalg.norm(G,axis=1); start=np.searchsorted(own,np.arange(len(patches)+1)); add=[]; nf=nb=0
    for i,p in enumerate(patches):
        a,b=start[i],start[i+1]
        if b<=a or ar[a:b].sum()<1e-9: continue
        w=ar[a:b]/ar[a:b].sum(); t=a+rng.choice(b-a,n,p=w); r=rng.random((n,2)); m=r.sum(1)>1; r[m]=1-r[m]; Q=A[t]+(B[t]-A[t])*r[:,:1]+(C[t]-A[t])*r[:,1:]; fr=bk=0
        d2=np.linalg.norm(eyes-Q.mean(0),axis=1); near=np.argsort(d2)[:64]
        for q,ti in zip(Q,t):
            for e in eyes[rng.choice(near,min(len(near),16),replace=False)]:
                d=q-e; L=np.linalg.norm(d); d=d/max(L,1e-9); g=G[ti]@d
                if abs(g)<.03*ar[ti]: continue
                h=tree.ray_cast(e.tolist(),d.tolist(),L+.01)
                if h[2] is None or own[h[2]]!=i or h[3]<L-.012: continue
                if g<0: fr+=1
                else: bk+=1
        if bk+fr<2: continue
        if fr<.12*(fr+bk): p['T']=p['T'][:, ::-1].copy(); p['N']=-p['N']; nf+=1
        elif both and bk>.05*(fr+bk) and bk>1: q=dict(p); q['P']=p['P']-p['N']*.0015; q['N']=-p['N']; q['T']=p['T'][:, ::-1].copy(); add.append(q); nb+=1
    patches.extend(add)
    if not quiet: print(f'  turned {nf} of {len(patches)-len(add)} surfaces, second face for {nb}',flush=True)
    return nf,nb

def walk_eyes(kit, h=1.6):
    """places to look from: every stop, and points spread over the floor people can walk on"""
    r=np.random.default_rng(5); E=[(s['x'],(s.get('y') or 0)+h,s['z']) for s in kit.extra.get('meta',{}).get('stops',[])]
    for q in kit.colliders:
        if 'arc' in q and q['arc']:
            cx,cz,r0,r1,a0,a1=q['arc']
            for t in np.linspace(.03,.97,12): a=a0+(a1-a0)*t; rr=(r0+r1)/2; E.append((cx+rr*math.cos(a),q['y']+(q.get('y1',q['y'])-q['y'])*t+h,cz+rr*math.sin(a)))
            continue
        a,b,c,d=q['r']; n=int(np.clip((c-a)*(d-b)*1.2,3,24))
        for _ in range(n): E.append((r.uniform(a,c),max(q['y'],q.get('y1',q['y']))+h+r.uniform(-.25,.15),r.uniform(b,d)))
    return np.array(E)

def around(P, k=1.0):
    """places to look from for a loose object: a ring of heads around it"""
    c=(P.min(0)+P.max(0))/2; R=max(np.linalg.norm(P.max(0)-P.min(0))*.75,.5)+.4; return np.array([(c[0]+math.cos(a)*math.cos(e)*R,c[1]+math.sin(e)*R,c[2]+math.sin(a)*math.cos(e)*R) for e in (-1.1,-.5,.06,.35,.75,1.2) for a in np.linspace(0,TAU,9)[:-1]+e])

def portals(ls):
    """windows: tells the renderer where daylight can come in, so dark rooms get clean light"""
    for i,l in enumerate(ls):
        d=bpy.data.lights.new(f'W{i}','AREA'); d.shape='RECTANGLE'; d.size,d.size_y=l['s']; d.cycles.is_portal=True
        o=bpy.data.objects.new(f'W{i}',d); o.location=bv(l['p']); o.rotation_euler=bv(l['d']).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)

def world(kind, strength=1.0, sky=(1,1,1), sea=(.22,.25,.27)):
    w=bpy.context.scene.world; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground')
    if kind=='black': bg.inputs[1].default_value=0
    else:
        g=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Incoming'],sp.inputs[0])
        mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=.02; mp.inputs[2].default_value=-.02; nt.links.new(sp.outputs[2],mp.inputs[0])
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mp.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=tuple(sea)+(1,); mx.inputs[7].default_value=tuple(sky)+(1,)
        nt.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=strength
    nt.links.new(bg.outputs[0],out.inputs[0])

def read(img,size):
    a=np.empty(size*size*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(size,size,4); return a[...,:3].copy(),a[...,3]>.5

def dilate(a,mask,n=6):
    a=a.copy();m=mask.copy()
    for _ in range(n):
        s=np.zeros_like(a);c=np.zeros(m.shape,np.float32)
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            r=np.roll(a,(dy,dx),(0,1));q=np.roll(m,(dy,dx),(0,1)); s+=r*q[...,None]; c+=q
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m=m|f
    return a

def denoise(a):
    import pyoidn
    return pyoidn.denoise(np.ascontiguousarray(a.astype(np.float32)),filter_type='RTLightmap')

def coverage(patches,size):
    m=np.zeros((size,size),bool)
    for p in patches:
        u=p['uv2']*size; a=np.floor(u.min(0)).astype(int);b=np.ceil(u.max(0)).astype(int); m[a[1]:b[1]+1,a[0]:b[0]+1]=True
    return m

def bake_image(name, patches, mats, others, size, spp, ls, kind, bounces=5, lamp=1.0, sky=(1,1,1), sea=(.22,.25,.27), win=()):
    """light on `patches`; `others` only cast and bounce light"""
    s=reset(); s.cycles.samples=spp; s.cycles.max_bounces=bounces; s.cycles.diffuse_bounces=bounces; s.cycles.transparent_max_bounces=16; s.cycles.use_adaptive_sampling=False; s.cycles.sample_clamp_indirect=6
    img=bpy.data.images.new(name,size,size,alpha=True,float_buffer=True); img.generated_color=(0,0,0,0); img.colorspace_settings.name='Non-Color'
    ob=mesh_object('T',patches,mats,img=img,lamp=lamp if kind=='lamps' else 0)
    if others:
        q=[{k:v for k,v in p.items() if k!='uv2'} for p in others]; mesh_object('O',q,mats,lamp=lamp if kind=='lamps' else 0)
    if kind=='sky': world('sky',1.0,sky,sea); portals(win)
    else: world('black'); lights(ls)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    b=s.render.bake; b.use_clear=True; b.margin=0
    t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=0,use_clear=True)
    a,m=read(img,size); cov=coverage(patches,size)
    a=dilate(np.nan_to_num(a),m,5)
    a=calm_poles(even_strips(denoise(a),patches,size),patches,size); print(f'  baked {name} {kind} covered {m.mean():.2f} {size}px {spp}spp {time.time()-t:.0f}s mean {a[cov].mean():.3f} max {np.percentile(a[cov],99.8):.2f}',flush=True)
    return a.clip(0)

def even_strips(a,patches,size):
    """thin parts such as window posts are only a few points wide: take the light along their length and leave out the grain"""
    from scipy.ndimage import gaussian_filter1d
    for p in patches:
        if 'uv2' not in p or 'pole' in p or 'calm' in p: continue
        U=p['uv2']*size; x0,y0=np.floor(U.min(0)).astype(int); x1,y1=np.ceil(U.max(0)).astype(int); w,h=x1-x0,y1-y0
        if min(w,h)>8 or max(w,h)<14 or max(w,h)<2.2*min(w,h): continue
        s=a[y0:y1+1,x0:x1+1]; ax=0 if w>h else 1; m=np.median(s,axis=ax,keepdims=True); s[:]=gaussian_filter1d(m,max(1.5,.045*max(w,h)),axis=1-ax,mode='nearest')
    return a

def calm_poles(a,patches,size):
    """where a round surface closes to one point, every direction must agree on the light"""
    for p in patches:
        if 'calm' in p and 'uv2' in p and len(p['uv2'])==p['calm'][1]*p['calm'][2]:   # curtains: light changes with height, deep folds do not go black
            f,nu,nv=p['calm']; U=p['uv2'].reshape(nu,nv,2)*size; x0,y0=np.floor(U.min((0,1))).astype(int); x1,y1=np.ceil(U.max((0,1))).astype(int); s=a[y0:y1+1,x0:x1+1]; along=int(abs(U[-1,0]-U[0,0]).argmax()); m=np.percentile(s,72,axis=1 if along==0 else 0,keepdims=True); s[:]=s*(1-f)+m*f; continue
        if 'pole' not in p or 'uv2' not in p: continue
        ends,nu,nv=p['pole']
        if len(p['uv2'])!=nu*nv: continue
        U=p['uv2'].reshape(nu,nv,2)*size; x0,y0=np.floor(U.min((0,1))).astype(int); x1,y1=np.ceil(U.max((0,1))).astype(int)
        for j in ends:
            v0,v1=U[0,j],U[0,nv-1-j]; ax=int(abs(v1-v0).argmax()); n=(x1 if ax==0 else y1)-(x0 if ax==0 else y0)+1; c=np.arange(n)+.5+(x0 if ax==0 else y0); t=np.clip((c-v0[ax])/(v1[ax]-v0[ax]+1e-9),0,1); k=np.clip(1-t/.42,0,1); k=k*k*(3-2*k); s=a[y0:y1+1,x0:x1+1]
            if ax==0: m=s.mean(0,keepdims=True); q=k[None,:s.shape[1],None]
            else: m=s.mean(1,keepdims=True); q=k[:s.shape[0],None,None]
            s[:]=s*(1-q)+m*q
    return a

def save_lm(path,a,q=92):
    """fourth-root coding in 8 bits, so dark corners keep fine steps; returns the scale"""
    M=float(max(np.percentile(a,99.9),1e-4)); e=((a/M).clip(0,1)**.25*255+.5).astype(np.uint8)
    Image.fromarray(e[::-1]).save(path,quality=q,method=6,use_sharp_yuv=True); return round(M,5)

def preview(path, patches, mats, cam, look, fov=60, res=(960,540), spp=24, ls=(), sky=1.0, sun=None, exposure=0, lamp=1.0, up=None):
    s=reset(); s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='AgX'; s.view_settings.exposure=exposure
    q=[{k:v for k,v in p.items() if k!='uv2'} for p in patches]; mesh_object('P',q,mats,full=True,lamp=lamp)
    if sky: world('sky',sky,(.62,.78,1),(.1,.16,.2))
    else: world('black')
    lights(ls,lamp)
    if sun is not None:
        d=bpy.data.lights.new('sun','SUN'); d.energy=sun[3] if len(sun)>3 else 3; d.angle=.01; d.color=(1,.9,.75); o=bpy.data.objects.new('sun',d); o.rotation_euler=bv(-np.array(sun[:3])).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(fov); c.clip_end=5000; c.clip_start=.03; o=bpy.data.objects.new('c',c); o.location=bv(cam); o.rotation_euler=(bv(look)-bv(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o); s.camera=o
    s.render.image_settings.file_format='JPEG'; s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print('  preview',path,round(time.time()-t,1),'s',flush=True)

def expand(kit, cells=True):
    """instances as real patches, each with its own cell in the props atlas"""
    out=[]
    for n,ms in kit.insts.items():
        for i,T in enumerate(ms):
            Ni=np.linalg.inv(T[:3,:3]).T
            for p in kit.protos[n]:
                q=dict(p); q['P']=p['P']@T[:3,:3].T+T[:3,3]; q['N']=unit(p['N']@Ni.T)
                if cells and 'uv2' in p: c=kit.cells[n][i]; q['uv2']=p['uv2']*c[2]+np.array(c[:2])
                out.append(q)
    return out

def face(kit):
    if kit.extra.get('faced'): return
    kit.extra['faced']=1; room=[p for p in kit.P if p['node']!='beams']; rest=[p for p in kit.P if p['node']=='beams']; orient(room,walk_eyes(kit)); kit.P[:]=room+rest
    a=b=0
    for n in kit.insts:
        if kit.insts[n]: q=kit.protos[n]; x,y=orient(q,around(np.concatenate([p['P'] for p in q])),quiet=True); a+=x;b+=y
    if kit.insts: print(f'  props: turned {a}, second face for {b}',flush=True)

def finish(kit, name, mats, out, size=1024, psize=1024, spp=96, kinds=('sky','lamps'), skip=('glass',), density=60, sky=(1,1,1), sea=(.22,.25,.27), bounces=5, quick=False, ctx=()):
    """pack, bake, write. kit.P: the room; kit.insts: repeated props"""
    os.makedirs(out,exist_ok=True); face(kit); lit=[p for p in kit.P if not mats.get(p['mat'],{}).get('nobake') and p['node'] not in skip]; un=[p for p in kit.P if mats.get(p['mat'],{}).get('nobake') or p['node'] in skip]
    beams=[p for p in un if p['node']=='beams']; seen=[p for p in un if p['node']!='beams']
    d=pack(lit,size,density); meta=dict(name=name,texel=round(d,1),tris=int(kit.tris()))
    # props: every prototype packs into a unit cell; cells tile an atlas by area
    names=[n for n in kit.insts if kit.insts[n]]
    if names:
        tot=0; area={}
        for n in names: area[n]=sum(p['w']*p['h']*p['lm']**2 for p in kit.protos[n] if not mats.get(p['mat'],{}).get('nobake'))
        # choose square cell sizes, power of two steps down from the largest
        want={n:math.sqrt(area[n]*1.5) for n in names}; k=psize/ math.sqrt(sum((want[n]**2)*len(kit.insts[n]) for n in names))
        while True:
            px={n:max(16,int(want[n]*k)) for n in names}; y=x=row=0; cells={n:[] for n in names}; ok=True
            for n in sorted(names,key=lambda n:-px[n]):
                for _ in kit.insts[n]:
                    if x+px[n]>psize: x=0;y+=row;row=0
                    if y+px[n]>psize: ok=False;break
                    cells[n].append((x/psize,y/psize,px[n]/psize)); x+=px[n];row=max(row,px[n])
                if not ok: break
            if ok: break
            k*=.96
            if k<1e-3: raise RuntimeError('props atlas full')
        kit.cells=cells
        for n in names:
            ps=[p for p in kit.protos[n] if not mats.get(p['mat'],{}).get('nobake')]; pack(ps,px[n],200,pad=1)
            for p in kit.protos[n]:
                if 'uv2' not in p: p['uv2']=np.full((len(p['P']),2),.5)
    for p in un: p['uv2']=np.zeros((len(p['P']),2))
    props=expand(kit) if names else []; pl=[p for p in props if not mats.get(p['mat'],{}).get('nobake')]
    if quick: spp=max(8,spp//8)
    for kd in kinds:
        a=bake_image(name,lit,mats,seen+props+list(ctx),size,spp,kit.extra.get('lights',[]),kd,bounces,sky=sky,sea=sea,win=kit.extra.get('portals',[])); meta[kd]=save_lm(f'{out}/{name}-{kd}.webp',a)
        if pl: a=bake_image(name+'p',pl,mats,lit+seen+list(ctx),psize,spp,kit.extra.get('lights',[]),kd,bounces,sky=sky,sea=sea,win=kit.extra.get('portals',[])); meta[kd+'P']=save_lm(f'{out}/{name}-{kd}-p.webp',a)
    nodes=merge(kit.P)
    for n in names: nodes['inst:'+n]=list(merge(kit.protos[n]).values())[0]
    write_glb(f'{out}/{name}.raw.glb',nodes,mats)
    meta['inst']={n:[dict(m=[round(float(v),4) for v in T.T.ravel()],c=[round(v,5) for v in kit.cells[n][i]]) for i,T in enumerate(kit.insts[n])] for n in names}
    meta['walk']=kit.colliders; meta.update(kit.extra.get('meta',{}))
    json.dump(meta,open(f'{out}/{name}.json','w'),separators=(',',':')); print(' ',name,{k:v for k,v in meta.items() if k not in('inst','walk')},flush=True)
