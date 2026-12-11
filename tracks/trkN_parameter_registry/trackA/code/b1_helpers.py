import csv, hashlib, os, re
COLS = ["model","model_version","state","arm","scenario","parameter_group","parameter","value","value_type","unit","status","default_value","interval_lower","interval_upper","interval_type","n_fit","fit_data","derivation","detail_file","source_file","source_host","source_md5","extracted_on","notes"]
H = "/home/aaron"
PME = H + "/perseus_me"; RC = PME + "/ncasi_rc"; CODE = PME + "/code"
OUT = H + "/jobs/param_registry_20261211/trackA"
TODAY = "2026-12-11"
STATES = ["ME","NH","VT","MI","WI","MN"]
rows = []; inventory = {}
_md5c = {}
def md5(p):
    if p not in _md5c:
        h = hashlib.md5()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1<<20), b""): h.update(b)
        _md5c[p] = h.hexdigest()
    return _md5c[p]
def used(p, host="firebreather", m=None):
    m = m or md5(p); inventory[p] = (host, m); return m
def add(model, ver, state, arm, scen, grp, par, val, vt, unit, status, src, host="firebreather", smd5=None, default="", lo="", hi="", itype="", n="", fit="", deriv="", detail="", notes=""):
    smd5 = smd5 or (used(src) if host == "firebreather" else "")
    if host != "firebreather" and smd5: inventory[src] = (host, smd5)
    assert "—" not in str(notes)+str(deriv)+str(val), "em dash"
    rows.append(dict(model=model, model_version=ver, state=state, arm=arm, scenario=scen, parameter_group=grp, parameter=par, value=str(val), value_type=vt, unit=unit, status=status, default_value=str(default), interval_lower=str(lo), interval_upper=str(hi), interval_type=itype, n_fit=str(n), fit_data=fit, derivation=deriv, detail_file=detail, source_file=src, source_host=host, source_md5=smd5, extracted_on=TODAY, notes=notes))
def write():
    with open(OUT + "/rows_trackA.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL); w.writeheader()
        for r in rows:
            assert set(r) == set(COLS); w.writerow(r)
