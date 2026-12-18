#!/usr/bin/env python3
"""Measured computational/human-label cost table for Phase 5.24 selection methods."""
from __future__ import annotations
import csv, json, statistics, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; W=ROOT/'phase5_24'; P523=ROOT/'phase5_23'
CIDS=['S0_bm02','S0_b00','S0_bp02','S0_bp04','S0_bp06','S0_bp08','S1_bm02','S1_b00','S1_bp02','S1_bp04','S1_bp06','S1_bp08']
OLD_MAP={'S0_b00':'frozen','S1_b00':'g2','S0_bp04':'g3','S1_bp04':'g4'}
OUT=W/'07_candidate_selection'

def summary(vals):
    a=np.array([float(x) for x in vals if x is not None and np.isfinite(x)])
    if len(a)==0: return None
    return {'n':int(len(a)),'mean':float(a.mean()),'median':float(np.median(a)),'p95':float(np.quantile(a,0.95)),'sum':float(a.sum())}

def main():
    t0=time.time()
    # measured per-recording metric analysis wall times
    enc_wall=[]; tf_wall=[]
    for r in csv.DictReader(open(W/'05_datasets/PRIMARY_COHORT_2048.csv',encoding='utf-8')):
        eid=r['exp_id']
        p=W/'06_decoder_metrics/encoder'/f'{eid}.json'
        if p.exists(): enc_wall.append(float(json.loads(p.read_text()).get('wall_s',0.0)))
        p=W/'06_decoder_metrics/teacher_forced'/f'{eid}.json'
        if p.exists(): tf_wall.append(float(json.loads(p.read_text()).get('wall_s',0.0)))
    # free decode measured decode_s per task for ref and candidates (2,048 each); existing four from Phase5.23 JSON
    decode_by={}
    def collect_dec(cid, ids):
        vals=[]
        for eid in ids:
            if cid in ('ref',):
                p=W/'06_decoder_metrics/decoded/ref'/f'{eid}.json'
            elif cid in OLD_MAP:
                p=P523/'06_recognition/expanded/decoded'/OLD_MAP[cid]/f'{eid}.json'
            else:
                p=W/'06_decoder_metrics/decoded'/cid/f'{eid}.json'
            if p.exists():
                d=json.loads(p.read_text()); v=d.get('decode_s')
                if v is None:
                    sm=d.get('step_ms_median'); st=d.get('steps',0)
                    if sm is not None: v=float(sm)*float(st)/1000.0
                if v is not None: vals.append(float(v))
        return vals
    ids=[r['exp_id'] for r in csv.DictReader(open(W/'05_datasets/PRIMARY_COHORT_2048.csv',encoding='utf-8'))]
    dec_summary={'ref':summary(collect_dec('ref',ids))}
    for c in CIDS: dec_summary[c]=summary(collect_dec(c,ids))
    mean_cand_dec=np.nanmean([dec_summary[c]['mean'] for c in CIDS if dec_summary[c]])
    mean_ref_dec=dec_summary['ref']['mean'] if dec_summary['ref'] else None
    mean_enc=float(np.mean(enc_wall)) if enc_wall else None
    mean_tf=float(np.mean(tf_wall)) if tf_wall else None
    Bdefault=128
    # audio duration at B128 average over draws
    zd=np.load(OUT/'selection_decisions_before_evaluation.npz',allow_pickle=False)
    budgets=zd['budgets'].tolist(); durs=zd['sample_durations']; db=zd['draw_budgets']
    dur128=float(durs[db==128].mean()) if np.any(db==128) else None
    # decode full grid cost per recording at B: reference + candidates for M12; candidate only for S8
    cost_decode_ref_cand = (mean_ref_dec + 12*mean_cand_dec) if mean_ref_dec else None
    cost_cand_only = 12*mean_cand_dec
    cost_m6 = (mean_tf + mean_ref_dec) if (mean_tf is not None and mean_ref_dec is not None) else mean_tf
    cost_m15 = mean_enc
    def row(method,metric,human,ref,ref_type,cand_runs,ref_runs,cost_per_rec,notes,human_transcripts_at_B128=None,cost128_override=None):
        cost128=(cost128_override if cost128_override is not None else (cost_per_rec*Bdefault if cost_per_rec is not None else None))
        return {'method':method,'metric':metric,'human_labels_required':human,'reference_model_required':ref,
            'reference_model_type':ref_type,'candidate_decoder_runs_per_recording':cand_runs,
            'reference_decoder_runs_per_recording':ref_runs,'calibration_budget_default_recording':Bdefault,
            'calibration_audio_duration_s_at_B128':dur128,'human_transcripts_required_at_B128':human_transcripts_at_B128,
            'measured_metric_analysis_wall_per_recording_s':cost_per_rec,
            'estimated_metric_wall_for_B128_recording_s':cost128,'notes':notes}
    rows=[
      row('S0','retain Frozen', 'no','no','none',0,0,0.0,'zero calibration/evaluation measurement cost; Frozen fixed a priori'),
      row('S1','uniform random','no','no','none',0,0,0.0,'zero measurement cost; deterministic random draw'),
      row('S2','M1 full raw-code MAE','no','yes','R_QDQ desktop QDQ CPU encoder',0,0,cost_m15,'reflects measured offline comparison of 12 candidates against R_QDQ per recording (host restoration included); reference encoder outputs assumed available'),
      row('S3','M2 valid raw-code MAE','no','yes','R_QDQ desktop QDQ CPU encoder',0,0,cost_m15,'same encoder-only measurement family as M1'),
      row('S4','M3 valid hidden relative L2','no','yes','R_QDQ desktop QDQ CPU encoder',0,0,cost_m15,'primary encoder-only baseline; same encoder-only measurement family as M1'),
      row('S5','M6 teacher-forced forward KL','no','yes','R_QDQ desktop QDQ CPU encoder + frozen Basic decoder',12,1,cost_m6,'measured lockstep teacher-forced pass over reference prefixes for 12 candidates + reference free decode; key primary decoder-aware method'),
      row('S6','M8 reference top-1 disagreement','no','yes','R_QDQ desktop QDQ CPU encoder + frozen Basic decoder',12,1,cost_m6,'same teacher-forced lockstep pass as M6; incremental cost over M6 is negligible'),
      row('S7','M12 pseudo-transcript disagreement','no','yes','R_QDQ desktop QDQ CPU encoder + frozen Basic decoder',12,1,cost_decode_ref_cand,'requires free-running decode of reference and all 12 candidates on calibration subset; mandatory simple baseline'),
      row('S8','human-labelled calibration WER','yes','no','none (candidate decoders only)',12,0,cost_cand_only,'12 candidate free-running decodes on calibration subset plus human reference transcripts; annotation time not monetized or measured',human_transcripts_at_B128=Bdefault),
      row('S9','oracle evaluation WER (descriptive upper bound; non-deployable)','yes','no','none',12,0,cost_cand_only,'requires human references and candidate decodes on full held-out 2,048 evaluation cohort; not a deployable selection method; estimated column is for the full 2,048 evaluation cohort',human_transcripts_at_B128=2048,cost128_override=cost_cand_only*2048.0 if cost_cand_only else None),
    ]
    with open(OUT/'SELECTION_COSTS.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    meta={'schema':'phase5_24.selection_costs.v1','generated_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
      'measured_summaries':{'encoder_metric_analysis_wall_s':summary(enc_wall),'teacher_forced_analysis_wall_s':summary(tf_wall),
         'free_decode_seconds':dec_summary,'mean_candidate_free_decode_s':float(mean_cand_dec),'mean_reference_free_decode_s':float(mean_ref_dec)},
      'cost_interpretation':'Costs are measured single-host CPU wall seconds for the desktop measurement step on already available physical candidate encoder outputs; for selection on B calibration recordings, decode-based costs scale with B (reference+12 candidate decodes for M12; 12 candidate decodes for S8). Teacher-forced metrics include one reference free decode plus lockstep teacher-forced passes for reference+12 candidates. Human annotation time for S8 is not measured or converted to money.',
      'B128_mean_audio_duration_s':dur128,'wall_s':round(time.time()-t0,2)}
    (OUT/'SELECTION_COSTS.json').write_text(json.dumps(meta,indent=1)+'\n')
    print(json.dumps({'done':True,'B128_duration_s':dur128,'mean_enc':mean_enc,'mean_tf':mean_tf,
      'mean_cand_dec':mean_cand_dec,'mean_ref_dec':mean_ref_dec},indent=1))
if __name__=='__main__': main()
