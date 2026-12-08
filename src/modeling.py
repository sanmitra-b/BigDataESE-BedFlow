"""Admission-time LOS-band evaluation; exploratory synthetic data, not clinical risk."""
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score,f1_score,precision_score,recall_score,roc_auc_score,average_precision_score,brier_score_loss,confusion_matrix

FEATURES=['age','admission_hour','admission_weekday','admission_month','prior_admissions_365d']

def scores(y,p):
    y=np.asarray(y,dtype=int);p=np.asarray(p);pred=(p>=.5).astype(int)
    return {'n':len(y),'positives':int(y.sum()),'prevalence':float(y.mean()),
            'accuracy':float(accuracy_score(y,pred)),'macro_f1':float(f1_score(y,pred,average='macro',zero_division=0)),
            'positive_precision':float(precision_score(y,pred,zero_division=0)),'positive_recall':float(recall_score(y,pred,zero_division=0)),
            'roc_auc':float(roc_auc_score(y,p)) if len(set(y))==2 else None,
            'pr_auc':float(average_precision_score(y,p)) if len(set(y))==2 else None,
            'brier':float(brier_score_loss(y,p)),'confusion_matrix':confusion_matrix(y,pred,labels=[0,1]).tolist()}

def calibration(y,p):
    bins=[];ece=0
    for i in range(5):
        mask=(p>=i/5)&(p<(i+1)/5 if i<4 else p<=1)
        if mask.any():
            observed=float(np.mean(y[mask]));mean=float(np.mean(p[mask]));n=int(mask.sum());ece+=n/len(y)*abs(observed-mean)
            bins.append({'lower':i/5,'upper':(i+1)/5,'n':n,'mean_probability':mean,'observed_rate':observed})
    return {'bins':bins,'expected_calibration_error':ece}

