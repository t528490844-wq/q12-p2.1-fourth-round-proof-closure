# -*- coding: utf-8 -*-
"""T4 static AST scan + private sandbox dynamic experiments. Never writes to snapshot."""
import os, sys, json, ast, time, hashlib, shutil, subprocess, platform
from collections import Counter

S = r"C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work/readonly_snapshot"
T = os.path.join(S, "t3_full_tree")
W = r"C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work/subagents/matrix/work/sandbox_experiments"
os.makedirs(W, exist_ok=True)
OUT_JSON = r"C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work/subagents/matrix/out/scripts_and_logs/audit_experiments_results.json"
AST_JSON = os.path.join(W, "static_ast_scan.json")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def run_cmd(argv, cwd, timeout=60, env=None):
    t0 = time.time()
    timed_out = False
    rc = None
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        rc = p.returncode
        out, err = p.stdout or "", p.stderr or ""
    except subprocess.TimeoutExpired as e:
        timed_out = True
        out = (e.stdout or "") if isinstance(e.stdout, str) else ((e.stdout or b"").decode("utf-8", "replace"))
        err = (e.stderr or "") if isinstance(e.stderr, str) else ((e.stderr or b"").decode("utf-8", "replace"))
    dur = round(time.time() - t0, 4)
    return {"argv": argv, "cwd": cwd, "timeout_s": timeout, "returncode": rc, "timed_out": timed_out, "duration_s": dur,
            "stdout_tail": out[-1200:], "stderr_tail": err[-1500:]}

results = {"t4_environment": {"python_version": sys.version, "python_executable": sys.executable, "platform": platform.platform(),
                              "node_version": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()},
           "wrapper_experiments": [], "chain_runner_experiment": {}, "head_crash_experiment": {}, "unified_comparator_experiments": {}}

# ---------------- 1. run_single_logged.py experiments in private sandbox ----------------
wrap_root = os.path.join(W, "wrap_root")
logs_dir = os.path.join(wrap_root, "formal-test-execution-logs")
os.makedirs(logs_dir, exist_ok=True)
wrap_src = os.path.join(T, "formal-test-execution-logs", "run_single_logged.py")
wrap_dst = os.path.join(logs_dir, "run_single_logged.py")
shutil.copy2(wrap_src, wrap_dst)
child_cwd = os.path.join(wrap_root, "child_cwd")
os.makedirs(child_cwd, exist_ok=True)

# W1 child exit 7
r = run_cmd([sys.executable, "-B", wrap_dst, "--id", "t4_child_fail7", "--cwd", child_cwd, "--pkg-dir", child_cwd, "--timeout", "30", "--",
             sys.executable, "-B", "-c", "import sys; print('child exiting 7'); sys.exit(7)"], wrap_root)
meta_p = os.path.join(logs_dir, "t4_child_fail7.meta.json")
meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else None
r["meta_exit_code"] = meta.get("exit_code") if meta else None
r["meta_timed_out"] = meta.get("timed_out") if meta else None
r["meta_python_version"] = meta.get("python_version") if meta else None
r["meta_log_sha_match"] = (sha(os.path.join(logs_dir, meta["log_file"])) == meta["log_sha256"]) if meta else False
r["meta_keys"] = sorted(meta.keys()) if meta else []
r["meta_has_input_script_sha"] = bool(meta and any("script" in k and "sha" in k for k in meta))
r["finding_code"] = "WRAPPER_EXIT_0_WHEN_CHILD_EXIT_7"
results["wrapper_experiments"].append(r)

# W2 child timeout 1s (sleep 4)
r = run_cmd([sys.executable, "-B", wrap_dst, "--id", "t4_child_timeout", "--cwd", child_cwd, "--pkg-dir", child_cwd, "--timeout", "1", "--",
             sys.executable, "-B", "-c", "import time; print('sleeping', flush=True); time.sleep(4)"], wrap_root, timeout=30)
