"""Builds the Metal bolt node group: a threaded bolt with a choice of heads, washers and a nut. Imported by build.py."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


HEADS = ('Hex', 'Socket cap', 'Button', 'Domed', 'None')


def build():
    g, I, S = group('Metal bolt')
    p = I.new_panel('Bolt'); S(p, 'Length', 'Float', .040, .002, 1., 'DISTANCE', 'From under the head to the tip'); S(p, 'Shaft width', 'Float', .008, .0015, .1, 'DISTANCE', 'Measured over the thread'); S(p, 'Thread length', 'Float', .022, 0., 1., 'DISTANCE', 'From the tip. The rest of the shaft is smooth'); S(p, 'Thread spacing', 'Float', .00125, .0002, .02, 'DISTANCE', 'From one ridge to the next')
    p = I.new_panel('Head'); head = S(p, 'Head', 'Menu'); S(p, 'Head size', 'Float', .013, .002, .3, 'DISTANCE', 'Across the flats of a hex head, or across a round one'); S(p, 'Head height', 'Float', .0053, .0005, .2, 'DISTANCE'); S(p, 'Key size', 'Float', .006, .0005, .1, 'DISTANCE', 'The six-sided hole in Socket cap and Button heads'); S(p, 'Key depth', 'Float', .003, 0., .1, 'DISTANCE')
    p = I.new_panel('Nut and washers'); S(p, 'Grip', 'Float', .025, 0., 1., 'DISTANCE', 'How thick the things it holds are. The nut goes on the far side'); S(p, 'Washer under head', 'Bool', False); S(p, 'Washer under nut', 'Bool', False); S(p, 'Washer size', 'Float', .016, .002, .3, 'DISTANCE'); S(p, 'Washer thickness', 'Float', .0016, .0002, .02, 'DISTANCE'); S(p, 'Nut', 'Bool', False); S(p, 'Nut size', 'Float', .013, .002, .3, 'DISTANCE', 'Across the flats'); S(p, 'Nut height', 'Float', .0065, .0005, .2, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR', 'Rubbed corners and edges'); S(p, 'Turn', 'Float', 0., -100., 100., 'ANGLE', 'Turns the bolt, but not the nut')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; kind = q.choose('Head', HEADS); head.default_value = 'Hex'
    pi = math.pi; cos, sin = (lambda v: q.m('COSINE', v)), (lambda v: q.m('SINE', v)); ncol = q.pick(lvl, 72., 24., 6.); fine = lambda *v: q.pick(lvl, *v); mid = fine(1., 1., 0.)

    def skin(points, thread=None, turn=0.):   # a surface made of rings. Each point: across, along, how six-sided, chamfer, edge, rows before it
        total = add(*[p[5] for p in points[1:]]); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(q.mx(add(total, 1.), 2.), gr.inputs[2]); q.L(add(ncol, 1.), gr.inputs[3])
        x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = q.m('ROUND', mul(add(x, .5), total)); j = q.m('ROUND', mul(add(y, .5), ncol)); ph = add(mul(div(q.m('MODULO', j, ncol), ncol), 2 * pi), 0.)
        left = i; val = list(points[0][:5]); edge = points[0][4]
        for k, pt in enumerate(points[1:]):
            f = q.cl(div(left, pt[5])); before = points[k]; val = [add(a, mul(f, sub(b, c))) if not (isinstance(b, (int, float)) and isinstance(c, (int, float)) and b == c) else a for a, b, c in zip(val, pt[:5], before[:5])]; left = sub(left, pt[5])
        r, z, six, cham, edge = val; way = sub(q.m('FLOORED_MODULO', ph, pi / 3), pi / 6); hexed = q.mn(div(1., cos(way)), 1.138); r2 = mul(r, sw(six, 1., hexed)); z = sub(z, mul(cham, q.mx(sub(r2, mul(r, .985)), 0.), .5))
        if thread: r2 = thread(r2, z, ph, i)
        a = add(ph, turn); pos = q.xyz(mul(r2, cos(a)), mul(r2, sin(a)), z); geo, C = q.keep(gr.outputs[0], dict(r=r, z=z, e=edge, x=mul(r2, cos(ph)), y=mul(r2, sin(ph)), v=mul(div(j, ncol), 2 * pi, div(gi['Shaft width'], 1.6)), l=add(r, z)))
        geo = q.move(geo, pos); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-6; fn = q.N('GeometryNodeCaptureAttribute', domain='FACE'); fn.capture_items.new('FLOAT', 'up'); q.L(geo, fn.inputs[0]); q.L(q.gt(q.ab(q.sep(q.normal())[2]), .8), fn.inputs['up']); geo = fn.outputs[0]; up = q.gt(fn.outputs['up'], .5)
        geo = q.store(geo, 'UVMap', q.xyz(add(sw(up, sub(C['z'], C['r']), C['x']), q.rnd(21, 0., 3.)), add(sw(up, C['v'], C['y']), q.rnd(22, 0., 3.)), 0.), 'FLOAT2', 'CORNER')
        geo = q.store(geo, 'wear', q.cl(mul(q.pw(C['e'], 5.), gi['Edge wear'], 1.6, mid)))
        q.L(geo, md.inputs[0]); return md.outputs[0]

    # the bolt, from the middle of the head round to the tip
    W, Ln, H = gi['Shaft width'], gi['Length'], gi['Head height']; rs = mul(W, .5); is_ = lambda n: q.m('COMPARE', kind, float(HEADS.index(n)), .1); hexh, sock, butt, dome, none = (is_(n) for n in HEADS); some = sub(1., none)
    H = mul(H, some); R = sw(none, mul(gi['Head size'], .5), mul(rs, .86)); keyed = q.mx(sock, butt); rk = sw(keyed, mul(R, .3), q.mn(mul(gi['Key size'], .5), mul(R, .62))); deep = mul(q.mn(gi['Key depth'], mul(H, .85)), keyed); round_ = q.mx(butt, dome); b = mul(q.mn(H, R), .07)
    lip = mul(R, .94); side = sw(round_, sub(H, mul(b, sub(1., hexh))), mul(H, .16)); crown = sw(round_, sw(hexh, sub(R, b), lip), R)
    T = q.mn(gi['Thread length'], sub(Ln, mul(rs, .1))); P = gi['Thread spacing']; cut = mul(q.mn(P, mul(rs, .5)), .61); core = sub(rs, cut); start = sub(T, Ln); nth = q.mx(q.m('ROUND', mul(div(T, P), fine(12., 4., 0.))), 1.); fil = mul(rs, add(.002, mul(some, .078))); tip = q.mn(mul(cut, 1.2), mul(T, .5))
    nb = fine(3., 1., 1.); pts = [(0., sub(H, deep), 0., 0., 0., 1.), (rk, sub(H, deep), 1., 0., 0., fine(4., 1., 1.)), (rk, sub(H, mul(b, .3, keyed)), 1., 0., 1., fine(5., 1., 1.)), (add(rk, mul(rk, .16)), H, 0., 0., .8, nb), (crown, sw(round_, H, side), 0., 0., 1., fine(16., 5., 2.)),
        (R, side, hexh, hexh, 1., fine(4., 2., 1.)), (R, mul(b, .6, some), hexh, 0., .8, fine(6., 1., 1.)), (sub(R, mul(b, .6)), 0., hexh, 0., .3, nb), (add(rs, fil), 0., 0., 0., 0., fine(4., 1., 1.)), (rs, mul(fil, -1.), 0., 0., 0., nb), (rs, q.mn(start, mul(fil, -1.01)), 0., 0., 0., fine(6., 1., 1.)), (rs, add(mul(Ln, -1.), tip), 0., 0., 0., nth), (sub(rs, tip), mul(Ln, -1.), 0., 0., .6, nb), (0., mul(Ln, -1.), 0., 0., 0., fine(4., 1., 1.))]
    n0 = add(*[p[5] for p in pts[1:4]]); n1 = add(n0, pts[4][5])   # the rows across the top, which a round head lifts into a dome
    def thread(r, z, ph, i):
        s = q.ab(sub(mul(q.m('FLOORED_MODULO', add(div(z, P), div(ph, -2 * pi)), 1.), 2.), 1.)); ridge = q.cl(sub(mul(s, 1.45), .15)); fade = mul(q.cl(div(sub(start, z), P)), q.gt(add(z, Ln), -1.)); on = mul(q.gt(mul(z, -1.), mul(fil, 1.02)), q.gt(r, mul(core, .98)), fade, mid, q.gt(T, .0001)); return sub(r, mul(cut, sub(1., ridge), on))
    made = skin(pts, thread=thread, turn=gi['Turn'])
    # lift the top of round heads
    x, y, z = q.sep(q.here()); far = q.m('SQRT', add(mul(x, x), mul(y, y))); f = q.cl(div(sub(far, mul(rk, 1.16)), sub(R, mul(rk, 1.16)))); arc = add(side, mul(sub(H, side), q.m('SQRT', q.mx(sub(1., mul(f, f)), 0.)))); sp = q.N('GeometryNodeSetPosition'); q.L(made, sp.inputs['Geometry']); q.L(mul(round_, q.gt(z, sub(side, 1e-6)), q.gt(far, mul(rk, 1.155))), sp.inputs['Selection']); q.L(q.xyz(x, y, arc), sp.inputs['Position']); made = sp.outputs[0]

    def ring(inner, outer, low, high, six):   # a nut or a washer
        b = mul(sub(high, low), .10); e = fine(2., 1., 1.); mid_ = mul(add(low, high), .5); c = mul(six, sub(rs, core)); return skin([(add(inner, c), low, 0., 0., .5, 1.), (inner, add(low, q.mx(c, b)), 0., 0., 0., e), (inner, sub(high, q.mx(c, b)), 0., 0., 0., fine(4., 1., 1.)), (add(inner, c, mul(b, sub(1., six))), high, 0., 0., .5, e), (sw(six, sub(outer, b), mul(outer, .94)), high, 0., 0., 1., fine(4., 1., 1.)), (outer, sub(high, mul(b, sub(1., six))), six, six, 1., fine(4., 1., 1.)), (outer, add(low, mul(b, sub(1., six))), six, mul(six, -1.), 1., fine(6., 1., 1.)), (sw(six, sub(outer, b), mul(outer, .94)), low, 0., 0., 1., fine(4., 1., 1.)), (add(inner, c), low, 0., 0., .5, fine(4., 1., 1.))])
    wt, wr, hole = gi['Washer thickness'], mul(gi['Washer size'], .5), mul(rs, 1.07); under = mul(gi['Grip'], -1.)
    parts = [made]; bottom = sw(q.m('MULTIPLY', gi['Washer under nut'], 1.), under, sub(under, wt))
    for on, low, high, inner, outer, six in (('Washer under head', mul(wt, -1.), 0., hole, wr, 0.), ('Washer under nut', sub(under, wt), under, hole, wr, 0.), ('Nut', sub(bottom, gi['Nut height']), bottom, mul(rs, .985), mul(gi['Nut size'], .5), 1.)): parts.append(swap(q, gi[on], None, ring(inner, outer, low, high, six)))
    geo = q.paint(join(q, *parts), 'Metal'); q.finish(geo, q.gt(mid, .5), .6); return g
