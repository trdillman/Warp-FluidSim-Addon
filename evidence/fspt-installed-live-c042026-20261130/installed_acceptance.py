from pathlib import Path
import bpy,hashlib,importlib,importlib.util,json,os,runpy,sys
ROOT=Path(os.environ['FSPT_SOURCE_ROOT']);OUT=Path(os.environ['FSPT_OUTPUT']);CASE=os.environ['FSPT_INSTALL_CASE']
local=Path(os.environ['BLENDER_USER_EXTENSIONS'])/'.user/fluidsim_ci/fluidsim_warp/.local'
sys.path.insert(0,str(local))
import warp
assert Path(warp.__file__).resolve().is_relative_to(local.resolve()),warp.__file__
mods=[a.module for a in bpy.context.preferences.addons if a.module.endswith('.fluidsim_warp')]
assert mods==['bl_ext.fluidsim_ci.fluidsim_warp'],mods
name=mods[0];addon=importlib.import_module(name);package=Path(addon.__file__).resolve().parent
assert package==(OUT/'installed-repository/fluidsim_warp').resolve(),package
assert 'fluidSim_warp_blender51' not in sys.modules
spec=importlib.util.spec_from_file_location('env_observer',ROOT/'tools/gate/observe_environment.py');obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
request=dict(wheel=os.environ['FLUIDSIM_WARP_WHEEL'],python=os.environ['FSPT_PYTHON'])
observed=obs.observe(request)
obs.q.validate_environment(observed,dict(blender_version=[5,2,0],warp_version='1.19.0',blender_sha256=os.environ['BLENDER_SHA256'],python_sha256=os.environ['FSPT_PYTHON_SHA'],warp_wheel_sha256=os.environ['FSPT_WHEEL_SHA'],python_prefix=str(Path(sys.prefix).resolve()),distribution_root=str(Path(bpy.app.binary_path).resolve().parent)))
(OUT/CASE).mkdir()
(OUT/CASE/'environment.json').write_text(json.dumps(observed,indent=2)+'\n')
bpy.ops.preferences.addon_disable(module=name)
script=ROOT/'tests/acceptance'/os.environ['FSPT_ACCEPT_SCRIPT']
sys.path.insert(0,str(script.parent))
sys.argv=[str(script),'--','--addon-root',str(package),'--addon-module',name,'--json-out',str(OUT/CASE/'report.json')]
if CASE=='viewport':sys.argv+=['--lifecycle-cycles','50','--deadline','360']
if CASE=='live':sys.argv+=['--blend',str(package/'resources/demos/dam_break.blend'),'--states','240','--soak-seconds','600','--deadline','1800']
runpy.run_path(str(script),run_name='__main__')
loaded={}
for n,m in tuple(sys.modules.items()):
 if n==name or n.startswith(name+'.'):
  p=Path(getattr(m,'__file__',''))
  assert p.is_absolute() and p.resolve().is_relative_to(package), (n,p)
  if p.suffix=='.py':loaded[n]=dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
(OUT/CASE/'loaded-sources.json').write_text(json.dumps(dict(modules=loaded,profile={k:v for k,v in os.environ.items() if k.startswith('BLENDER_USER_')},pid=os.getpid(),environment_fingerprint=obs.q.fingerprint(observed)),indent=2)+'\n')
