#!/usr/bin/env python3
"""FCCL arms on the Maine frame (Mike Premer inputs/ME, recalibrated FVS-NE build 9c99ff1, FFE off). Usage: run_fccl_me.py [--max-stands N] [--workers W]"""
import os, sys, csv, sqlite3, subprocess, time, argparse
from multiprocessing import Pool
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE)
import fccl_gen as F
MIKE = os.path.expanduser("~/jobs/mike_scenarios_20261207/inputs/ME")
FVS = os.path.expanduser("~/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSne")
F3A_M3HA = 0.0699726; BA_M2HA = 0.229568; TPA_HA = 2.47105
def work(a):
    st, cover, owner = a
    wd = os.path.join(BASE, "work_me", "p%d" % os.getpid()); os.makedirs(wd, exist_ok=True)
    d = os.path.join(wd, "FVS_Data.db")
    if not os.path.exists(d): os.symlink(os.path.join(MIKE, "FVS_Data.db"), d)
    A = F.arms(); rows, log = [], []
    for arm in A:
        p = os.path.join(wd, "FVSOut.db")
        if os.path.exists(p): os.remove(p)
        open(os.path.join(wd, "k.key"), "w").write("\n".join(F.keyfile(st, arm, A)) + "\n")
        r = subprocess.run([FVS, "--keywordfile=k.key"], cwd=wd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        txt = open(os.path.join(wd, "k.out")).read() if os.path.exists(os.path.join(wd, "k.out")) else r.stdout
        nerr = sum(1 for l in txt.splitlines() if " ERROR" in l and "FVS" in l); n = 0
        if os.path.exists(p):
            o = sqlite3.connect(p); y0 = None; by = {}
            for (y, rc, age, tpa, ba, tcu, rtcu) in o.execute("select Year,RmvCode,Age,Tpa,BA,TCuFt,RTCuFt from FVS_Summary2 where StandID=? order by Year,RmvCode", ("%s_%s" % (st, arm),)):
                by.setdefault(int(y), {})[rc] = (age, tpa or 0, ba or 0, tcu or 0, rtcu or 0)
            o.close(); ys = sorted(by); y0 = ys[0]
            for y in ys:
                d_ = by[y]; post = d_.get(2) or d_.get(0)
                if post is None: continue
                rm = d_.get(1); n += 1
                rows.append([st, cover, owner, arm, y - y0, post[0], round(post[1] * TPA_HA, 1), round(post[2] * BA_M2HA, 2), round(post[3] * F3A_M3HA, 1), round((rm[4] if rm else 0) * F3A_M3HA, 1)])
        log.append([st, arm, r.returncode, nerr, n])
    return rows, log
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--max-stands", type=int); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    fr = list(csv.DictReader(open(os.path.join(MIKE, "frame.csv"))))
    if a.max_stands: fr = fr[:a.max_stands]
    tasks = [(r["STAND_ID"], r["cover_code"], r["owner"]) for r in fr]
    out = os.path.join(BASE, "out_me" + a.tag); os.makedirs(out, exist_ok=True)
    fl = open(os.path.join(out, "fccl_arms_ME_long.csv"), "w", newline=""); wl = csv.writer(fl)
    wl.writerow(["stand_id", "cover_code", "owner", "arm", "t_yr", "age_yr", "tpa_ha_post", "ba_m2ha_post", "vol_total_m3ha_post", "removed_vol_total_m3ha"])
    fg = open(os.path.join(out, "fccl_runlog_ME.csv"), "w", newline=""); wg = csv.writer(fg); wg.writerow(["stand_id", "arm", "rc", "n_error_lines", "n_rows"])
    t0 = time.time(); n = 0
    with Pool(a.workers) as pool:
        for rows, log in pool.imap_unordered(work, tasks, chunksize=2):
            wl.writerows(rows); wg.writerows(log); n += 1
            if n % 100 == 0: fl.flush(); fg.flush(); print("stands", n, "of", len(tasks), "elapsed_s", round(time.time() - t0), flush=True)
    fl.close(); fg.close()
    with open(os.path.join(out, "fccl_arm_flags.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["arm", "description", "kind", "note"])
        for k, v in F.arms().items():
            for (kind, note) in v["flags"]: w.writerow([k, v["desc"], kind, note])
    print("DONE stands", n, "elapsed_s", round(time.time() - t0)); print("done")
