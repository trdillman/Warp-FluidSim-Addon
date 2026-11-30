import json,os,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path("E:/fsptsub-20261130")
OUT=Path("E:/Codex/FluidSim-FSPT-20261130/normal-production-c042026")
assert not OUT.exists();OUT.mkdir()
status=OUT/"status.json"
def save(**values):
 record.update(values)
 stage=status.with_suffix(".pending")
 stage.write_text(json.dumps(record,indent=2)+"\n")
 stage.replace(status)
record=dict(status="WAITING_FOR_OWN_LIVE_RUN",owner="codex:6b0d5175-1688-83ea-9837-cccdeb189036",source_sha="c04202628c8729b15a7ae85fbaac8d47aa50a823",started_at=datetime.now(timezone.utc).isoformat())
save()
prior=OUT.parent/"subscriptions-c042026/status.json"
deadline=time.monotonic()+1500
while True:
 r=json.loads(prior.read_text())
 if r.get("status")!="RUNNING":break
 assert time.monotonic()<deadline,"Prior owned Live run did not terminate"
 time.sleep(5)
record["prior_live_status"]=r
tmp=OUT/"temp";tmp.mkdir()
cuda=OUT/"cuda-cache";cuda.mkdir()
env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp),TMPDIR=str(tmp),CUDA_CACHE_PATH=str(cuda))
command=[sys.executable,"-B",str(ROOT/"artifacts/fspt-p0/run_exclusive_full_gate_session.py"),"--head",record["source_sha"],"--deadline-utc",(datetime.now(timezone.utc)+timedelta(hours=2)).isoformat(),"--provenance",str(OUT.parent/"reviewed-provenance-c042026.json")]
(OUT/"ownership.json").write_text(json.dumps(dict(path=str(OUT),project="FluidSim FSPT",owner=record["owner"],run_id=OUT.name,source_sha=record["source_sha"],state="active",logical_budget_bytes=1073741824,expiry="2026-12-02T00:00:00Z",active_lease="normal exclusive BGATE acquisition",protected_evidence=True,retention_reason="Full production command receipts and failure evidence"),indent=2))
with (OUT/"stdout.txt").open("xb") as out,(OUT/"stderr.txt").open("xb") as err:
 p=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
 save(status="RUNNING",command=command,pid=p.pid)
 p.wait(timeout=7500)
save(status="FINISHED",returncode=p.returncode,finished_at=datetime.now(timezone.utc).isoformat())
