"""Run: python -m unittest -v tests.test_build"""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from tools import build

class BuilderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.configs = {v:json.loads((build.ROOT/'config'/f'{v}.json').read_text()) for v in build.PLATFORMS}
        cls.packs = {v:build.assemble(build.ROOT,c) for v,c in cls.configs.items()}

    def test_unique_release_filenames(self):
        names = [f"Jasper-Shaders-v{c['version']}-{c['edition']}.zip" for c in self.configs.values()]
        self.assertEqual(len(names), len(set(names)), names)

    def test_only_reviewed_performance_files_change_from_input(self):
        inputs=json.loads((build.ROOT/'docs/reports/performance-input-hashes.json').read_text())
        shared={'shaders/lib/deferred.fsh','shaders/lib/shadow.vsh','shaders/lib/shadow.fsh','shaders/lib/geometry.fsh','shaders/block.properties','shaders/lib/settings.glsl','shaders/shaders.properties'}
        pc={'shaders/lib/distant_clouds.glsl','shaders/lib/final.fsh','shaders/lib/lighting.glsl',
            'shaders/lib/sunrays.glsl','shaders/lib/taa.fsh','shaders/lib/water.glsl'}
        iris={'shaders/lib/end_volumetrics.glsl','shaders/lib/shadows.glsl','shaders/lib/light_propagate.glsl',
              'shaders/lib/voxel_write.glsl','shaders/shaders.properties'}
        for v,files in self.packs.items():
            with self.subTest(platform=v):
                added={'shaders/composite4.fsh','shaders/composite4.vsh','shaders/deferred1.fsh','shaders/deferred1.vsh',
                       'shaders/lib/cloud_volume.fsh','shaders/lib/ray_volume.fsh','shaders/lib/volume_resolve.glsl'} if v=='iris' else set()
                added.update({'shaders/lib/ore_glow.glsl','shaders/lib/plant_sway.glsl'})
                if v=='optifine':
                    added|={'shaders/lib/line.vsh','shaders/lib/line.fsh'}
                    added|={f'shaders/{d}gbuffers_line.{e}' for d in ['', 'world-1/', 'world1/'] for e in ['vsh','fsh']}
                self.assertEqual(set(files)-set(inputs[v]),added)
                self.assertFalse(set(inputs[v])-set(files))
                changed={p for p,b in files.items() if p in inputs[v] and build.digest(b)!=inputs[v][p]}
                expected=shared | (pc if v!='macos' else set()) | (iris if v=='iris' else set())
                # Mac density source gains only the explanatory bound comment.
                if v=='macos': expected|={'shaders/lib/distant_clouds.glsl','shaders/lib/water.glsl','shaders/lib/taa.fsh'}
                expected|={'shaders/lang/en_us.lang','shaders/lib/common.glsl','shaders/lib/geometry.vsh',
                           'shaders/lib/sky.vsh','shaders/lib/composite.fsh','shaders/lib/final.fsh'}
                if v=='iris':expected|={'tools/test_terrain_shadow_alpha.py','shaders/lib/light_palette.glsl','shaders/world1/shadowcomp6.csh'}
                if v=='optifine':expected|={'tools/validate.py','shaders/lib/geometry.vsh'}
                if v=='iris':
                    expected|={'shaders/deferred.fsh','shaders/composite.fsh','shaders/composite1.fsh','shaders/composite1.vsh',
                               'shaders/composite2.fsh','shaders/composite2.vsh','shaders/composite3.fsh',
                               'shaders/lib/deferred.fsh','shaders/lib/composite.fsh','shaders/lib/settings.glsl','shaders/lib/shadow.vsh'}
                if v=='macos':expected|={'shaders/lib/deferred.fsh','shaders/lib/sunrays.glsl'}
                if v in ('iris','macos'):
                    expected |= {'shaders/lib/ground_mist.glsl','shaders/lib/end_volumetrics.glsl'}
                if v!='macos':expected|={'tools/test_taa.py','tools/test_taa_stability.py'}
                self.assertEqual(changed,expected)
                build.validate(files,v)
                settings=files['shaders/lib/settings.glsl'].replace(b'#define PLANT_SWAY 1 // [0 1]\n',b'')
                settings=settings.replace(b'#define ICE_REFLECTION 1.0 // [0.0 0.25 0.5 0.75 1.0 1.25 1.5 2.0]\n',b'')
                settings=settings.replace(b'#define ORE_COLORED_LIGHT_STRENGTH 0.10 // [0.0 0.05 0.10 0.15 0.25 0.35 0.5 0.75 1.0] Faint light around glowing ores, excluding coal.\n',b'')
                settings=settings.replace(b'#define RAINBOW_BLOCK_OUTLINE 0 // [0 1] Subtle rainbow selected-block outline.\n',b'')
                settings=settings.replace(b'#define ORE_GLOW_STRENGTH 0.25 // [0.0 0.15 0.25 0.4 0.6] Subtle mineral surface glow. Zero disables it.\n',b'')
                if v=='iris':
                    settings=settings.replace(b'#define VOLUMETRIC_RESOLUTION 2 // [1 2] Native or depth-aware reconstructed volumes.\n',b'')
                    settings=settings.replace(b'#define SHADOW_FILTER_MODE 1 // [0 1 2] Full reference, temporal tent, or diagnostic surface shadows off.\n',b'')
                self.assertEqual(build.digest(settings),inputs[v]['shaders/lib/settings.glsl'])

    def test_ice_reflections(self):
        for v,pack in self.packs.items():
            props=pack['shaders/block.properties'].decode().splitlines()
            for name,mid in [('ice',12402),('frosted_ice',12402),('packed_ice',12403),('blue_ice',12404),
                             ('brittle_ice',12402),('ice_crystal',12405),('chiseled_packed_ice',12403),
                             ('packed_ice_bricks',12403),('packed_ice_brick_slab',12403),
                             ('packed_ice_brick_stairs',12403),('packed_ice_brick_wall',12403)]:
                ids=[line.split(' =')[0] for line in props if 'minecraft:'+name in line.split()]
                self.assertEqual(ids,['block.'+str(mid)])
            for row in ('screen.WATER=', 'sliders='):
                self.assertTrue(any(line.startswith(row) and 'ICE_REFLECTION' in line.split()
                                    for line in pack['shaders/shaders.properties'].decode().splitlines()))
            shader=pack['shaders/lib/geometry.fsh'].decode()
            self.assertIn('material>=12402 && material<=12405',shader)
            self.assertIn('waterReflection(vp,n,access)',shader)
            self.assertIn('sceneOut.a=2.0+axis',shader)
            deferred=pack['shaders/lib/deferred.fsh']
            self.assertIn(b'sceneReflection(vp,n,access,colortex0,depthtex0)',deferred)
            self.assertIn(b'shaded=vec4(color,1.0)',deferred)
            self.assertLess(shader.index('color=iceSurface('),shader.index('color=applyFog('))
            self.assertIn('vec4(max(color,vec3(0.0)),base.a)',shader)

    def test_ice_contrast(self):
        for pack in self.packs.values():
            for n in ('geometry','deferred'):
                shader=pack['shaders/lib/'+n+'.fsh']
                self.assertIn(b'iceWeight(grazing)',shader)
                self.assertIn(b'iceBlend(lit,reflected,access,',shader)
            self.assertIn(b'min(weight,0.70)',pack['shaders/lib/common.glsl'])

    def test_vegetation(self):
        for v,pack in self.packs.items():
            settings=pack['shaders/shaders.properties'].decode()
            self.assertEqual(settings.count('[VEGETATION]'),1)
            self.assertIn('screen.VEGETATION=PLANT_SWAY',settings)
            self.assertIn(b'#define PLANT_SWAY 1 // [0 1]',pack['shaders/lib/settings.glsl'])
            props=pack['shaders/block.properties'].decode()
            ids={}
            for line in props.splitlines():
                if line.startswith('block.'):
                    for name in line.partition('=')[2].split():
                        if name.startswith('minecraft:'):
                            ids[name[10:]]=int(line.partition('=')[0][6:].strip())
            for n in ('oak','spruce','pale_oak','red_poplar','yellow_poplar','orange_poplar'):
                self.assertEqual(ids[n+'_leaves'],12203)
            for plant in ('large_fern','tall_grass','sunflower','tall_seagrass','pitcher_plant'):
                self.assertEqual(ids[plant+':half=lower']+1,ids[plant+':half=upper'])
            self.assertEqual(ids['cave_vines:berries=true'],12016)
            for x in ('rail','cobweb','ladder'):
                self.assertNotIn(ids.get(x),range(12202,12224))
            for stage in ('geometry','shadow'):
                src=pack['shaders/lib/'+stage+'.vsh']
                self.assertIn(b'#if PLANT_SWAY == 1',src)
                self.assertIn(b'plantSway(windId,rel,',src)

    def test_temporal_sampling_contract(self):
        import re
        for platform, pack in self.packs.items():
            common=pack['shaders/lib/common.glsl'].decode()
            seq=common.split('sequence[8]=vec2[8](')[1].split(');')[0]
            xy=re.findall(r'vec2\((-?\d+),(-?\d+)\)',seq)
            self.assertEqual(len(xy),8)
            for axis in zip(*xy):
                self.assertEqual(sorted(map(int,axis)),list(range(-7,8,2)))
            self.assertIn('stableViewPosition(uv-taaShift(),d)',common)
            for n in ('geometry','sky') + (('line',) if platform=='optifine' else ()):
                self.assertIn(b'taaShift()',pack['shaders/lib/'+n+'.vsh'])
            for n in ('fullscreen','shadow'):
                self.assertNotIn(b'taaShift()',pack['shaders/lib/'+n+'.vsh'])
            self.assertEqual(pack['shaders/lib/water.glsl'].count(b'+taaShift()'),4)
            self.assertIn(b'stableViewPosition(texcoord,d)',pack['shaders/lib/taa.fsh'])
            for dim in ('','world1/','world-1/'):
                passes=[path for path,data in pack.items() if path.startswith('shaders/'+dim+'composite') and b'/lib/taa.fsh' in data]
                self.assertEqual(len(passes),1)

    def test_iris_patch_keyword(self):
        for v in ('iris', 'macos'):
            for path, data in self.packs[v].items():
                if path.startswith('shaders/') and Path(path).suffix in build.SOURCE_SUFFIXES:
                    self.assertNotRegex(build.uncomment(data.decode()), r'\bpatch\b', (v, path))

    def test_end_aurora_and_planet_are_shared_without_voxel_leaks(self):
        iris=self.packs['iris']
        prefix=iris['shaders/lib/end_volumetrics.glsl'].split(b'// Actual depth-bounded scattering')[0]
        for v in ['optifine','macos']:
            pack=self.packs[v]
            self.assertEqual(pack['shaders/lib/end_celestial.glsl'],iris['shaders/lib/end_celestial.glsl'])
            expected = prefix.replace(b'patchWeight', b'patch') if v == 'optifine' else prefix
            self.assertEqual(pack['shaders/lib/end_volumetrics.glsl'],expected+b'#endif\n')
            self.assertIn(b'color=endAuroraVolume(color,endRay,endDistance);',pack['shaders/lib/deferred.fsh'])
            self.assertIn(b'if(solarGlow>0.5) c=endCelestial(c,d);',pack['shaders/lib/atmosphere.glsl'])
            self.assertNotIn(b'END_SHAFT_STRENGTH',pack['shaders/lib/settings.glsl'])
            self.assertNotIn('shaders/lib/end_planet_shadow.glsl',pack)
            for name,data in pack.items():
                if name.startswith('shaders/'):
                    self.assertNotIn(b'endPlanetDepthSampler',data)
            self.assertIn(b'screen.END_SKY=END_VOLUME_STEPS END_AURORA_STRENGTH',pack['shaders/shaders.properties'])

    def test_macos_aurora_is_in_full_resolution_resolve_pass(self):
        pack=self.packs['macos']
        self.assertIn(b'/lib/deferred.fsh',pack['shaders/world1/deferred1.fsh'])
        self.assertIn(b'/lib/cloud_volume.fsh',pack['shaders/world1/deferred.fsh'])
        self.assertNotIn(b'endAuroraVolume(',pack['shaders/lib/cloud_volume.fsh'])

    def test_shared_water_edit_propagates_once(self):
        source=build.source_bytes(build.ROOT,'shaders/templates/shaders/lib/water.glsl')
        old=b'float amplitude=0.055/pow(3.6,octave);'
        new=b'float amplitude=0.056/pow(3.6,octave);'
        self.assertEqual(source.count(old),1)
        edited=source.replace(old,new)
        for v in build.PLATFORMS:
            self.assertEqual(build.render(edited,v),self.packs[v]['shaders/lib/water.glsl'].replace(old,new))

    def test_shared_preset_edits_reach_every_applicable_platform(self):
        source=build.source_bytes(build.ROOT,'shaders/templates/shaders/shaders.properties.jpt')
        presets=json.loads((build.ROOT/'config/shared-presets.json').read_text())
        import re
        for key,token in presets.items():
            name,option=key.split('.')
            edited=dict(presets);edited[key]=option+':999'
            for v in build.PLATFORMS:
                old=build.render(source,v,presets).decode()
                new=build.render(source,v,edited).decode()
                match=re.search(r'^profile\.'+name+r'=(.*)$',old,re.M)
                if match and token in match[1].split():
                    line=re.search(r'^profile\.'+name+r'=(.*)$',new,re.M)[1]
                    self.assertIn(option+':999',line.split(),(key,v))

    def test_zero_weight_water_exit_is_shared(self):
        for v in build.PLATFORMS:
            self.assertIn(b'if(frequency*footprint>=2.5) break;',self.packs[v]['shaders/lib/water.glsl'])

    def test_bad_templates_rejected(self):
        for source in [b'@@JASPER END\n',b'@@JASPER CASE iris\nx\n',b'@@JASPER WHAT\n',b'@@JASPER CASE iris\n@@JASPER CASE iris\n@@JASPER END\n',b'@@JASPER CASE typo\n@@JASPER END\n']:
            with self.assertRaises(ValueError):build.render(source,'iris')

    def test_unsafe_paths_rejected(self):
        for path in ['../x','/abs','a/../b','C:/x','a\\b','a//b','a/./b']:
            with self.assertRaises(ValueError):build.safe_path(path)

    def test_collision_rejected(self):
        c=copy.deepcopy(self.configs['iris']);c['files']['LICENCE']={'source':'shaders/shared/LICENCE','template':False}
        with self.assertRaises(ValueError):build.assemble(build.ROOT,c)

    def test_missing_include_rejected(self):
        p=dict(self.packs['iris']);del p['shaders/lib/common.glsl']
        with self.assertRaisesRegex(ValueError,'missing include'):build.validate(p,'iris')

    def test_incompatible_code_rejected(self):
        for v in ['macos','optifine']:
            p=dict(self.packs[v]);p['shaders/unsafe.csh']=b'#version 430\nvoid main(){}\n'
            with self.assertRaises(ValueError):build.validate(p,v)

    def test_include_cycle_rejected(self):
        p=dict(self.packs['iris']);p['shaders/lib/common.glsl']+=b'\n#include "/lib/common.glsl"\n'
        with self.assertRaisesRegex(ValueError,'Include cycle'):build.validate(p,'iris')

    def test_reproducible_zip_and_exact_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/'a.zip';b=Path(tmp)/'b.zip'
            build.write_zip(a,self.packs['iris']);build.write_zip(b,self.packs['iris'])
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with zipfile.ZipFile(a) as z:
                self.assertEqual({i.filename:z.read(i) for i in z.infolist() if not i.is_dir()},self.packs['iris'])

    def test_explicit_dimension_directories_survive_packaging(self):
        with tempfile.TemporaryDirectory() as tmp:
            for v,files in self.packs.items():
                archive=Path(tmp)/(v+'.zip')
                build.write_zip(archive,files)
                build.validate_zip(archive,files)
                with zipfile.ZipFile(archive) as z:
                    for name in ['shaders/', 'shaders/world1/', 'shaders/world-1/']:
                        self.assertTrue(z.getinfo(name).is_dir())
                    self.assertIn(b'#define END',z.read('shaders/world1/deferred.fsh'))
                    self.assertIn(b'#define NETHER',z.read('shaders/world-1/deferred.fsh'))
                    self.assertIn(b'#define OVERWORLD',z.read('shaders/deferred.fsh'))

    def test_previous_file_only_zip_format_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive=Path(tmp)/'broken.zip'
            with zipfile.ZipFile(archive,'w') as z:
                for name,data in self.packs['optifine'].items():z.writestr(name,data)
            with self.assertRaisesRegex(ValueError,'explicit ZIP directory'):
                build.validate_zip(archive,self.packs['optifine'])

    def test_new_shared_file_automatically_in_all_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'shaders/shared/shaders/lib/new_effect.glsl';p.parent.mkdir(parents=True);p.write_bytes(b'// new shared effect\n')
            for v,c in self.configs.items():
                c=copy.deepcopy(c);c['files']={}
                self.assertEqual(build.assemble(root,c)['shaders/lib/new_effect.glsl'],p.read_bytes())

    def test_capability_change_requires_implementation(self):
        c=copy.deepcopy(self.configs['optifine']);c['capabilities']['compute']=True
        with self.assertRaises(ValueError):build.assemble(build.ROOT,c)


