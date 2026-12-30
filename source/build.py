"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs paper-rag and paper-sheet in folders beside this one. draw_map.py draws the pictures in the maps folder, and only has to run again if you change a map.
"""
import bpy, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); OUT = os.environ.get('OUT', TOP); BESIDE = os.path.dirname(TOP)
NAME = 'Survey map'; WIDE, HIGH = .559, .457   # the same as SHEET in draw_map.py
LEVELS = {'Hero': '16K', 'Standard': '4K', 'Background': '1K'}   # and which pictures each one uses
AGE = {1: .22, 2: .30, 3: .45}   # how yellow each map is
READY_MADE = [   # name, which map, settings of the paper
    ('Survey map 1, flat', 1, dict(Seed=4)),
    ('Survey map 2, curled', 2, dict(Seed=7, Right_roll=.15, Left_roll=.09, Roll_radius=.15, Looseness=0.)),
    ('Survey map 3, opened folds', 3, dict(Seed=3, Folds_across=3, Folds_up=1, Fold_lines=.8, Handling=.7)),
    ('Survey map 1, half rolled', 1, dict(Seed=8, Right_roll=.27, Roll_radius=.018)),
    ('Survey map 2, rolled', 2, dict(Seed=5, Right_roll=WIDE, Roll_radius=.014, Looseness=.2)),
    ('Survey map 3, rolled', 3, dict(Seed=6, Right_roll=WIDE, Roll_radius=.011, Looseness=.1)),
]


def groups(repo, file, names):
    with bpy.data.libraries.load(os.path.join(BESIDE, repo, file + '.blend'), link=True) as (a, b): b.node_groups = list(names)
    return b.node_groups


def material(n, size, paper, ink):
    m = bpy.data.materials.new(f'{NAME} {n}'); m.use_nodes = True; N = m.node_tree.nodes; link = m.node_tree.links.new; bsdf = N['Principled BSDF']; bsdf.inputs['Specular IOR Level'].default_value = .22
    def node(t, x, y, **k): q = N.new(t); q.location = (x, y); [setattr(q, a, b) for a, b in k.items()]; return q
    uv = node('ShaderNodeUVMap', -1500, 0, uv_map='UVMap'); fit = node('ShaderNodeMapping', -1300, 0); fit.inputs['Scale'].default_value = (1 / WIDE, 1 / HIGH, 1); link(uv.outputs[0], fit.inputs[0]); pics = []
    for i, what in enumerate(('Ink', 'Wash')):
        f = os.path.join(TOP, 'maps', size, f'plat_{n}_{what}.png'); im = bpy.data.images.load(f, check_existing=True); im.name = f'plat_{n}_{what}'; im.colorspace_settings.name = 'Non-Color' if what == 'Ink' else 'sRGB'; t = node('ShaderNodeTexImage', -1050, 150 - i * 320, image=im, extension='EXTEND', interpolation='Cubic' if what == 'Ink' else 'Linear'); link(fit.outputs[0], t.inputs[0]); pics.append(t)
    sheet = node('ShaderNodeGroup', -1000, 480, name='Rag paper', label='Rag paper', node_tree=paper); sheet.inputs['Age'].default_value = AGE[n]; sheet.inputs['Mould lines'].default_value = .7
    back = node('ShaderNodeAttribute', -1050, -480, attribute_name='back'); front = node('ShaderNodeMath', -850, -480, operation='SUBTRACT'); front.inputs[0].default_value = 1.; link(back.outputs['Fac'], front.inputs[1])   # the drawing is on one side only
    pool = node('ShaderNodeTexNoise', -1050, -640); pool.inputs['Scale'].default_value = 190.; pool.inputs['Detail'].default_value = 5.; link(uv.outputs[0], pool.inputs['Vector']); uneven = node('ShaderNodeMapRange', -850, -640); uneven.inputs[1].default_value, uneven.inputs[2].default_value, uneven.inputs[3].default_value, uneven.inputs[4].default_value = .3, .7, .62, 1.; link(pool.outputs[0], uneven.inputs[0]); much = node('ShaderNodeMath', -680, -520, operation='MULTIPLY'); link(front.outputs[0], much.inputs[0]); link(uneven.outputs[0], much.inputs[1])   # thin colour dries in uneven patches
    wash = node('ShaderNodeMix', -500, 380, data_type='RGBA', blend_type='MULTIPLY', label='Colour washes', name='Colour washes'); link(much.outputs[0], wash.inputs[0]); link(sheet.outputs['Color'], wash.inputs[6]); link(pics[1].outputs[0], wash.inputs[7])
    show = node('ShaderNodeMapRange', -680, -250); show.inputs[3].default_value, show.inputs[4].default_value = .0, 1.; link(front.outputs[0], show.inputs[0]); on = node('ShaderNodeMath', -480, -120, operation='MULTIPLY'); link(pics[0].outputs[0], on.inputs[0]); link(show.outputs[0], on.inputs[1])
    pen = node('ShaderNodeGroup', -250, 250, name='Ink on paper', label='Ink on paper', node_tree=ink); link(wash.outputs[2], pen.inputs['Color']); link(sheet.outputs['Roughness'], pen.inputs['Roughness']); link(sheet.outputs['Normal'], pen.inputs['Normal']); link(on.outputs[0], pen.inputs['Ink']); [link(pen.outputs[a], bsdf.inputs[b]) for a, b in (('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Normal', 'Normal'))]
    glow = node('ShaderNodeBsdfTranslucent', 0, -200); link(pen.outputs['Color'], glow.inputs[0]); both = node('ShaderNodeMixShader', 250, 100); both.inputs[0].default_value = .16; link(bsdf.outputs[0], both.inputs[1]); link(glow.outputs[0], both.inputs[2]); out = N['Material Output']; out.location = (450, 100); link(both.outputs[0], out.inputs['Surface']); m.asset_mark(); return m


def scene(size):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'
    shape, = groups('paper-sheet', 'Paper sheet', ['Paper sheet']); paper, ink = groups('paper-rag', 'Rag paper', ['Rag paper', 'Ink on paper']); mats = {n: material(n, size, paper, ink) for n in AGE}
    for m in list(bpy.data.materials):
        if m not in mats.values() and not m.library: bpy.data.materials.remove(m)
    return s, shape, mats


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def save(suffix=''):
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'{NAME}{suffix}.blend'), compress=True, relative_remap=True)


for level in ('', *LEVELS):
    s, shape, mats = scene(LEVELS.get(level, '4K')); col = bpy.data.collections.new('Survey maps'); s.collection.children.link(col); y = 0
    for name, n, k in READY_MADE:
        o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new('Paper sheet', 'NODES'); md.node_group = shape; setin(md, Width=WIDE, Height=HIGH, Paper=mats[n], Detail=level or 'Standard', **k); bpy.context.view_layer.update()
        if level:
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = name; me.materials.clear(); me.materials.append(mats[n]); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), int)); me.uv_layers.active = me.uv_layers['UVMap']; me.update()
            use = np.empty(len(me.loops), int); me.loops.foreach_get('edge_index', use)
            if (np.bincount(use, minlength=len(me.edges)) != 2).any(): sys.exit(f'{name} has gaps')
            print('BAKED', level, name, len(me.polygons), 'faces', [round(v * 1000, 1) for v in o.dimensions], 'mm', 'INVALID' if me.validate() else 'ok')
        o.location = (0, y, 0); y += max(o.dimensions.y, .3) + .04; o.asset_mark()
    if level: bpy.data.orphans_purge(do_recursive=True); [bpy.data.libraries.remove(x) for x in list(bpy.data.libraries) if not x.users_id]
    save(f' - {level}' if level else '')
