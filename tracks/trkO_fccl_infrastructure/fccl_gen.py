#!/usr/bin/env python3
"""FCCL (March 2023 report, Appendices Table 1 and text, pp. 7-9) silvicultural systems -> FVS-NE keyword files.
Cycle c starts at year 10*(c-1); treatment years rounded to the nearest decade, ties up (15->20, 25->30, 35->40, 55->60).
Removals are stem proportions (ThinDBH efficiency) as a proxy for the report's volume proportions [ASSUME]. Gap systems are
stand-level proxies of a spatial prescription [ASSUME]. Combined same-cycle removals use 1-(1-a)(1-b).
"""
import os, sys
sys.path.insert(0, os.path.expanduser("~/jobs/mike_scenarios_20261207"))
import gen_scenarios as G
NCYC = 7
PLANT_TPA = 700   # [ASSUME] not stated in the report
def comb(*p):
    r = 1.0
    for x in p: r *= (1 - x)
    return 1 - r
def cut(c, p):
    return G.BBA(c, 0) if p >= 1 else G.DBH(c, 0, 999, 0, round(p, 3))
def build(spec):
    """spec: {cycle: [removal proportions]} plus optional plant cycles"""
    ev = {}
    for c, ps in spec.get("cut", {}).items(): ev[c] = ev.get(c, []) + cut(c, comb(*ps))
    for c in spec.get("plant", []): ev[c] = ev.get(c, []) + G.PLANT(c, [("RS", PLANT_TPA)], "NE")
    return ev
def arms():
    A = {}
    A["NOHARV"] = dict(desc="No_Harvest", ev={}, flags=[("SOURCE", "Table 1: no harvest or management for duration")])
    A["BAU"] = dict(desc="Partial harvest (BAU): 50% yr 0, 50% yr 50", ev=build({"cut": {1: [.5], 6: [.5]}}),
                    flags=[("SOURCE", "Table 1 BAU row"), ("ASSUME", "volume proportion applied as stem proportion")])
    A["CONTCOV"] = dict(desc="Continuous cover: 35% yr 0, 30, 60", ev=build({"cut": {1: [.35], 4: [.35], 7: [.35]}}),
                        flags=[("SOURCE", "Table 1 Cont_Cover row"), ("ASSUME", "volume proportion applied as stem proportion")])
    A["REGSHELT"] = dict(desc="Regular shelterwood: 60% yr 0, OSR yr 10, CT 35% yr 40, 60% yr 60",
                         ev=build({"cut": {1: [.6], 2: [1.0], 5: [.35], 7: [.6]}}),
                         flags=[("SOURCE", "Table 1 RegShelt row"), ("OMITTED", "PCT yr 25 favoring spruce: no FVS-NE removal parameters in report"), ("ASSUME", "stem proportion; fir prioritization at yr 60 not implemented")])
    A["IRRGAP"] = dict(desc="Irregular gap: gaps 20% area every 20 yr, matrix 20% yr 0, matrix CT 35% yr 35 and 55",
                       ev=build({"cut": {1: [.2, .8 * .2], 3: [.2], 5: [.2, .8 * .35], 7: [.2, .8 * .35]}}),
                       flags=[("SOURCE", "Table 1 Irr_Gap row"), ("ASSUME", "stand-level proxy of spatial gap prescription"), ("OMITTED", "gap cleaning yr 15, 35, 55 not separately modeled")])
    A["CCPLANT"] = dict(desc="Clearcut plant: 100% yr 0 + plant, CT 35% yr 25, 100% yr 50 + plant",
                        ev=build({"cut": {1: [1.0], 4: [.35], 6: [1.0]}, "plant": [1, 6]}),
                        flags=[("SOURCE", "Table 1 CC_Plt row"), ("ASSUME", "planting density %d tpa red spruce" % PLANT_TPA), ("OMITTED", "herbicide release")])
    A["CCNAT"] = dict(desc="Clearcut natural regeneration: 100% yr 0 and yr 50", ev=build({"cut": {1: [1.0], 6: [1.0]}}),
                      flags=[("SOURCE", "Table 1 CC_Nat row")])
    return A
def keyfile(stand, arm, A, state="ME", seed=55329):
    k = ["StdIdent", "%s_%s" % (stand, arm), "Database", "DSNIn", "FVS_Data.db", "StandSQL",
         "SELECT * FROM FVS_StandInit WHERE Stand_ID = '%s'" % stand, "EndSQL", "TreeSQL",
         "SELECT * FROM FVS_TreeInit WHERE Stand_ID = '%s'" % stand, "EndSQL",
         "Summary            2", "End",
         G.K("TimeInt", 0, G.TI), G.K("NumCycle", NCYC), G.K("RanNSeed", seed),
         "SpGroup   HW", G.HWGRP, G.calblock("NE", state)]
    for c in sorted(A[arm]["ev"]): k.extend(A[arm]["ev"][c])
    k += ["Process", "Stop"]
    return k