class Perf2PipelineTests(unittest.TestCase):
    def test_iris_overworld_pass_order_and_targets(self):
        c=json.loads((build.ROOT/'config/iris.json').read_text());p=build.assemble(build.ROOT,c)
        expected={'deferred':'cloud_volume.fsh','deferred1':'deferred.fsh',
                  'composite':'ray_volume.fsh','composite1':'composite.fsh',
                  'composite2':'bloom.fsh','composite3':'bloom.fsh','composite4':'taa.fsh'}
        for stage,module in expected.items():
            self.assertIn(('/lib/'+module).encode(),p['shaders/'+stage+'.fsh'])
        self.assertIn(b'#define BLOOM_HORIZONTAL',p['shaders/composite2.fsh'])
        self.assertNotIn(b'#define BLOOM_HORIZONTAL',p['shaders/composite3.fsh'])
        self.assertIn(b'RENDERTARGETS: 3',p['shaders/lib/cloud_volume.fsh'])
        self.assertIn(b'RENDERTARGETS: 3',p['shaders/lib/ray_volume.fsh'])
        self.assertIn(b'RENDERTARGETS: 0,4',p['shaders/lib/deferred.fsh'])
        self.assertIn(b'RENDERTARGETS: 0,5,6',p['shaders/lib/taa.fsh'])
        self.assertIn(b'if(weight<0.01)',p['shaders/lib/deferred.fsh'])
        self.assertIn(b'if(weight<0.01)',p['shaders/lib/composite.fsh'])
        props=p['shaders/shaders.properties']
        self.assertIn(b'program.deferred.enabled=VOLUMETRIC_RESOLUTION > 1 && SKY_STYLE == 1',props)
        self.assertIn(b'program.composite.enabled=VOLUMETRIC_RESOLUTION > 1',props)

    def test_iris_non_overworld_wrappers_stay_on_original_pipeline(self):
        c=json.loads((build.ROOT/'config/iris.json').read_text());p=build.assemble(build.ROOT,c)
        self.assertIn(b'/lib/deferred.fsh',p['shaders/world1/deferred.fsh'])
        self.assertIn(b'/lib/deferred.fsh',p['shaders/world-1/deferred.fsh'])
        self.assertIn(b'/lib/end_ray_pass.fsh',p['shaders/world1/composite.fsh'])
        self.assertIn(b'/lib/composite.fsh',p['shaders/world-1/composite.fsh'])

if __name__=='__main__':unittest.main()
