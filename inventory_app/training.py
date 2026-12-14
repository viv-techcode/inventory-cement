"""Production offline training: python -m inventory_app.training.

Uses the same feature/evaluation functions as the API. Outputs are runtime
artifacts, not a second experiment with a different target or split.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict

import numpy as np

from inventory_app import config
from inventory_app.bootstrap import ensure_ledger_baseline
from inventory_app.database import Database, initialize_database
from inventory_app.data_quality import history_to_frame
from inventory_app.forecasting import MODEL_VERSION, evaluate_model_suite, persist_assessment


def summarize(rows):
    """Native-unit errors per material; only dimensionless WAPE across materials."""
    grouped = defaultdict(list)
    for row in rows:
        if row['status'] == 'available':
            grouped[(row['material'], row['unit'], row['model'])].append(row)
    summary=[]
    for (material, unit, model), group in sorted(grouped.items()):
        actual=np.array([p['actual'] for row in group for p in row['holdout_predictions']])
        predicted=np.array([p['predicted'] for row in group for p in row['holdout_predictions']])
        error=predicted-actual
        summary.append(dict(material=material, unit=unit, model=model, mae=float(np.abs(error).mean()),
                            rmse=float(np.sqrt(np.square(error).mean())), bias=float(error.mean()),
                            wape_pct=float(np.abs(error).sum()/actual.sum()*100) if actual.sum() else None,
                            observations=len(actual)))
    macro={}
    for model in sorted({r['model'] for r in rows}):
        vals=[r['wape_pct'] for r in rows if r['model']==model and r.get('wape_pct') is not None]
        macro[model]={'mean_wape_pct':float(np.mean(vals)) if vals else None, 'series_count':len(vals)}
    return summary, macro


def main():
    db=Database(config.DATABASE_URL)
    initialize_database(db)
    ensure_ledger_baseline(db)
    with db.session() as session:
        history=history_to_frame(session)
    rows=[]
    pairs=sorted(set(zip(history.project_site_id,history.material)))
    try:
        for i,(site,material) in enumerate(pairs,1):
            assessment=evaluate_model_suite(history,site=site,material=material,frequency='weekly',horizon_days=30)
            persist_assessment(db,assessment)
            for metric in assessment['metrics']:
                name=metric['model']
                if metric['status'] != 'available':
                    raise RuntimeError(f'{site}/{material}/{name}: {metric["message"]}')
                hold=assessment['holdout_predictions'][name]
                future=assessment['forecasts'][name]
                residual=hold.actual.to_numpy()-hold.predicted.to_numpy()
                importance=getattr(assessment['payloads'][name]['estimator'],'feature_importances_',None)
                labels=['lag_1','lag_2','lag_3','lag_4','rolling_mean_4','rolling_std_4','week_sin','week_cos','monsoon','post_monsoon']
                rows.append(dict(site=site,material=material,unit=assessment['unit'],selected_model=assessment['best_model'],**metric,
                    holdout_predictions=[dict(date=d.date().isoformat(),actual=float(a),predicted=float(p),residual=float(a-p)) for d,a,p in zip(hold.date,hold.actual,hold.predicted)],
                    future_predictions=[dict(date=row.date.date().isoformat(),forecast=float(row.forecast),**({'lower':float(row.lower),'upper':float(row.upper)} if hasattr(row,'lower') else {})) for row in future.itertuples()],
                    residual_summary={'mean':float(residual.mean()),'standard_deviation':float(residual.std(ddof=1)),
                                      'lag_1_autocorrelation':float(np.corrcoef(residual[:-1],residual[1:])[0,1]) if residual.std()>0 else None},
                    feature_importance=[] if importance is None else [dict(feature=k,importance=float(v)) for k,v in zip(labels,importance)]))
            print(f'[{i}/{len(pairs)}] {site} / {material}: selected {assessment["best_model"]}',flush=True)
    finally:
        db.dispose()
    per_material, macro=summarize(rows)
    document=dict(model_version=MODEL_VERSION,dataset_sha256=hashlib.sha256(config.SOURCE_CSV.read_bytes()).hexdigest(),
                  series_count=len(pairs),model_summaries=macro,series_metrics=rows)
    target=config.PROJECT_ROOT/'artifacts'
    target.mkdir(exist_ok=True)
    (target/'model_metrics.json').write_text(json.dumps(document,indent=2,allow_nan=False),encoding='utf-8')
    selected=[r for r in rows if r['model']==r['selected_model']]
    selected_material,_=summarize([{**r,'model':'Validation-selected'} for r in selected])
    selected_horizon_wape=float(np.mean([r['horizon_wape_pct'] for r in selected if r.get('horizon_wape_pct') is not None]))
    horizon_material=[]
    for material in sorted({r['material'] for r in selected}):
        group=[r for r in selected if r['material']==material and r.get('horizon_wape_pct') is not None]
        horizon_material.append(dict(material=material,unit=group[0]['unit'],model='Validation-selected',
            mae=float(np.mean([r['horizon_mae'] for r in group])),
            rmse=float(np.mean([r['horizon_rmse'] for r in group])),
            wape_pct=float(np.mean([r['horizon_wape_pct'] for r in group])),
            series_count=len(group),horizon_days=30,horizon_periods=5))
    evaluation=dict(protocol='Three expanding pre-test folds select per-pair models by validation WAPE; an ML model must clear a 5% improvement hurdle over Naive or the best simple baseline is retained. Final 16 complete weeks are a fixed-origin recursive test. The first five holdout weeks also report the 30-day operating horizon (weekly bucket ceiling). 90% empirical bands are calibrated before test; coverage is measured, not guaranteed.',
                    synthetic=True,target='Fulfilled material consumption including recorded wastage; unfilled requests are not magically recovered.',
                    overall_macro_wape=macro,per_material=per_material,selected_per_material=selected_material,
                    selected_horizon_days=30,selected_horizon_periods=5,
                    selected_horizon_macro_wape=selected_horizon_wape,
                    selected_horizon_per_material=horizon_material,
                    selected_macro_wape=float(np.mean([r['wape_pct'] for r in selected])),
                    selected_interval_coverage_pct=float(np.mean([r['prediction_interval_coverage_pct'] for r in selected])),
                    dataset_sha256=document['dataset_sha256'])
    (target/'evaluation.json').write_text(json.dumps(evaluation,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps({'macro_wape':macro,'selected_macro_wape':evaluation['selected_macro_wape']},indent=2))


if __name__=='__main__':
    main()
