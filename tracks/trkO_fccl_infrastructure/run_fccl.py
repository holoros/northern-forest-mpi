#!/usr/bin/env python3
import os, sys, csv, sqlite3, subprocess, shutil, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fccl_gen as F
BASE = os.path.dirname(os.path.abspath(__file__))
FVS = os.path.expanduser("~/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSne")
SRC = os.path.expanduser("~/jobs/fvs_ffe_check_20261203/data/FVS_Data.db")
W = os.path.join(BASE, "work"); os.makedirs(W, exist_ok=True)
shutil.copy(SRC, os.path.join(W, "FVS_Data.db"))
c = sqlite3.connect(os.path.join(W, "FVS_Data.db"))
stands = [r[0] for r in c.execute("select STAND_ID from FVS_StandInit where STAND_ID like 'ME%' order by 1")]; c.close()
A = F.arms(); rows, log = [], []; t0 = time.time()
for st in stands:
    for arm in A:
        for f in ("FVSOut.db",):
            p = os.path.join(W, f)
            if os.path.exists(p): os.remove(p)
        kf = os.path.join(W, "%s_%s.key" % (st, arm)); open(kf, "w").write("\n".join(F.keyfile(st, arm, A)) + "\n")
        r = subprocess.run([FVS, "--keywordfile=" + os.path.basename(kf)], cwd=W, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        n = 0
        if os.path.exists(os.path.join(W, "FVSOut.db")):
            o = sqlite3.connect(os.path.join(W, "FVSOut.db"))
            for (y, rc, age, tpa, ba, tcu, rtcu) in o.execute("select Year,RmvCode,Age,Tpa,BA,TCuFt,RTCuFt from FVS_Summary2 where StandID=? order by Year,RmvCode", ("%s_%s" % (st, arm),)):
                rows.append([st, arm, y, rc, age, tpa, ba, tcu, rtcu]); n += 1
            o.close()
        log.append([st, arm, r.returncode, n])
with open(os.path.join(BASE, "fccl_infra_summary.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["stand", "arm", "year", "rmv_code", "age", "tpa", "ba_ft2ac", "tcuft_ac", "removed_tcuft_ac"]); w.writerows(rows)
with open(os.path.join(BASE, "fccl_infra_runlog.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["stand", "arm", "rc", "n_rows"]); w.writerows(log)
with open(os.path.join(BASE, "fccl_infra_flags.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["arm", "kind", "note"]); [w.writerow([a, k, n]) for a in A for (k, n) in A[a]["flags"]]
print("runs", len(log), "rc0", sum(1 for x in log if x[2] == 0), "with_rows", sum(1 for x in log if x[3] > 0), "wall_s", round(time.time() - t0, 1))
print("done")
