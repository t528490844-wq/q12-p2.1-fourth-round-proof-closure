# -*- coding: utf-8 -*-
"""T4 §10 compliant isolated subprocess runner.

Rules implemented:
- Each task_id gets its OWN fresh directory tree: work/, tmp/, out/, logs/, home/.
- Refuses to reuse an existing task run directory (historical runs never overwritten).
- Verifies declared read-only input SHA-256 BEFORE and AFTER the child run.
- Records real child exit code, timed_out, wall duration, exact command, environment.
- Runner itself exits with a NON-ZERO exit code on child failure or timeout
  (never the T3 wrapper-always-exit-0 defect).
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time

WROOT = r"C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t4_isolated_work"
RUNS = os.path.join(WROOT, "runs")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_tree_files(root):
    out = {}
    if not os.path.exists(root):
        return out
    for r, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace("\\", "/")
            try:
                out[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
            except OSError as e:
                out[rel] = {"error": str(e)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-id", required=True)
    ap.add_argument("--script", required=True, help="Absolute path to python script (read-only input)")
    ap.add_argument("--script-args", nargs="*", default=[])
    ap.add_argument("--lib-files", nargs="*", default=[],
                    help="Helper .py modules to copy into private work dir and verify by SHA before/after")
    ap.add_argument("--inputs-json", required=True, help="JSON file: list of {path, sha256} read-only inputs")
    ap.add_argument("--timeout-s", type=float, default=600.0)
    ap.add_argument("--seed", default="20261226")
    ap.add_argument("--require-all-ok", action="store_true",
                    help="Also require out/result.json all_ok==True (or stdout JSON all_ok)")
    args = ap.parse_args()

    run_dir = os.path.join(RUNS, args.task_id)
    if os.path.exists(run_dir):
        print("REFUSING to overwrite existing run dir: " + run_dir, file=sys.stderr)
        return 97
    for sub in ("work", "tmp", "out", "logs", "home"):
        os.makedirs(os.path.join(run_dir, sub), exist_ok=False)

    # Copy script into task-private work copy (so task only executes its own copy, original untouched)
    priv_script = os.path.join(run_dir, "work", os.path.basename(args.script))
    shutil.copyfile(args.script, priv_script)
    script_sha = sha256_file(args.script)
    extra_lib_inputs = []
    for lf in args.lib_files:
        dst_lf = os.path.join(run_dir, "work", os.path.basename(lf))
        shutil.copyfile(lf, dst_lf)
        extra_lib_inputs.append({"path": lf, "sha256": sha256_file(lf), "role": "lib_module"})

    with open(args.inputs_json, "r", encoding="utf-8") as f:
        declared_inputs = json.load(f)
    # Always include script itself as a declared input
    declared_inputs = list(declared_inputs) + [{"path": args.script, "sha256": script_sha, "role": "main_script"}] + extra_lib_inputs

    input_pre = []
    for it in declared_inputs:
        p, exp = it["path"], it["sha256"].lower()
        act = sha256_file(p) if os.path.exists(p) else None
        input_pre.append({"path": p, "expected_sha256": exp, "actual_sha256_pre": act, "ok_pre": act == exp})

    out_dir = os.path.join(run_dir, "out")
    tmp_dir = os.path.join(run_dir, "tmp")
    log_dir = os.path.join(run_dir, "logs")
    out_before = snapshot_tree_files(out_dir)

    env = dict(os.environ)
    env["TMP"] = tmp_dir
    env["TEMP"] = tmp_dir
    env["TMPDIR"] = tmp_dir
    env["HOME"] = os.path.join(run_dir, "home")
    env["USERPROFILE"] = os.path.join(run_dir, "home")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONHASHSEED"] = str(args.seed)
    env["T4_TASK_DIR"] = run_dir
    env["T4_TASK_OUT"] = out_dir
    env["T4_TASK_TMP"] = tmp_dir

    cmd = [sys.executable, "-X", "utf8", "-I", "-B", priv_script] + list(args.script_args)
    t0 = time.perf_counter()
    start_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    timed_out = False
    exception_text = None
    with open(os.path.join(log_dir, "stdout.log"), "wb") as fo, open(os.path.join(log_dir, "stderr.log"), "wb") as fe:
        proc = subprocess.Popen(cmd, cwd=os.path.join(run_dir, "work"), env=env, stdout=fo, stderr=fe)
        try:
            rc = proc.wait(timeout=args.timeout_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
                else:
                    proc.kill()
            except Exception as e:
                exception_text = "kill error: %r" % (e,)
            try:
                proc.wait(timeout=15)
            except Exception as e:
                exception_text = (exception_text or "") + " wait after kill error: %r" % (e,)
            rc = proc.returncode
    t1 = time.perf_counter()
    end_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    input_post = []
    for row in input_pre:
        p = row["path"]
        act = sha256_file(p) if os.path.exists(p) else None
        input_post.append({"path": p, "actual_sha256_post": act, "unchanged_after_run": act == row["actual_sha256_pre"] and act == row["expected_sha256"]})

    out_after = snapshot_tree_files(out_dir)
    tmp_files = snapshot_tree_files(tmp_dir)
    created_in_out = sorted(set(out_after.keys()) - set(out_before.keys()))

    all_ok_val = None
    result_json_path = os.path.join(out_dir, "result.json")
    if os.path.exists(result_json_path):
        try:
            with open(result_json_path, "r", encoding="utf-8") as rf:
                rj = json.load(rf)
            all_ok_val = rj.get("all_ok")
        except Exception as e:
            all_ok_val = "PARSE_ERROR:%s" % e

    runner_ok = (rc == 0 and not timed_out and
                 all(r["ok_pre"] for r in input_pre) and
                 all(r["unchanged_after_run"] for r in input_post))
    if args.require_all_ok:
        runner_ok = runner_ok and (all_ok_val is True)

    meta = {
        "schema": "q12-t4-isolated-execution-meta/v1",
        "task_id": args.task_id,
        "run_dir": run_dir,
        "command": cmd,
        "private_script_sha256": sha256_file(priv_script),
        "cwd": os.path.join(run_dir, "work"),
        "tmp_dir": tmp_dir,
        "out_dir": out_dir,
        "log_dir": log_dir,
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": sys.platform,
        "start_utc": start_utc,
        "end_utc": end_utc,
        "wall_duration_s": round(t1 - t0, 6),
        "exit_code": rc,
        "timed_out": timed_out,
        "timeout_s": args.timeout_s,
        "exception_text": exception_text,
        "seed": args.seed,
        "env_overrides": {k: env[k] for k in ("TMP", "TEMP", "TMPDIR", "HOME", "USERPROFILE", "PYTHONDONTWRITEBYTECODE", "PYTHONHASHSEED")},
        "wrapper_exit_semantics": "nonzero iff child failed/timed_out/input changed/all_ok check failed (NEVER unconditional 0)",
        "inputs_pre": input_pre,
        "inputs_post": input_post,
        "input_sha_all_verified": runner_ok or (all(r["ok_pre"] for r in input_pre) and all(r["unchanged_after_run"] for r in input_post)),
        "out_files_created": [{ "rel": k, **out_after[k]} for k in created_in_out],
        "tmp_files_left_count": len(tmp_files),
        "result_json_all_ok": all_ok_val,
        "runner_all_ok": runner_ok,
    }
    mp = os.path.join(run_dir, "meta.json")
    with open(mp, "w", encoding="utf-8", newline="\n") as mf:
        json.dump(meta, mf, ensure_ascii=False, indent=2)
    print(json.dumps({"task_id": args.task_id, "exit_code": rc, "timed_out": timed_out,
                      "wall_duration_s": meta["wall_duration_s"], "result_json_all_ok": all_ok_val,
                      "runner_all_ok": runner_ok}, ensure_ascii=False))
    return 0 if runner_ok else 1


if __name__ == "__main__":
    sys.exit(main())
