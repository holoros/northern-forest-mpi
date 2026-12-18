"""fig1_scorecard_v4 = v3 (kept, unchanged) + one post hoc ME row, FVS-ACD 14.3 A0, from me_state/acd143/release/a2/a2_mpi_row_a.json (v2.3 stack, common basis, C5 net view).
Ensembles and every other row are untouched. Checks: MPI recomputed from pillar points with weights .30 .20 .20 .15 .15; v3 rows identical."""
import pandas as pd, json, os, hashlib
H=os.path.expanduser('~/perseus_me'); D=f'{H}/tracks/ncasi_ms/data'
j=json.load(open(f'{H}/me_state/acd143/release/a2/a2_mpi_row_a.json'))
p=j['pillars']['common basis']; c=[x for x in j['c5'] if x['view']=='common basis'][0]
v3=pd.read_csv(f'{D}/fig1_scorecard_v3.csv')
mpi=c['MPI_C5_for_P4']
chk=0.30*p['P1']+0.20*p['P2']+0.20*p['P3']+0.15*c['C5_points']+0.15*p['P5']
assert abs(chk-mpi)<1e-6,(chk,mpi)
g='A' if mpi>=85 else 'B' if mpi>=70 else 'C' if mpi>=55 else 'D' if mpi>=40 else 'F'
r={k:None for k in v3.columns}
r.update(state='ME',variant='NE',model='acd143',role='member',is_ensemble=False,in_headline_scorecard=False,scorecard_status='scored',MPI=mpi,lo95=c['MPI_C5_lo95'],hi95=c['MPI_C5_hi95'],grade=g,tier=1,coverage=1.0,pillars_evaluated='P1,P2,P3,P4,P5',
 P1=p['P1'],P1_lo95=None,P1_hi95=None,P2=p['P2'],P3=p['P3'],P4_C5net=c['C5_points'],P4_C5net_lo95=c['C5_lo95'],P4_C5net_hi95=c['C5_hi95'],P5=p['P5'],rule_set='a',basis='common basis',view='c5_net',
 notes='post hoc; v2.3 stack (assemble23/ext23x, A2 to A3), not multistate r4; same stack gives acd141 43.68, so not comparable with the acd141 row here (37.07); not in E_state; P1 to P3 and P5 intervals not carried',
 source='acd143 a2_mpi_row_a.json (md5 %s)'%hashlib.md5(open(f'{H}/me_state/acd143/release/a2/a2_mpi_row_a.json','rb').read()).hexdigest())
v4=pd.concat([v3,pd.DataFrame([r])],ignore_index=True)
assert v4.iloc[:len(v3)].equals(v3)
v4.to_csv(f'{D}/fig1_scorecard_v4.csv',index=False)
pd.DataFrame([dict(change='added',row='ME NE acd143',MPI=mpi,grade=g,why='Aaron 2026-12-18: use 14.3 (no 14.4 exists); post hoc, outside headline and E_state'),
              dict(change='changed',row='none',MPI=None,grade=None,why='all 74 v3 rows identical'),
              dict(change='removed',row='none',MPI=None,grade=None,why='nothing dropped')]).to_csv(f'{D}/fig1_scorecard_v4_diff.csv',index=False)
print(len(v3),len(v4),round(mpi,3),g,round(chk,6))
