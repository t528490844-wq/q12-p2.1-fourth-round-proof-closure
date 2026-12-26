import subprocess, time, hashlib, json, os, sys

W = r"C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work/subagents/clav"
script = os.path.join(W, "work", "r2run", "clav_gamma_prototype.py")
log_path = os.path.join(W, "runs", "full_proto_stdout_stderr.log")
meta_path = os.path.join(W, "runs", "full_proto_run_meta.json")

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

env = dict(os.environ)
env["PYTHONDONTWRITEBYTECODE"] = "1"
env["TMP"] = os.path.join(W, "tmp")
env["TEMP"] = os.path.join(W, "tmp")

cmd = [sys.executable, "-I", "-B", "-X", "utf8", script]
t0 = time.time()
timed_out = False
try:
    with open(log_path, "wb") as lf:
        p = subprocess.run(cmd, cwd=os.path.join(W, "work", "r2run"), env=env, stdout=lf, stderr=subprocess.STDOUT, timeout=1000)
    rc = p.returncode
except subprocess.TimeoutExpired as e:
    rc = None
    timed_out = True
dur = time.time() - t0
res_json = os.path.join(W, "work", "r2run", "results", "clav-gamma-prototype-results.json")
meta = {
    "command": cmd,
    "cwd": os.path.join(W, "work", "r2run"),
    "exit_code": rc,
    "timed_out": timed_out,
    "duration_s": round(dur, 4),
    "python_version": sys.version,
    "script_sha256": sha256(script),
    "log_path": log_path,
    "log_sha256": sha256(log_path) if os.path.exists(log_path) else None,
    "result_json_exists": os.path.exists(res_json),
    "result_json_sha256": sha256(res_json) if os.path.exists(res_json) else None,
}
with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)
print(json.dumps(meta, ensure_ascii=False, indent=1))
