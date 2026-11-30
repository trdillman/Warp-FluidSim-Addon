from pathlib import Path
import contextlib,datetime,hashlib,importlib.util,json,os,shutil,subprocess,sys,time,traceback
BASE=Path('E:/Codex/FluidSim-FSPT-20261130');ROOT=Path('E:/fsptsubpkg-20261130');SOURCE=Path('E:/fsptsub-20261130')
FULL=BASE/'installed-live-c042026-20261130T203017Z';OLD=BASE/'installed-gui-c042026-20261130T201900Z'
assert json.loads((FULL/'status.json').read_text())['status'] not in ['RUNNING','ADMITTED','PREFLIGHT']
OUT=BASE/'continuation-closeout-20261130';OUT.mkdir(exist_ok=False)
sys.path.insert(0,str(ROOT))
from tools.gate import qualification as qual
from tools.release.build_extension import _blender_process_environment
from tools.storage_hygiene.integration import policy,emit_configs
spec=importlib.util.spec_from_file_location('qbridge',SOURCE/'artifacts/fspt-p2/qualify_bridge.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
state=dict(status='RUNNING',scope='Only owned private-install cleanup, preserved generated demos, source observations and end-task telemetry',steps=[])
save=lambda **v:(state.update(v),qual.atomic_json(OUT/'status.json',state))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
save()
try:
 for prior in [OLD,FULL]:
  installed=prior/'installed-repository/fluidsim_warp'
  if not installed.exists():
   state['steps'].append(dict(root=str(prior),uninstall='ALREADY_ABSENT'));save();continue
  assert prior.parent==BASE and (prior/'package-parity.json').is_file()
  parity=json.loads((prior/'package-parity.json').read_text())
  files=dict(parity['python_members'],**parity['demo_members'])
  assert all(sha(installed/n)==h for n,h in files.items())
  env=_blender_process_environment(q.base_env(OUT/'bootstrap'),profile_dir=prior/'installed-repository-profile')
  env['BGATE_SESSION']='agent:fspt-private-cleanup-20261130';env['FLUIDSIM_CI_REPOSITORY']=str(prior/'installed-repository')
  command=[str(q.BLENDER),'--command','extension','remove','fluidsim_ci.fluidsim_warp']
  log=OUT/(prior.name+'-uninstall.log')
  with log.open('xb') as stream:
   p=subprocess.Popen(command,cwd=OUT,env=env,stdin=subprocess.DEVNULL,stdout=stream,stderr=stream)
   try:p.wait(timeout=180)
   finally:
    if p.poll() is None:
     subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=stream,stderr=stream,timeout=30,check=True);p.wait(timeout=30)
  assert p.returncode==0 and not installed.exists()
  rec=dict(root=str(prior),uninstall='VERIFIED',returncode=p.returncode,log=str(log),log_sha256=sha(log),source_matching_pre_uninstall_python_and_demos=len(files))
  qual.atomic_json(prior/'uninstall-after-run.json',rec);state['steps'].append(rec);save()
 # Preserve generated files from the interrupted normal gate before restoring
 # only those two owned generated tracked inputs in the isolated test checkout.
 preserved=BASE/'resume-production-20261130T200042Z/preserved-generated-demos-after-run';preserved.mkdir(exist_ok=False)
 records={}
 for name in ['demos/crown_splash.blend','demos/dam_break.blend']:
  p=SOURCE/name;original=subprocess.check_output(['git','-C',str(SOURCE),'show','HEAD:'+name]);current=p.read_bytes()
  if current!=original:
   dest=preserved/p.name;dest.write_bytes(current);assert sha(dest)==hashlib.sha256(current).hexdigest()
   records[name]=dict(preserved=str(dest),preserved_sha256=sha(dest),restored_sha256=hashlib.sha256(original).hexdigest());p.write_bytes(original)
 qual.atomic_json(preserved/'manifest.json',records)
 state['generated_demo_restoration']=records
 for label,root in [('qualification_source',SOURCE),('installed_test_source',ROOT)]:
  f=qual.freeze_source(root);assert f['git_head']=='c04202628c8729b15a7ae85fbaac8d47aa50a823'
  assert f['source_fingerprint']=='ae9681e56663b09ccfb3ab3966321c3462bfab43558f9cd5211636ea5d7d7eff'
  assert f['verifier_fingerprint']=='5aa17b47664e47868bf69e8aab1afa749d1142ef84f05acb136c98e1c6eafe62'
  qual.atomic_json(OUT/(label+'-freeze.json'),f)
 c=Path('C:/Users/Tyler/projects/fluidsim-fspt-20261125')
 state['canonical_checkout']=dict(head=subprocess.check_output(['git','-C',str(c),'rev-parse','HEAD'],text=True).strip(),tracked_changes=subprocess.check_output(['git','-C',str(c),'diff','--name-only','HEAD'],text=True).strip())
 with (OUT/'native-end-task-storage.log').open('w') as stream,contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):
  assert emit_configs([('liquid',policy(ROOT,default=True))],'end-task')
 state['disk_free_bytes']={drive:shutil.disk_usage(drive).free for drive in ['C:/','E:/']}
 for name in ['runtime-recovery-20261130','resume-production-20261130T200042Z','installed-gpu-c042026-20261130T201526Z','installed-gui-c042026-20261130T201900Z','live-identity-diagnostic-20261130T202737Z','installed-live-c042026-20261130T203017Z']:
  meta=BASE/(name+'.ownership.json')
  if not meta.exists():continue
  backup=meta.with_suffix('.initial.json')
  if not backup.exists():shutil.copy2(meta,backup)
  d=json.loads(meta.read_text());d.update(state='retained',active_lease=None,completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),retention_reason='Protected qualification/failure originals and restorable recovery; no deletion authorized')
  qual.atomic_json(meta,d)
 save(status='VERIFIED',finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
except BaseException:save(status='FAILED',error=traceback.format_exc())
print(json.dumps(state),flush=True)