meta_p = os.path.join(logs_dir, "t4_child_timeout.meta.json")
meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else None
r["meta_exit_code"] = meta.get("exit_code") if meta else None
r["meta_timed_out"] = meta.get("timed_out") if meta else None
r["finding_code"] = "WRAPPER_EXIT_0_ON_CHILD_TIMEOUT_AND_EXIT_CODE_NONE"
results["wrapper_experiments"].append(r)

# W3 node missing from PATH: child runs & writes marker, then wrapper crashes at node --version BEFORE writing meta
marker = os.path.join(child_cwd, "child_side_effect_marker.txt")
if os.path.exists(marker): os.remove(marker)
clean_env = dict(os.environ)
clean_env["PATH"] = r"C:/Windows/System32"
r = run_cmd([sys.executable, "-B", wrap_dst, "--id", "t4_child_node_missing", "--cwd", child_cwd, "--pkg-dir", child_cwd, "--timeout", "30", "--",
             sys.executable, "-B", "-c", f"open(r'{marker}','w').write('child completed side effect')"], wrap_root, timeout=30, env=clean_env)
meta_p = os.path.join(logs_dir, "t4_child_node_missing.meta.json")
r["child_marker_exists"] = os.path.exists(marker)
r["meta_file_exists"] = os.path.exists(meta_p)
r["finding_code"] = "NODE_VERSION_CALL_UNGUARDED_ORPHANS_CHILD_WITHOUT_META"
results["wrapper_experiments"].append(r)

# ---------------- 2. run_head_fixed_chain.py private sandbox failing child ----------------
chain_root = os.path.join(W, "chain_root")
clogs = os.path.join(chain_root, "formal-test-execution-logs")
hscripts = os.path.join(chain_root, "HEAD-resultant-degree-proof", "scripts")
os.makedirs(clogs, exist_ok=True); os.makedirs(hscripts, exist_ok=True)
shutil.copy2(wrap_src, os.path.join(clogs, "run_single_logged.py"))
chain_src = open(os.path.join(T, "formal-test-execution-logs", "run_head_fixed_chain.py"), encoding="utf-8").read()
import re
chain_mod = re.sub(r"STEPS = \[.*?\n\]\n", 'STEPS = [("T4_CHAIN_FAIL", "t4_fail_step.py", 30)]\n', chain_src, flags=re.S)
assert chain_mod != chain_src
chain_dst = os.path.join(clogs, "run_head_fixed_chain.py")
open(chain_dst, "w", encoding="utf-8", newline="\n").write(chain_mod)
open(os.path.join(hscripts, "t4_fail_step.py"), "w", encoding="utf-8").write("import sys\nprint('intentional chain failure', flush=True)\nsys.exit(3)\n")
cr = run_cmd([sys.executable, "-B", chain_dst], clogs, timeout=60)
ci_p = os.path.join(clogs, "OWNFIX_chain_index.json")
ci = json.load(open(ci_p, encoding="utf-8")) if os.path.exists(ci_p) else None
cr["chain_index_content"] = ci
cr["chain_step_child_exit_code"] = ci[0]["exit_code"] if ci else None
cr["finding_code"] = "CHAIN_RUNNER_EXITS_0_ON_FAILED_STEP_AND_EMPTY_SCRIPT_SHA"
results["chain_runner_experiment"] = cr

