#!/usr/bin/env python3
"""Track C runner. One state, one scenario (NOH = no harvest; HCM2 = 2.0 pct/yr harvest choice schedule), one arm (recal | default).
Reuses the six-state grid machinery (same FVS binaries, same recalibration block, TimeInt 10, 11 cycles, FFE off). Resumable via ledger.
Usage: run_scen.py ST SCEN ARM [--workers N] [--max-stands N]"""
import argparse, csv, os, sqlite3, subprocess, sys, time, re, collections
from multiprocessing import Pool
MB = os.path.expanduser("~/jobs/mike_scenarios_20261207"); sys.path.insert(0, MB)
import gen_scenarios as G
from gen_scenarios import K, NC, TI, HWGRP
HERE = os.environ.get("TC_HERE", os.path.dirname(os.path.abspath(__file__)))
BIN = {"NE": os.path.expanduser("~/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSne"), "LS": os.path.expanduser("~/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSls")}
VARIANT = {"ME": "NE", "NH": "NE", "VT": "NE", "MI": "LS", "WI": "LS", "MN": "LS"}
F3A_M3HA = 0.0699726; BA_M2HA = 0.229568; TPA_HA = 2.47105; FT_M = 0.3048; IN_CM = 2.54
HDR = ["state", "arm", "scenario", "stand_id", "year", "t_yr", "age_yr", "tpa_ha_post", "ba_m2ha_pre", "ba_m2ha_post", "qmd_cm_post", "tophtm_post", "sdi_post",
       "vol_total_m3ha_pre", "vol_total_m3ha_post", "vol_merch_m3ha_post", "removed_tpa_ha", "removed_vol_total_m3ha", "removed_vol_merch_m3ha", "removed_bdft_ac"]

def keyfile(stand, ident, variant, state, arm, events, seed=55329):
    k = ["StdIdent", ident, "Database", "DSNIn", "FVS_Data.db", "StandSQL", "SELECT * FROM FVS_StandInit WHERE Stand_ID = '%s'" % stand, "EndSQL", "TreeSQL",
         "SELECT * FROM FVS_TreeInit WHERE Stand_ID = '%s'" % stand, "EndSQL", "Summary            2", "End",
         K("TimeInt", 0, TI), K("NumCycle", NC + 1), K("RanNSeed", seed), "SpGroup   HW", HWGRP]
    if arm == "recal": k.append(G.calblock(variant, state))
    for (c, eff) in events: k.append(K("ThinDBH", c, 5.0, 999, eff, 0))
    k += ["Process", "Stop"]; return k

def z(v): return 0.0 if v is None else v