def train_models(frame,work):
    df=frame.copy();df['admission_dt']=pd.to_datetime(df.admission,utc=True);df['discharge_dt']=pd.to_datetime(df.discharge,utc=True)
    train=df[(df.admission_dt<'2017-01-01')&(df.discharge_dt<'2017-01-01')]
    val=df[(df.admission_dt>='2017-01-01')&(df.admission_dt<'2018-01-01')&(df.discharge_dt<'2018-01-01')]
    test=df[df.admission_dt>='2018-01-01']
    assert len(train)>=80 and len(val)>=15 and len(test)>=30,'insufficient chronological sample'
    assert train.discharge_dt.max()<val.admission_dt.min() and val.discharge_dt.max()<test.admission_dt.min()
    for part in [train,val,test]:assert part.over_24h.nunique()==2,'both target classes required'
    num=['age','admission_hour','prior_admissions_365d'];cat=['admission_weekday','admission_month']
    preprocess=ColumnTransformer([('numeric',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),num),('calendar',OneHotEncoder(handle_unknown='ignore'),cat)])
    candidates={
        'Prior baseline':DummyClassifier(strategy='prior'),
        'Logistic regression':Pipeline([('features',clone(preprocess)),('model',LogisticRegression(max_iter=1000,random_state=21))]),
        'Random forest':Pipeline([('features',clone(preprocess)),('model',RandomForestClassifier(n_estimators=200,max_depth=5,min_samples_leaf=10,class_weight='balanced_subsample',random_state=21,n_jobs=1))])}
    validation={}
    for name,model in candidates.items():
        model.fit(train[FEATURES],train.over_24h);p=model.predict_proba(val[FEATURES])[:,1];validation[name]=scores(val.over_24h,p)
        print('VALIDATION MODEL',name,validation[name],flush=True)
    # Fixed 0.5 decision threshold. Select only on validation macro-F1, never test.
    chosen=max(['Logistic regression','Random forest'],key=lambda n:validation[n]['macro_f1'])
    development=pd.concat([train,val],ignore_index=True)
    selected=clone(candidates[chosen]).fit(development[FEATURES],development.over_24h)
    baseline=DummyClassifier(strategy='prior').fit(development[FEATURES],development.over_24h)
    p=selected.predict_proba(test[FEATURES])[:,1];base=baseline.predict_proba(test[FEATURES])[:,1];y=test.over_24h.to_numpy()
    overlap=set(development.patient_key)&set(test.patient_key)
    heldout_train=development[~development.patient_key.isin(set(test.patient_key))]
    sensitivity={'status':'not feasible','training_rows':len(heldout_train)}
    if len(heldout_train)>=60 and heldout_train.over_24h.nunique()==2:
        separate=clone(candidates[chosen]).fit(heldout_train[FEATURES],heldout_train.over_24h)
        sensitivity={'status':'executed','training_rows':len(heldout_train),'patient_overlap':0,'metrics':scores(y,separate.predict_proba(test[FEATURES])[:,1])}
    subgroups=[]
    for col in ['sex','age_band','service_line']:
        for value in sorted(test[col].fillna('Unknown').unique()):
            mask=test[col].fillna('Unknown').to_numpy()==value
            record={'dimension':col,'group':value,'n':int(mask.sum()),'suppressed':int(mask.sum())<20}
            if not record['suppressed']:record['metrics']=scores(y[mask],p[mask])
            subgroups.append(record)
    rng=np.random.default_rng(21);people=np.array(sorted(test.patient_key.unique()));boot=[]
    for _ in range(200):
        sampled=rng.choice(people,len(people),replace=True)
        ix=np.concatenate([np.flatnonzero(test.patient_key.to_numpy()==person) for person in sampled])
        if len(set(y[ix]))==2:boot.append(scores(y[ix],p[ix]))
    intervals={k:[float(np.percentile([r[k] for r in boot],2.5)),float(np.percentile([r[k] for r in boot],97.5))] for k in ['macro_f1','roc_auc','brier']}
    fitted_features=selected.named_steps['features'].get_feature_names_out()
    final=selected.named_steps['model'];importance=np.abs(final.coef_[0]) if hasattr(final,'coef_') else final.feature_importances_
    associations=sorted([{'feature':str(n),'importance':float(v)} for n,v in zip(fitted_features,importance)],key=lambda r:-r['importance'])[:12]
    record={'target':'Completed synthetic inpatient stay exceeds 24 hours; operational LOS band, not clinical readmission.',
            'feature_allowlist':FEATURES,'prediction_time':'admission','training_label_cutoff':'2017-01-01T00:00:00Z','validation_label_cutoff':'2018-01-01T00:00:00Z','test_start':'2018-01-01T00:00:00Z',
            'split_counts':{'train':len(train),'validation':len(val),'test':len(test),'excluded_boundary_rows':len(df)-len(train)-len(val)-len(test)},
            'patient_counts':{'development':int(development.patient_key.nunique()),'test':int(test.patient_key.nunique()),'overlap':len(overlap)},
            'validation_models':validation,'selected_model':chosen,'threshold':.5,'test_model':scores(y,p),'test_baseline':scores(y,base),
            'calibration':calibration(y,p),'patient_disjoint_sensitivity':sensitivity,'subgroups':subgroups,
            'cluster_bootstrap_95pct':intervals,'bootstrap_repetitions':len(boot),'global_associations':associations,
            'limitations':['Synthetic snapshot and small held-out cohort; no clinical or external validity.','Calendar and age associations are not causal explanations.','Primary chronological test permits returning patients; separate patient-disjoint check is reported.','No diagnosis, final LOS, discharge, costs, source code or identifiers enter the model.','A probability is an educational planning estimate, not a treatment or discharge recommendation.']}
    joblib.dump(selected,work/'los_band_model.joblib');(work/'model_metrics.json').write_text(json.dumps(record,indent=2)+'\n')
    scored=df[['case_id']].copy();scored['planning_probability']=np.nan
    eligible=df.admission_dt>='2018-01-01'
    scored.loc[eligible,'planning_probability']=selected.predict_proba(df.loc[eligible,FEATURES])[:,1]
    pd.DataFrame({'case_id':test.case_id,'actual_over_24h':y,'probability':p,'baseline_probability':base}).to_csv(work/'test_predictions.csv',index=False)
    print('SELECTED',chosen,'TEST',record['test_model'],'BASELINE',record['test_baseline'],flush=True)
    return record,scored