# ---------------- 3. HEAD prototype NameError reproduction in private fakeJ layout ----------------
head_root = os.path.join(W, "head_fakeJ", "deliver", "v035", "s151")
er = os.path.join(head_root, "Q12-P2.1-Second-Round-Full-Proof-Attack", "research")
rv = os.path.join(head_root, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS", "10-RESEARCH-VALIDATION")
os.makedirs(er, exist_ok=True); os.makedirs(rv, exist_ok=True)
shutil.copy2(os.path.join(S, "r2_research", "head_kkt_prototype.py"), os.path.join(er, "head_kkt_prototype.py"))
shutil.copy2(os.path.join(S, "r2_research", "xcore.py"), os.path.join(er, "xcore.py"))
for fn in os.listdir(os.path.join(S, "r2_research", "vendor")):
    if fn.endswith(".py"):
        shutil.copy2(os.path.join(S, "r2_research", "vendor", fn), os.path.join(rv, fn))
os.makedirs(os.path.join(rv, "vendor"), exist_ok=True)
for fn in os.listdir(os.path.join(S, "r2_research", "vendor")):
    if fn.endswith(".py"):
        shutil.copy2(os.path.join(S, "r2_research", "vendor", fn), os.path.join(rv, "vendor", fn))
shutil.copy2(os.path.join(S, "r2_prototypes", "q12_exact_prototype.py"), os.path.join(rv, "q12_exact_prototype.py"))
shutil.copytree(os.path.join(S, "r2_prototypes", "vendor_p2"), os.path.join(rv, "vendor_p2"), dirs_exist_ok=True)
hv = os.path.join(rv, "vendor")
# q12_exact_prototype looks for vendor next to itself -> place vendor_p2 as rv/vendor too (overwrite same hashes mostly, keep record)
shutil.rmtree(hv)
shutil.copytree(os.path.join(S, "r2_prototypes", "vendor_p2"), hv)
for fn in os.listdir(os.path.join(S, "r2_research", "vendor")):
    if fn.endswith(".py") and not os.path.exists(os.path.join(hv, fn)):
        shutil.copy2(os.path.join(S, "r2_research", "vendor", fn), os.path.join(hv, fn))

hr = run_cmd([sys.executable, "-B", "-X", "utf8", "head_kkt_prototype.py"], er, timeout=120)
hr["script_sha256"] = sha(os.path.join(er, "head_kkt_prototype.py"))
hr["script_unmodified_from_r2_research"] = (hr["script_sha256"] == sha(os.path.join(S, "r2_research", "head_kkt_prototype.py")))
hr["result_json_created"] = os.path.exists(os.path.join(er, "results", "head-kkt-prototype-results.json"))
hr["line_122_source"] = open(os.path.join(er, "head_kkt_prototype.py"), encoding="utf-8").read().splitlines()[121].strip()
results["head_crash_experiment"] = hr

# ---------------- 4. unified_comparator_spec_verify.py clean / -O / mutated schema / -O ----------------
uc_root = os.path.join(W, "ucmp_root")
spec_dir = os.path.join(uc_root, "spec")
usdir = os.path.join(spec_dir, "scripts")
proj_q12 = os.path.join(uc_root, "project", "q12")
os.makedirs(usdir, exist_ok=True); os.makedirs(proj_q12, exist_ok=True)
uc_orig = open(os.path.join(T, "strict-iff-comparator-unified-spec", "scripts", "unified_comparator_spec_verify.py"), encoding="utf-8").read()
uc_mod = "\n".join((('J_PROJECT = r"' + os.path.join(uc_root, "project").replace(chr(92), chr(92)*2) + '"') if l.startswith("J_PROJECT =") else l) for l in uc_orig.splitlines())
assert uc_mod != uc_orig, "J_PROJECT line replace failed"
uc_dst = os.path.join(usdir, "unified_comparator_spec_verify.py")
open(uc_dst, "w", encoding="utf-8", newline="\n").write(uc_mod)
uc_out = os.path.join(spec_dir, "unified-comparator-verification.json")
uc_schema = os.path.join(spec_dir, "part-exact-sdf-certificate.schema.json")
fjq = os.path.join(T, "formal-test-execution-logs", "sandbox", "fakeJ", "q12")
shutil.copy2(os.path.join(fjq, "ruleVersion.js"), os.path.join(proj_q12, "ruleVersion.js"))
shutil.copy2(os.path.join(fjq, "hash.js"), os.path.join(proj_q12, "hash.js"))
schema_orig_bytes = open(os.path.join(T, "strict-iff-comparator-unified-spec", "part-exact-sdf-certificate.schema.json"), "rb").read()

uc_res = {"original_script_sha256": sha(os.path.join(T, "strict-iff-comparator-unified-spec", "scripts", "unified_comparator_spec_verify.py")),
          "patched_script_sha256": sha(uc_dst), "patch_note": "Only J_PROJECT constant changed to private sandbox project/q12; ruleVersion.js & hash.js copied unmodified from T3 fakeJ sandbox (ruleVersion sha verified 8e32cc76...).", "runs": []}

for tag, opt, mutate in [
    ("C1_normal_clean", False, False),
    ("C2_python_O_clean", True, False),
    ("C3_normal_mutated_schema_extraProps", False, True),
    ("C4_python_O_mutated_schema_extraProps", True, True),
]:
    if os.path.exists(uc_out): os.remove(uc_out)
    if mutate:
        sc = json.loads(schema_orig_bytes.decode("utf-8"))
        sc["additionalProperties"] = True  # top-level only: extra_proof_kind_field mutant becomes schema-accepted
        open(uc_schema, "w", encoding="utf-8", newline="\n").write(json.dumps(sc, ensure_ascii=False, indent=2))
    else:
        open(uc_schema, "wb").write(schema_orig_bytes)
    argv = [sys.executable, "-O" if opt else "-B", uc_dst]
    r = run_cmd(argv, usdir, timeout=120)
    j = json.load(open(uc_out, encoding="utf-8")) if os.path.exists(uc_out) else None
    extra = None
    if j:
        muts = (j.get("checks", {}).get("schema_validation_and_negative_mutations", {}) or {}).get("mutant_results", [])
        for m in muts:
            if m.get("mutation") == "extra_proof_kind_field":
                extra = m
    r["case_tag"] = tag
    r["python_flag"] = "-O" if opt else "-B"
    r["schema_mutated_additionalProperties_true"] = mutate
    r["output_json_exists"] = j is not None
    r["output_all_ok"] = j.get("all_ok") if j else None
    r["output_extra_proof_kind_mutant"] = extra
    r["output_json_sha256"] = sha(uc_out) if os.path.exists(uc_out) else None
    r["assertions_effective_count_estimate"] = 0 if opt else "nonzero (AST Assert nodes active)"
    uc_res["runs"].append(r)
# restore clean schema in sandbox
open(uc_schema, "wb").write(schema_orig_bytes)
results["unified_comparator_experiments"] = uc_res

# ---------------- 5. Accurate AST static scan across snapshot .py files ----------------
py_files = []
for root in [os.path.join(S, "r2_research"), os.path.join(S, "r2_prototypes"), T]:
    for dp, ds, fs in os.walk(root):
        if os.path.basename(dp) == "__pycache__": continue
        for f in fs:
            if f.endswith(".py"): py_files.append(os.path.join(dp, f))
py_files = sorted(set(py_files))

ast_findings = []
syntax_errors = []
sys_exit_0_locs = []
bare_assert_counts = {}
total_asserts = 0
total_py = 0

def get_line(lines, n):
    return lines[n - 1].strip()[:220] if 1 <= n <= len(lines) else ""

for p in py_files:
    rel = os.path.relpath(p, S).replace(chr(92), "/")
    src = open(p, encoding="utf-8", errors="replace").read()
    lines = src.splitlines()
    try:
        tree = ast.parse(src, filename=rel)
    except SyntaxError as e:
        syntax_errors.append({"file": rel, "line": e.lineno, "msg": str(e)})
        continue
    total_py += 1
    # seeded RNG variable tracking
    seeded_vars = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == "random.Random":
            if len(n.value.args) >= 1:
                for t in n.targets:
                    if isinstance(t, ast.Name): seeded_vars.add(t.id)
            else:
                for t in n.targets:
                    if isinstance(t, ast.Name): seeded_vars.discard(t.id)
                ast_findings.append({"kind": "unseeded_Random_instance", "file": rel, "line": n.lineno, "snippet": get_line(lines, n.lineno)})
    nassert = 0
    for n in ast.walk(tree):
        if isinstance(n, ast.Assert):
            nassert += 1
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) in ("sys.exit", "exit", "SystemExit"):
            a0 = n.value.args[0] if n.value.args else (n.value if n.value.args == [] else None)
            if isinstance(n.value, ast.Call) and n.value.args and isinstance(n.value.args[0], ast.Constant) and n.value.args[0].value == 0:
                sys_exit_0_locs.append({"file": rel, "line": n.lineno, "snippet": get_line(lines, n.lineno)})
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "SystemExit":
            pass
        if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and ast.unparse(n.exc.func) == "SystemExit":
            if n.exc.args and isinstance(n.exc.args[0], ast.Constant) and n.exc.args[0].value == 0:
                sys_exit_0_locs.append({"file": rel, "line": n.lineno, "snippet": get_line(lines, n.lineno)})
        if isinstance(n, ast.Call):
            fstr = ast.unparse(n.func)
            if fstr in ("random.random", "random.uniform", "random.randint", "random.randrange", "random.choice", "random.shuffle", "random.sample", "random.getrandbits"):
                ast_findings.append({"kind": "unseeded_module_random_call", "file": rel, "line": n.lineno, "func": fstr, "snippet": get_line(lines, n.lineno)})
            if "." in fstr:
                base, meth = fstr.rsplit(".", 1)
                if base.isidentifier() and meth in ("random", "uniform", "randint", "randrange", "choice", "shuffle", "sample", "getrandbits"):
                    if base not in seeded_vars and base != "self":
                        # only flag if base named rng/random_gen or unknown (exclude obvious math objects like rng seeded via global)
                        if base in ("rng", "rnd", "random_gen"):
                            ast_findings.append({"kind": "rng_method_on_nontracked_var_check_manually", "file": rel, "line": n.lineno, "var": base, "snippet": get_line(lines, n.lineno)})
        if isinstance(n, ast.ExceptHandler):
            if len(n.body) == 1 and isinstance(n.body[0], ast.Pass):
                ast_findings.append({"kind": "except_pass", "file": rel, "line": n.lineno, "exc_type": ast.unparse(n.type) if n.type else "bare", "snippet": get_line(lines, n.lineno), "context": [l.strip() for l in lines[max(0, n.lineno - 2):n.lineno + 2]]})
            elif len(n.body) == 1 and isinstance(n.body[0], ast.Return) and isinstance(n.body[0].value, ast.Constant) and n.body[0].value.value in (True, 0, "OK", "PASS"):
                ast_findings.append({"kind": "except_return_constant_pass", "file": rel, "line": n.lineno, "snippet": get_line(lines, n.lineno)})
    bare_assert_counts[rel] = nassert
    total_asserts += nassert

