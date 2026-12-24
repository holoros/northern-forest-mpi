#!/usr/bin/env python3
"""CEM v3 rescore, 22 Dec 2026. Imports ns_score.py UNCHANGED and swaps only the CEM run root (runs/cem -> runs/cem_v3) in the overlay;
work dir moved off the shared score_work. Same seed (20261103), 1,000 draws, rule sets, bases and views as the registered scorer.
usage: score_cem_v3.py ST   (aggregates only; output to jobs/cem_v3_score_20261222/out/ST)"""
import importlib.util, os, sys
from pathlib import Path
H = Path.home(); J = H / "jobs/cem_v3_score_20261222"
sp = importlib.util.spec_from_file_location("ns_score", H / "perseus_me/tracks/multistate/tools/ncasi_states/ns_score.py")
NS = importlib.util.module_from_spec(sp); sp.loader.exec_module(NS)
_orig = NS.overlay
def overlay(st, root, fvs_arm=None, landis_b25=True):
    r = Path(_orig(st, root, fvs_arm, landis_b25))
    c = r / "cem"
    assert c.is_symlink() and c.resolve() == (NS.TR / "cem").resolve(), "cem slot not as expected"
    c.unlink(); c.symlink_to(NS.TR / "cem_v3")
    return r
NS.overlay = overlay
NS.NS = J   # work dir -> J/restricted/score_work/ST
st = sys.argv[1].upper()
sys.argv = ["ns_score.py", st, str(J / "out" / st)]
NS.main()
