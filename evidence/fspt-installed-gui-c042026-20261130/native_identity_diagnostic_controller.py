from pathlib import Path
import datetime,importlib.util,json,os,subprocess,sys,time,traceback
BASE=Path('E:/Codex/FluidSim-FSPT-20261130');PRIOR=BASE/'installed-gui-c042026-20261130T201900Z'
ROOT=Path('E:/fsptsubpkg-20261130');OUT=BASE/('live-identity-diagnostic-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));OUT.mkdir()
sys.path.insert(0,str(ROOT))
from tools.gate import qualification as qual
from tools.release.build_extension import _blender_process_environment
spec=importlib.util.spec_from_file_location('qbridge',Path('E:/fsptsub-20261130/artifacts/fspt-p2/qualify_bridge.py'));q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
BGATE=Path(os.environ['LOCALAPPDATA'])/'blender-gate/bin/bgate.exe';SESSION='agent:fspt-installed-identity-diagnostic'
state=dict(status='PREFLIGHT',scope='Diagnostic only: retain fixed-key failure locals; not acceptance, performance or installed qualification',prior=str(PRIOR),steps=[]);lease=None;p=None;n=0
save=lambda **v:(state.update(v),qual.atomic_json(OUT/'status.json',state))
def cli(args):
 global n
 n+=1;r=subprocess.run([str(BGATE),*args],capture_output=True,timeout=150);(OUT/f'broker-{n:03}.json').write_bytes(r.stdout);(OUT/f'broker-{n:03}.stderr.log').write_bytes(r.stderr);assert r.returncode==0;return json.loads(r.stdout.decode('utf-8-sig'))
def check(row):
 assert row['owner_pid']==os.getpid() and row['scope_pid']==os.getpid() and row['session']==SESSION and row['cls']=='exclusive' and row['state']=='active' and not row['contamination']
 if lease:assert all(row[k]==lease[k] for k in ['id','owner_ctime','scope_ctime','granted'])
 return row
save();print('OUTPUT',OUT,flush=True)
(OUT.with_suffix('.ownership.json')).write_text(json.dumps(dict(path=str(OUT),project='FluidSim FSPT',owner=SESSION,run_id=OUT.name,source_sha='c04202628c8729b15a7ae85fbaac8d47aa50a823',state='active',logical_budget_bytes=1073741824,expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=1)).isoformat(),active_lease='normal exclusive BGATE',protected_evidence=True,retention_reason='Failed fixed-key diagnostic and raw observations'),indent=2))
try:
 frozen=qual.freeze_source(ROOT);qual.atomic_json(OUT/'source-before.json',frozen);q.pin_runtime()
 wrapper=(PRIOR/'installed_acceptance.py').read_text()
 wrapper=wrapper.replace("assert package==(OUT/'installed-repository/fluidsim_warp').resolve(),package", "assert package==Path(os.environ['FSPT_INSTALLED_ROOT']).resolve(),package")
 wrapper=wrapper.replace("'--soak-seconds','600','--deadline','1800'", "'--soak-seconds','0','--deadline','300'")
 wrapper=wrapper.replace("runpy.run_path(str(script),run_name='__main__')",'''spec=importlib.util.spec_from_file_location('installed_live_diagnostic',script)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
original=module.reference.LiveAcceptance.accept_live
def retain_failure(instance):
 try:return original(instance)
 except AssertionError as exc:
  tb=exc.__traceback__;row=None
  while tb is not None:
   if tb.tb_frame.f_code.co_name=='accept_live':row=tb.tb_frame.f_locals.get('row')
   tb=tb.tb_next
  scene=instance.scene;space=instance.area.spaces.active
  info=dict(reason=str(exc),accepted_frames=len(instance.report['frames']),failed_row=row,prior_row=instance.report['frames'][-1] if instance.report['frames'] else None,area_size=[instance.area.width,instance.area.height],region_size=[[r.type,r.width,r.height] for r in instance.area.regions],camera_zoom=space.region_3d.view_camera_zoom,camera_offset=list(space.region_3d.view_camera_offset),camera_perspective=space.region_3d.view_perspective,scene_camera_matrix=[list(v) for v in scene.camera.matrix_world],render_resolution=[scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage],viewport_scale=scene.fspt.resolution_percentage)
  (OUT/'fixed-key-failure.json').write_text(json.dumps(info,indent=2,default=str)+'\\n')
  raise
module.reference.LiveAcceptance.accept_live=retain_failure
module.main()''')
 (OUT/'diagnostic.py').write_text(wrapper)
 env=_blender_process_environment(q.base_env(OUT/'unused-bootstrap'),profile_dir=PRIOR/'installed-repository-profile')
 env.update(BGATE_SESSION=SESSION,FSPT_SOURCE_ROOT=str(ROOT),FSPT_OUTPUT=str(OUT),FSPT_INSTALL_CASE='live',FSPT_ACCEPT_SCRIPT='blender_fspt_async_live_acceptance.py',FSPT_INSTALLED_ROOT=str(PRIOR/'installed-repository/fluidsim_warp'),FLUIDSIM_WARP_WHEEL=str(q.WHEEL),BLENDER_SHA256=q.BLENDER_SHA,FSPT_PYTHON=str(q.PYTHON),FSPT_PYTHON_SHA=q.PYTHON_SHA,FSPT_WHEEL_SHA=q.WHEEL_SHA,CUDA_CACHE_PATH=str(PRIOR/'cuda-cache'))
 lease=cli(['acquire','--class','exclusive','--holder-pid',str(os.getpid()),'--scope-pid',str(os.getpid()),'--session',SESSION,'--ttl','120','--wait','120','--max-seconds','420','--owner','FluidSim FSPT','--label','FSPT fixed identity diagnostic only']);check(lease);save(lease_acquired=lease)
 command=[str(q.BLENDER),'--offline-mode','--python-exit-code','1','--python',str(OUT/'diagnostic.py')]
 with (OUT/'stdout.log').open('xb') as stdout,(OUT/'stderr.log').open('xb') as stderr:
  p=subprocess.Popen(command,cwd=OUT,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr);save(status='RUNNING',pid=p.pid,command=command)
  deadline=time.monotonic()+330;renew=time.monotonic()+10
  while p.poll() is None:
   assert time.monotonic()<deadline,'Owned diagnostic timeout'
   if time.monotonic()>renew:save(lease_observed=check(cli(['renew',lease['id']])));renew=time.monotonic()+10
   time.sleep(1)
  save(status='DIAGNOSTIC_FINISHED',returncode=p.returncode)
 qual.check_source(ROOT,frozen);qual.atomic_json(OUT/'source-after.json',qual.freeze_source(ROOT))
except BaseException:save(status='FAILED',error=traceback.format_exc())
finally:
 if p is not None and p.poll() is None:
  subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,timeout=30,check=True);p.wait(timeout=30)
 if lease is not None:
  try:save(lease_released=cli(['release',lease['id']]))
  except BaseException:save(lease_release_error=traceback.format_exc())
 save(finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat());print(json.dumps(dict(status=state["status"],output=str(OUT),returncode=state.get("returncode"),error=state.get("error"))),flush=True)
