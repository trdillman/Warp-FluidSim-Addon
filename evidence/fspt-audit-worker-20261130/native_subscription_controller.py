import importlib.util,json,os,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path("E:/fsptsub-20261130")
OUT=Path("E:/Codex/FluidSim-FSPT-20261130/subscriptions-c042026")
sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location("q",ROOT/"artifacts/fspt-p2/qualify_bridge.py")
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
from tools.gate.qualification import freeze_source
assert not OUT.exists()
OUT.mkdir()
q.write(OUT/"ownership.json",dict(path=str(OUT),project="FluidSim FSPT",owner="codex:6b0d5175-1688-83ea-9837-cccdeb189036",run_id=OUT.name,source_sha="c04202628c8729b15a7ae85fbaac8d47aa50a823",state="active",logical_budget_bytes=1073741824,expiry="2026-12-02T00:00:00Z",active_lease="pending exclusive admission",retention_reason="Independent audit experiment and failure evidence",protected_evidence=True))
before=freeze_source(ROOT)
assert before["git_head"]=="c04202628c8729b15a7ae85fbaac8d47aa50a823"
q.write(OUT/"source-before.json",before)
runtime=q.pin_runtime()
record=dict(status="RUNNING",runtime=runtime,source_sha=before["git_head"],scope="CPU and experimental audit verifier; product performance not qualified")
q.write(OUT/"status.json",record)
try:
 env=q.base_env(OUT/"profile")
 env["CUDA_CACHE_PATH"]=str(OUT/"cuda-cache")
 env["WARP_CACHE_PATH"]=str(OUT/"warp-cache")
 env["TEMP"]=env["TMP"]=str(OUT/"temp");(OUT/"temp").mkdir()
 cpu=dict(env,CUDA_VISIBLE_DEVICES="-1",FLUIDSIM_TEST_DEVICE="cpu")
 with (OUT/"cpu.stdout.txt").open("xb") as out,(OUT/"cpu.stderr.txt").open("xb") as err:
  result=subprocess.run([str(q.PYTHON),"-m","pytest","-q","tests/render/test_fspt_rna_subscription_lifetime.py","tests/render/test_fspt_orphan_lifecycle.py","tests/render/test_fspt_engine_boundary.py","tests/render/test_fspt_final_engine_transitions.py","tests/render/test_fspt_async_live_contract.py"],cwd=ROOT,env=cpu,stdout=out,stderr=err,timeout=240)
 record["cpu_exit"]=result.returncode
 q.write(OUT/"status.json",record)
 assert result.returncode==0,"Windows CPU regressions failed"
 review_path=OUT.parent/"reviewed-provenance-c042026.json"
 until=time.monotonic()+600
 while not review_path.exists():
  assert time.monotonic()<until,"Independent input review not ready"
  time.sleep(5)
 record["reviewed_provenance_sha256"]=q.digest(review_path)
 env["BGATE_SESSION"]="codex:6b0d5175-1688-83ea-9837-cccdeb189036"
 env.pop("FLUIDSIM_FSPT_DEVICE_SURFACE",None)
 bgate=Path(os.environ["LOCALAPPDATA"])/"blender-gate/bin/bgate.exe"
 command=[str(bgate),"run","--class","exclusive","--local","--session",env["BGATE_SESSION"],"--wait","300","--max-seconds","1230","--owner","FluidSim FSPT","--label","FSPT RNA subscription retirement c042026","--report",str(OUT/"lease.json"),"--blender",str(q.BLENDER),"--","--python-use-system-env","--factory-startup","--python-exit-code","1","--python",str(ROOT/"tests/acceptance/blender_fspt_async_live_acceptance.py"),"--","--json-out",str(OUT/"acceptance.json"),"--addon-root",str(ROOT),"--blend",str(ROOT/"demos/dam_break.blend"),"--states","240","--soak-seconds","600","--deadline","1200","--audit-worker"]
 record["command"]=command;q.write(OUT/"status.json",record)
 with (OUT/"stdout.txt").open("xb") as out,(OUT/"stderr.txt").open("xb") as err:
  p=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
  record["bgate_pid"]=p.pid;q.write(OUT/"status.json",record)
  p.wait(timeout=1600)
 record["returncode"]=p.returncode
 record["status"]="ADMISSION_BLOCKED" if p.returncode==75 else ("FINISHED" if p.returncode==0 else "FAILED")
except BaseException:
 record.update(status="FAILED",error=traceback.format_exc())
finally:
 after=freeze_source(ROOT);q.write(OUT/"source-after.json",after)
 record["unchanged_inputs"]=before==after
 record["finished_at"]=q.now();q.write(OUT/"status.json",record)
