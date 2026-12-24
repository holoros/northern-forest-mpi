"""Hindcast chains per horizon as the scorer builds them (A._ensure_obs), per state. Counts only. usage: horizon_counts.py ST [ST ...]"""
import sys, os, json, importlib.util
from pathlib import Path
H = Path.home(); WT = H / "perseus_me/tracks/multistate"
sp = importlib.util.spec_from_file_location("ns_score", WT / "tools/ncasi_states/ns_score.py")
NS = importlib.util.module_from_spec(sp); sp.loader.exec_module(NS)
out = {}
for st in [s.upper() for s in sys.argv[1:]]:
    work = H / "jobs/ncasi_fig2_cemv3_20261224/_hz" / st; work.mkdir(parents=True, exist_ok=True)
    b = NS.load(st, NS.overlay(st, work / "ov", None, True), NS.SEED, lambda s: None)
    try:
        ch = b["chains"]; out[st] = {h: int(len(ch[h]["ids"])) for h in ch if not str(h).startswith("_")}
    except Exception as ex:
        out[st] = repr(ex)[:200]
    print(st, out[st], "min_chains", NS.R.DEFAULT_OPT.get("min_chains"), flush=True)
json.dump(out, open(H / "jobs/ncasi_fig2_cemv3_20261224/horizon_counts.json", "w"), indent=1)