# Specific target AST checks on prototype files
qp_path = os.path.join(S, "r2_prototypes", "q12_exact_prototype.py")
te_path = os.path.join(S, "r2_prototypes", "vendor_p2", "torso_exact.py")
def analyze_func(path, funcname):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == funcname:
            tries = sum(1 for n in ast.walk(node) if isinstance(n, ast.Try))
            loads = [n.lineno for n in ast.walk(node) if isinstance(n, ast.Name) and n.id == "point_roots" and isinstance(n.ctx, ast.Load)]
            stores = [n.lineno for n in ast.walk(node) if isinstance(n, ast.Name) and n.id == "point_roots" and isinstance(n.ctx, ast.Store)]
            return {"file": os.path.relpath(path, S), "func": funcname, "def_lineno": node.lineno, "ast_Try_count": tries,
                    "point_roots_Load_lines": sorted(loads), "point_roots_Store_lines": sorted(stores)}
    return None
specific = {
    "torso_near_ast": analyze_func(qp_path, "torso_near"),
    "torso_lateral_candidates_ast": analyze_func(te_path, "torso_lateral_candidates"),
    "torso_lateral_candidates_func_lineno_expected": 1162,
}

ast_summary = {"total_py_files_parsed": total_py, "syntax_errors": syntax_errors, "total_bare_assert_nodes": total_asserts,
               "explicit_exit_0_occurrences": sys_exit_0_locs, "top_scripts_by_assert_count": sorted(bare_assert_counts.items(), key=lambda x: -x[1])[:15],
               "findings_by_kind": dict(Counter(f["kind"] for f in ast_findings)), "specific_prototype_ast": specific}