def work(a):
    st, variant, stand, scen, arm, events, wdir, dbpath = a
    wdir = "%s_p%d" % (wdir, os.getpid()); os.makedirs(wdir, exist_ok=True)
    dst = os.path.join(wdir, "FVS_Data.db")
    if not os.path.exists(dst): os.symlink(dbpath, dst)
    for f in ("FVSOut.db", "k.out", "k.key"):
        p = os.path.join(wdir, f)
        if os.path.exists(p): os.remove(p)
    ident = "%s_%s_%s" % (stand, scen, arm)
    open(os.path.join(wdir, "k.key"), "w").write("\n".join(keyfile(stand, ident, variant, st, arm, events)) + "\n")
    t0 = time.time()
    p = subprocess.run([BIN[variant], "--keywordfile=k.key"], cwd=wdir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    dt = time.time() - t0
    txt = open(os.path.join(wdir, "k.out")).read() if os.path.exists(os.path.join(wdir, "k.out")) else p.stdout
    nerr = sum(1 for l in txt.splitlines() if re.search(r"FVS\d+ +ERROR", l))
    rows = []; n = 0
    if os.path.exists(os.path.join(wdir, "FVSOut.db")):
        c = sqlite3.connect(os.path.join(wdir, "FVSOut.db")); by = collections.OrderedDict()
        for (y, rc, age, tpa, ba, sdi, th, qmd, tcu, mcu, rtpa, rtcu, rmcu, rbf) in c.execute(
                "select Year,RmvCode,Age,Tpa,BA,SDI,TopHt,QMD,TCuFt,MCuFt,RTpa,RTCuFt,RMCuFt,RBdFt from FVS_Summary2 where StandID=? order by Year,RmvCode", (ident,)):
            d = by.setdefault(int(y), {})
            if rc in (0, 1): d["pre"] = (ba, tcu)
            if rc in (0, 2): d["post"] = (age, tpa, ba, sdi, th, qmd, tcu, mcu)
            if rc == 1: d["rm"] = (rtpa, rtcu, rmcu, rbf)
        c.close()
        for y, d in by.items():
            if "post" not in d or y > 2100: continue
            age, tpa, ba, sdi, th, qmd, tcu, mcu = [z(v) for v in d["post"]]; pre = tuple(z(v) for v in d.get("pre", (ba, tcu)))
            rm = tuple(z(v) for v in d.get("rm", (0.0, 0.0, 0.0, 0.0)))
            rows.append([st, arm, scen, stand, y, y - 2000, age, round(tpa * TPA_HA, 1), round(pre[0] * BA_M2HA, 2), round(ba * BA_M2HA, 2), round(qmd * IN_CM, 1), round(th * FT_M, 1), sdi,
                         round(pre[1] * F3A_M3HA, 1), round(tcu * F3A_M3HA, 1), round(mcu * F3A_M3HA, 1), round(rm[0] * TPA_HA, 1), round(rm[1] * F3A_M3HA, 1), round(rm[2] * F3A_M3HA, 1), round(rm[3], 0)]); n += 1
    return stand, rows, [st, arm, scen, stand, p.returncode, nerr, n, round(dt, 2)]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("st"); ap.add_argument("scen"); ap.add_argument("arm"); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--max-stands", type=int)
    a = ap.parse_args(); st, scen, arm = a.st, a.scen, a.arm; variant = VARIANT[st]
    IN = os.path.join(MB, "inputs", st); OUT = os.path.join(HERE, "out", scen + "_" + arm, st); os.makedirs(OUT, exist_ok=True)
    fr = list(csv.DictReader(open(os.path.join(IN, "frame.csv"))))
    if a.max_stands: fr = fr[:a.max_stands]
    sched = collections.defaultdict(list)
    if scen != "NOH":
        for r in csv.DictReader(open(os.path.join(HERE, "schedule_%s.csv" % st))):
            sched[r["STAND_ID"]].append((int(r["cycle"]), float(r["eff"])))
    lpath = os.path.join(OUT, "ledger.txt"); done = set(open(lpath).read().split()) if os.path.exists(lpath) else set()
    lp = os.path.join(OUT, "long_%s.csv" % st); new = not os.path.exists(lp); fl = open(lp, "a", newline=""); wl = csv.writer(fl)
    if new: wl.writerow(HDR)
    rp = os.path.join(OUT, "runlog_%s.csv" % st); newr = not os.path.exists(rp); fr_ = open(rp, "a", newline=""); wr = csv.writer(fr_)
    if newr: wr.writerow(["state", "arm", "scenario", "stand_id", "rc", "n_error_lines", "n_summary_rows", "sec"])
    led = open(lpath, "a")
    tasks = [(st, variant, r["STAND_ID"], scen, arm, sorted(sched.get(r["STAND_ID"], [])), os.path.join(HERE, "work", scen + "_" + arm, st), os.path.join(IN, "FVS_Data.db")) for r in fr if r["STAND_ID"] not in done]
    t0 = time.time(); n = 0
    with Pool(a.workers) as pool:
        for stand, rows, log in pool.imap_unordered(work, tasks, chunksize=2):
            wl.writerows(rows); wr.writerow(log); fl.flush(); fr_.flush(); led.write(stand + "\n"); led.flush(); n += 1
            if n % 100 == 0: print(st, scen, arm, "stands", n, "of", len(tasks), "elapsed_s", round(time.time() - t0), flush=True)
    print(st, scen, arm, "DONE stands", n, "elapsed_s", round(time.time() - t0), flush=True)
