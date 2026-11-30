"""Bounded installed P1 optics and async backend acceptance; no source-gate claim."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,os,subprocess,sys,time,traceback,zipfile
ROOT=Path('E:/fsptsubpkg-20261130')
BASE=Path('E:/Codex/FluidSim-FSPT-20261130')
STAMP=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
OUT=BASE/('installed-gui-c042026-'+STAMP);OUT.mkdir()
HEAD='c04202628c8729b15a7ae85fbaac8d47aa50a823'
SESSION='agent:fspt-installed-20261130'
BGATE=Path(os.environ['LOCALAPPDATA'])/'blender-gate/bin/bgate.exe'
sys.path.insert(0,str(ROOT))
from tools.gate import qualification as qual
from tools.release import build_extension as build
spec=importlib.util.spec_from_file_location('qbridge',Path('E:/fsptsub-20261130/artifacts/fspt-p2/qualify_bridge.py'))
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
state=dict(status='PREFLIGHT',source_sha=HEAD,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Installed Windows asynchronous evaluated viewport 50-cycle lifecycle and 240-state/600-second Live functional acceptance; reduced quality, no continuous artist-quality, realtime, full optics, source-production, or release claim',steps=[])
lease=None;call=0;active=None

def save(**v):
 state.update(v);qual.atomic_json(OUT/'status.json',state)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def cli(args):
 global call
 call+=1
 p=subprocess.run([str(BGATE),*args],capture_output=True,timeout=150)
 (OUT/f'broker-{call:03}.stdout.json').write_bytes(p.stdout)
 (OUT/f'broker-{call:03}.stderr.log').write_bytes(p.stderr)
 assert p.returncode==0,(args,p.returncode)
 return json.loads(p.stdout.decode('utf-8-sig'))

def check(row):
 assert row['owner_pid']==os.getpid() and row['scope_pid']==os.getpid() and row['session']==SESSION
 assert row['state']=='active' and row['cls']=='exclusive' and not row['contamination']
 if lease:
  assert all(row[k]==lease[k] for k in ['id','owner_ctime','scope_ctime','granted'])
 return row

save()
(OUT.with_suffix('.ownership.json')).write_text(json.dumps(dict(path=str(OUT),project='FluidSim FSPT',owner=SESSION,run_id=OUT.name,source_sha=HEAD,state='active',logical_budget_bytes=2147483648,expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=2)).isoformat(),active_lease='normal exclusive BGATE',protected_evidence=True,retention_reason='Installed CUDA acceptance, original images, failures and logs'),indent=2))
print('OUTPUT',OUT,flush=True)
try:
 frozen=qual.freeze_source(ROOT)
 assert frozen['git_head']==HEAD
 assert frozen['source_fingerprint']=='ae9681e56663b09ccfb3ab3966321c3462bfab43558f9cd5211636ea5d7d7eff'
 assert frozen['verifier_fingerprint']=='5aa17b47664e47868bf69e8aab1afa749d1142ef84f05acb136c98e1c6eafe62'
 qual.atomic_json(OUT/'source-before.json',frozen)
 pins=q.pin_runtime();qual.atomic_json(OUT/'pins.json',pins)
 provenance=qual.read_provenance(BASE/'reviewed-provenance-c042026.json',q.BLENDER_SHA)
 assert provenance['verifier_fingerprint']==frozen['verifier_fingerprint']
 package=BASE/'package-c042026/archives/fluidsim_warp-4.1.0-windows_x64.zip'
 assert sha(package)=='01e243496a5d176f74f77767592abc76cb608fca64b1a2e838f65a22408fd9d9'
 with zipfile.ZipFile(package) as z:
  members={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith('/')}
  py={n:h for n,h in members.items() if n.endswith('.py')}
  assert len(py)==202
  assert all(sha(ROOT/'fluidSim_warp_blender51'/n)==h for n,h in py.items())
  demos={n:h for n,h in members.items() if n.startswith('resources/demos/') and n.endswith('.blend')}
  assert len(demos)==9 and all(sha(ROOT/'demos'/Path(n).name)==h for n,h in demos.items())
 qual.atomic_json(OUT/'package-parity.json',dict(package=str(package),sha256=sha(package),bytes=package.stat().st_size,python_members=py,demo_members=demos))
 lease=cli(['acquire','--class','exclusive','--holder-pid',str(os.getpid()),'--scope-pid',str(os.getpid()),'--session',SESSION,'--ttl','120','--wait','120','--max-seconds','2400','--owner','FluidSim FSPT','--label','FSPT installed evaluated viewport and Live'])
 check(lease);save(status='ADMITTED',lease_acquired=lease)
 repo=OUT/'installed-repository';profile=OUT/'installed-repository-profile'
 wrapper=OUT/'installed_acceptance.py'
 wrapper.write_text('''from pathlib import Path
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
(OUT/CASE/'environment.json').write_text(json.dumps(observed,indent=2)+'\\n')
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
(OUT/CASE/'loaded-sources.json').write_text(json.dumps(dict(modules=loaded,profile={k:v for k,v in os.environ.items() if k.startswith('BLENDER_USER_')},pid=os.getpid(),environment_fingerprint=obs.q.fingerprint(observed)),indent=2)+'\\n')
''',encoding='utf-8')
 env=q.base_env(OUT/'bootstrap-profile')
 for k in ['PYTHONPATH','CUDA_VISIBLE_DEVICES','FLUIDSIM_TEST_DEVICE']:
  env.pop(k,None)
 env.update(BGATE_SESSION=SESSION,FSPT_SOURCE_ROOT=str(ROOT),FSPT_OUTPUT=str(OUT),FSPT_INSTALL_CASE='viewport',FSPT_ACCEPT_SCRIPT='blender_fspt_async_viewport_acceptance.py',FLUIDSIM_WARP_WHEEL=str(q.WHEEL),BLENDER_SHA256=q.BLENDER_SHA,FSPT_PYTHON=str(q.PYTHON),FSPT_PYTHON_SHA=q.PYTHON_SHA,FSPT_WHEEL_SHA=q.WHEEL_SHA,CUDA_CACHE_PATH=str(OUT/'cuda-cache'))
 (OUT/'cuda-cache').mkdir()
 provisioned=False;last_env=None;last_cmd=None;index=0
 def runner(command,cwd,*,env=None):
  global provisioned,last_env,last_cmd,index,active
  index+=1;env=dict(env)
  command=list(command)
  if '--python' in command and '--background' in command:command.remove('--background')
  last_env=env;last_cmd=list(map(str,command))
  if not provisioned:
   local=Path(env['BLENDER_USER_EXTENSIONS'])/'.user/fluidsim_ci/fluidsim_warp/.local'
   local.mkdir(parents=True)
   with zipfile.ZipFile(q.WHEEL) as z:z.extractall(local)
   provisioned=True
  if '--python' in command:
   assert repo.is_dir()
   installed=repo/'fluidsim_warp'
   assert all(sha(installed/n)==h for n,h in members.items())
   qual.atomic_json(OUT/'installed-parity.json',dict(files=len(members),matched=True,root=str(installed)))
  rec=dict(index=index,command=list(map(str,command)),cwd=str(cwd),case=env['FSPT_INSTALL_CASE'],started_at=datetime.datetime.now(datetime.timezone.utc).isoformat());state['steps'].append(rec);save(status='RUNNING')
  with (OUT/f'step-{index:02}.stdout.log').open('xb') as out,(OUT/f'step-{index:02}.stderr.log').open('xb') as err:
   active=subprocess.Popen(command,cwd=cwd,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
   rec['pid']=active.pid;save()
   end=time.monotonic()+(1830 if env['FSPT_INSTALL_CASE']=='live' and '--python' in command else 390);renew=time.monotonic()+10
   try:
    while active.poll() is None:
     assert time.monotonic()<end,'Owned installed step exceeded its bounded deadline'
     if time.monotonic()>=renew:
      save(lease_observed=check(cli(['renew',lease['id']])));renew=time.monotonic()+10
     time.sleep(1)
    rec['returncode']=active.returncode;save();assert active.returncode==0,rec
   finally:
    if active.poll() is None:
     subprocess.run(['taskkill','/PID',str(active.pid),'/T','/F'],stdout=err,stderr=err,timeout=30,check=True);active.wait(timeout=30)
  active=None
 build.run_installed_script(q.BLENDER,package,repo,wrapper,runner=runner,extra_env=env)
 initial_cmd=list(last_cmd);initial_env=dict(last_env)
 async_env=dict(initial_env,FSPT_INSTALL_CASE='live',FSPT_ACCEPT_SCRIPT='blender_fspt_async_live_acceptance.py')
 runner(initial_cmd,wrapper.parent,env=async_env)
 for case,script,marker in [('viewport','blender_fspt_async_viewport_acceptance.py','FSPT-ASYNC-VIEWPORT-PASS'),('live','blender_fspt_async_live_acceptance.py','FSPT-ASYNC-LIVE-ACCEPTANCE-PASS')]:
  d=json.loads((OUT/case/'report.json').read_text());observed=json.loads((OUT/case/'environment.json').read_text())
  assert d['status']=='VERIFIED' and d['stage']=='complete'
  assert d['verifier_sha256']==sha(ROOT/'tests/acceptance'/script)
  assert Path(d['addon']).resolve()==(repo/'fluidsim_warp/__init__.py').resolve()
  assert d['runtime']['warp_path']==observed['warp_loaded_path'] and d['runtime']['gpu']==observed['gpu_model']
  assert d['runtime']['warp']=='1.19.0' and d['runtime']['device']=='cuda:0'
  assert d['blender_build']==observed['blender_build'] and d['python']==observed['python_version']
  from tools.gate.fspt_evidence import python_tree
  assert d['python_tree_sha256']==python_tree(repo/'fluidsim_warp')
  if case=='viewport':assert d['completed_cycles']==50 and len(d['cycles'])==50 and d['maximum_pending_jobs']==1
  if case=='live':assert d['requested_states']==240 and d['requested_soak_seconds']==600 and d['soak']['status']=='VERIFIED' and d['soak']['elapsed_seconds']>=600 and d['soak']['new_states']>=2 and d['soak']['changed_images']>0
  step=3 if case=='viewport' else 4
  assert marker in (OUT/f'step-{step:02}.stdout.log').read_text(errors='replace')
  loaded=json.loads((OUT/case/'loaded-sources.json').read_text())
  assert loaded['modules'] and all(sha(v['path'])==v['sha256'] for v in loaded['modules'].values())
 # Standard uninstall in the same private repository/profile; no regular profile touched.
 runner([str(q.BLENDER),'--command','extension','remove','fluidsim_ci.fluidsim_warp'],wrapper.parent,env=initial_env)
 assert not (repo/'fluidsim_warp').exists()
 qual.check_source(ROOT,frozen)
 qual.atomic_json(OUT/'source-after.json',qual.freeze_source(ROOT))
 save(status='CHECKS_VERIFIED',uninstall_verified=True)
except BaseException:
 save(status='FAILED',error=traceback.format_exc())
finally:
 if lease is not None and active is None:
  try:
   row=cli(['release',lease['id']]);save(lease_released=row)
   assert row['id']==lease['id'] and row['owner_ctime']==lease['owner_ctime'] and row['scope_ctime']==lease['scope_ctime'] and row['state']=='released' and row['verdict']=='clean' and not row['contamination'] and row['gpu_samples']>0 and row['logs']
   if state['status']=='CHECKS_VERIFIED':save(status='VERIFIED')
  except BaseException:save(status='FAILED',lease_release_error=traceback.format_exc())
 files={p.relative_to(OUT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.json','.log','.exr','.png','.npz','.npy','.py'] and not any(x in p.parts for x in ['installed-repository-profile','bootstrap-profile','cuda-cache']) and p.name!='status.json'}
 qual.atomic_json(OUT/'evidence-manifest.json',dict(scope=state['scope'],files=files))
 save(finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
 print(json.dumps(dict(status=state['status'],output=str(OUT),error=state.get('error'),lease_release_error=state.get('lease_release_error'))),flush=True)
 sys.exit(0 if state['status']=='VERIFIED' else 1)
