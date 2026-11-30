import importlib.util,json,os,sys,time
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path("E:/fsptsubpkg-20261130")
BASE=Path("E:/Codex/FluidSim-FSPT-20261130")
STATUS=BASE/"package-c042026-controller-status.json"
assert not STATUS.exists()
record=dict(status="WAITING_FOR_OWN_NORMAL_GATE",source_sha="c04202628c8729b15a7ae85fbaac8d47aa50a823",root=str(ROOT))
def save(**values):
 record.update(values);pending=STATUS.with_suffix(".pending");pending.write_text(json.dumps(record,indent=2));pending.replace(STATUS)
save()
deadline=time.monotonic()+8000
while True:
 p=BASE/"normal-production-c042026/status.json"
 if p.exists() and json.loads(p.read_text()).get("status")=="FINISHED":break
 assert time.monotonic()<deadline,"Normal production controller did not terminate"
 time.sleep(5)
temp=BASE/"packaging-controller-c042026-temp";temp.mkdir()
os.environ.update(TEMP=str(temp),TMP=str(temp),TMPDIR=str(temp))
sys.path.insert(0,str(ROOT))
from tools.gate.qualification import freeze_source
f=freeze_source(ROOT)
assert f["git_head"]==record["source_sha"] and f["source_fingerprint"]=="ae9681e56663b09ccfb3ab3966321c3462bfab43558f9cd5211636ea5d7d7eff" and f["verifier_fingerprint"]=="5aa17b47664e47868bf69e8aab1afa749d1142ef84f05acb136c98e1c6eafe62"
output=BASE/"package-c042026"
ownership=dict(path=str(output),project="FluidSim FSPT",owner="codex:6b0d5175-1688-83ea-9837-cccdeb189036",run_id=output.name,source_sha=f["git_head"],state="active",logical_budget_bytes=2147483648,expiry=(datetime.now(timezone.utc)+timedelta(hours=2)).isoformat(),active_lease="automatic BGATE CPU-only package children",retention_reason="Archives, source parity and fresh installed generic smoke",protected_evidence=True)
(BASE/"package-c042026.ownership.json").write_text(json.dumps(ownership,indent=2))
spec=importlib.util.spec_from_file_location("packaging",ROOT/"artifacts/fspt-p0/run_provisional_packaging.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.HEAD=f["git_head"];m.SOURCE=f["source_fingerprint"];m.VERIFIER=f["verifier_fingerprint"];m.SESSION="codex:6b0d5175-1688-83ea-9837-cccdeb189036"
sys.argv=[str(m.__file__),"--output",str(output),"--deadline-utc",(datetime.now(timezone.utc)+timedelta(minutes=20)).isoformat()]
save(status="RUNNING",source_fingerprint=f["source_fingerprint"],verifier_fingerprint=f["verifier_fingerprint"])
result=m.main()
save(status="FINISHED",returncode=result,finished_at=datetime.now(timezone.utc).isoformat())