json.dump({"summary": ast_summary, "findings": ast_findings}, open(AST_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
results["static_ast_summary"] = ast_summary
results["ast_full_scan_json"] = AST_JSON
results["ast_full_scan_sha256"] = sha(AST_JSON)

# Source snippet extracts with exact line numbers for report
def lines_slice(rel, a, b):
    p = os.path.join(S, rel)
    ls = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return [{"line": i, "code": ls[i - 1]} for i in range(a, min(b, len(ls)) + 1)]

results["source_line_snippets"] = {
    "run_single_logged_45_55_and_78_90": lines_slice("t3_full_tree/formal-test-execution-logs/run_single_logged.py", 45, 55) + lines_slice("t3_full_tree/formal-test-execution-logs/run_single_logged.py", 78, 90),
    "run_head_fixed_chain_14_25": lines_slice("t3_full_tree/formal-test-execution-logs/run_head_fixed_chain.py", 14, 25),
    "q12_exact_prototype_seam_1154_1167": lines_slice("r2_prototypes/q12_exact_prototype.py", 1154, 1167),
    "q12_exact_prototype_top_cmp0_1044_1050": lines_slice("r2_prototypes/q12_exact_prototype.py", 1044, 1050),
    "torso_exact_denom_1234_1239": lines_slice("r2_prototypes/vendor_p2/torso_exact.py", 1234, 1239),
    "torso_exact_pointr_1314_1342": lines_slice("r2_prototypes/vendor_p2/torso_exact.py", 1314, 1342),
    "torso_exact_skip_continue_1358_1365": lines_slice("r2_prototypes/vendor_p2/torso_exact.py", 1358, 1365),
    "torso_exact_default_OK_1168_1175": lines_slice("r2_prototypes/vendor_p2/torso_exact.py", 1168, 1175),
    "exact_frustum_101pts_164_170": lines_slice("r2_research/vendor/exact_frustum.py", 164, 170),
    "head_kkt_ry_118_124": lines_slice("r2_research/head_kkt_prototype.py", 118, 124),
    "unified_comparator_hardcode_all_ok": lines_slice("t3_full_tree/strict-iff-comparator-unified-spec/scripts/unified_comparator_spec_verify.py", 818, 833),
    "boundary_suite_global_ev_bool_644_652": lines_slice("t3_full_tree/counterexamples-and-boundary-suite/scripts/boundary_suite_tests.py", 644, 652),
    "torso_witness_dead_loop_58_68": lines_slice("t3_full_tree/TORSO-proof-closure/scripts/torso_phantom_seam_single_witness.py", 58, 68),
}

json.dump(results, open(OUT_JSON, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
print("WROTE", OUT_JSON)
print("W1 child exit 7 -> wrapper rc", results["wrapper_experiments"][0]["returncode"], "meta exit", results["wrapper_experiments"][0]["meta_exit_code"])
print("W2 timeout -> wrapper rc", results["wrapper_experiments"][1]["returncode"], "meta", results["wrapper_experiments"][1]["meta_exit_code"], results["wrapper_experiments"][1]["meta_timed_out"])
print("W3 node missing -> wrapper rc", results["wrapper_experiments"][2]["returncode"], "child marker", results["wrapper_experiments"][2]["child_marker_exists"], "meta exists", results["wrapper_experiments"][2]["meta_file_exists"])
print("chain rc", results["chain_runner_experiment"]["returncode"], "step exit", results["chain_runner_experiment"]["chain_step_child_exit_code"], "chain index", results["chain_runner_experiment"]["chain_index_content"])
print("head crash rc", results["head_crash_experiment"]["returncode"], "stderr tail:", results["head_crash_experiment"]["stderr_tail"].strip().splitlines()[-1])
for r in results["unified_comparator_experiments"]["runs"]:
    print(r["case_tag"], "rc=", r["returncode"], "all_ok=", r["output_all_ok"], "extra_mutant=", r["output_extra_proof_kind_mutant"], "err_last=", (r["stderr_tail"].strip().splitlines() or [""])[-1])
print("AST summary:", ast_summary["total_py_files_parsed"], ast_summary["total_bare_assert_nodes"], ast_summary["findings_by_kind"], specific)
