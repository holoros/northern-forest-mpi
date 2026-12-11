import os, re, json, csv, hashlib, glob, subprocess, io
import pandas as pd
T = '/home/aaron/jobs/param_registry_20261211/trackB'; S = T + '/_src'
M = '/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208'
Y = '/users/PUOM0008/crsfaaron/yield_curves_conus'
TODAY = '2026-12-11'
COLS = ['model','model_version','state','arm','scenario','parameter_group','parameter','value','value_type','unit','status','default_value','interval_lower','interval_upper','interval_type','n_fit','fit_data','derivation','detail_file','source_file','source_host','source_md5','extracted_on','notes']
ROWS = []; INV = {}
LD = 'LANDIS_TGZ'
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
MAP = [
 (S + '/cem/', M + '/cem/', 'cardinal'),
 (S + '/out/', M + '/out/', 'cardinal'),
 (S + '/repo/', M + '/repo/', 'cardinal'),
 (S + '/scripts/', M + '/scripts/', 'cardinal'),
 (S + '/runs/', M + '/runs/', 'cardinal'),
 (S + '/ld_me/derive/ME_', '/fs/scratch/PUOM0008/crsfaaron/landis2/states/ME/inputs/', 'cardinal'),
 (S + '/ld_me/derive/derive_check', '/fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s44/landis_me_promote/out/derive_check', 'cardinal'),
 (S + '/ld_me/', M + '/runs/trkB_me_ld/engines/landis/', 'cardinal'),
 (S + '/fc/config/', Y + '/config/', 'cardinal'),
 (S + '/fc/canonical/', Y + '/canonical/', 'cardinal'),
 (S + '/fc/fia_mgmt_shares', '/users/PUOM0008/crsfaaron/zenodo_staging/perseus-yield-curves/zenodo_upload/fia_mgmt_shares', 'cardinal'),
 (S + '/fc/', Y + '/', 'cardinal'),
 (S + '/aidb/', '/users/PUOM0008/crsfaaron/cbm_states/states/ME/data/processed/', 'cardinal'),
 (S + '/trackB_', M + '/trackB_', 'cardinal'),
 (S + '/landis_tgz/', '/home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/', 'firebreather'),
 (S + '/gh/', 'github:holoros/', 'github'),
]
AIDBMD5 = {}
def orig(local):
    if local.startswith('AIDB:'):
        st = local[5:]
        return AIDBMD5[st][0], 'cardinal', AIDBMD5[st][2]
    if not local.startswith(S + '/'):
        return local, 'firebreather', md5(local)
    for pre, po, host in MAP:
        if local.startswith(pre):
            o = po + local[len(pre):]
            if host == 'github':
                o = 'github:holoros/' + local[len(S + '/gh/'):].replace('__', '/', 1).replace('__', '/')
            if local.endswith('runlog_extract.txt'):
                m = re.search(r'### md5 run.log\n(\w+)', open(local).read())
                return os.path.dirname(o) + '/run.log', host, m.group(1)
            return o, host, md5(local)
    raise SystemExit('no mapping for ' + local)
def fmt(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if hasattr(v, 'item'): v = v.item()
    if isinstance(v, float):
        if v != v: return ''
        return repr(v)
    return str(v)
def R(model, ver, state, arm, scen, grp, par, val, vt, unit, status, src, deriv='', default='', lo='', hi='', it='', nfit='', fitdata='', detail='', notes=''):
    o, h, m = orig(src)
    INV[o] = (h, m, src)
    ROWS.append(dict(model=model, model_version=ver, state=state, arm=arm, scenario=scen, parameter_group=grp, parameter=par, value=fmt(val), value_type=vt, unit=unit, status=status,
        default_value=fmt(default) if default != '' else '', interval_lower=fmt(lo) if lo != '' else '', interval_upper=fmt(hi) if hi != '' else '', interval_type=it, n_fit=fmt(nfit) if nfit != '' else '',
        fit_data=fitdata, derivation=deriv, detail_file=detail, source_file=o, source_host=h, source_md5=m, extracted_on=TODAY, notes=notes))
def NR(model, ver, state, arm, scen, grp, par, vt, unit, src, notes, deriv=''):
    R(model, ver, state, arm, scen, grp, par, '', vt, unit, 'not_recorded', src, deriv=deriv, notes=notes)
def ssh(cmd):
    return subprocess.run(['ssh', 'cardinal', cmd], capture_output=True, text=True).stdout
def write_detail(name, df):
    df.to_csv(T + '/' + name, index=False)
    return name
STATES = ['ME', 'NH', 'VT', 'MI', 'WI', 'MN']
