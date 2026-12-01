"""Versioned course pipeline. Import from notebooks; never trains on import."""
from pathlib import Path
import hashlib
import json
import platform
from importlib.metadata import version
import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import ElasticNet, Ridge
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error

VERSION = 'final'
DROP = 'designer_org_name_marker_mean'
TARGET = 'y_active_mid_count'
SEEDS = [0, 42, 123, 2026, 3407]
POSTER = ['red_ratio_mean', 'saturation_mean_mean', 'lightness_mean_mean',
          'lightness_std_mean', 'size_area_cm2_mean', 'size_aspect_ratio_mean',
          'title_han_count_mean', 'designer_has_identified_mean',
          'publisher_military_name_marker_mean']
ARCHIVE = ['archive_theme_military_mean', 'archive_tag_military_personnel_mean']
AR = ['mid_lag1', 'mid_lag2']
SETS = {'full': POSTER + ARCHIVE + AR, 'without_archive': POSTER + AR}
MODELS = ['ElasticNet', 'SVR', 'DecisionTree', 'RandomForest', 'KNN', 'XGBoost']

def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')

def paths(root):
    root = Path(root)
    return root/'results/model_comparison', root/'data/processed/modeling_preparation'


def model_folder(root, name):
    folders = {
        'ElasticNet': 'linear_models/elastic_net', 'RidgeAR': 'linear_models/ridge_ar',
        'SVR': 'svm', 'DecisionTree': 'decision_tree', 'RandomForest': 'random_forest',
        'KNN': 'knn', 'XGBoost': 'xgboost',
    }
    return Path(root) / 'results' / folders[name]

def add_lags(frame, annual):
    assert annual.target_year.is_unique
    lookup = annual.set_index('target_year')[TARGET]
    out = frame.sort_values('poster_year').reset_index(drop=True).copy()
    out['mid_lag1'] = out.poster_year.map(lookup)
    out['mid_lag2'] = (out.poster_year - 1).map(lookup)
    return out

def finite(frame, columns, label):
    a = frame[columns].to_numpy(dtype=float)
    if not np.isfinite(a).all():
        invalid = [columns[j] for j in np.where(~np.isfinite(a))[1]]
        raise ValueError(f'{label}: invalid retained predictors: {sorted(set(invalid))}. No automatic deletion or filling.')

def audit_missing(root):
    """Input-availability audit only: never evaluates held-out outcomes."""
    root = Path(root)
    handoff = root/'data/processed/training_handoff'
    annual = pd.read_csv(handoff/'annual_model_table.csv')
    all_features = POSTER + [DROP] + ARCHIVE + AR
    summaries, details = [], []
    for split in ['development', 'embargo', 'test']:
        frame = add_lags(pd.read_csv(handoff/f'{split}.csv'), annual)
        if split == 'development':
            frame = frame.loc[frame.poster_year.between(1951, 1999)]
        for column in all_features:
            values = pd.to_numeric(frame[column], errors='raise')
            bad = ~np.isfinite(values.to_numpy(dtype=float))
            summaries.append(dict(split=split, feature=column, n_rows=len(frame),
                                  n_missing=int(values.isna().sum()),
                                  n_infinite=int(np.isinf(values.to_numpy(dtype=float)).sum()),
                                  retained=column != DROP))
            for position in np.flatnonzero(bad):
                row = frame.iloc[position]
                details.append(dict(split=split, poster_year=int(row.poster_year),
                                    target_year=int(row.target_year), feature=column,
                                    value=values.iloc[position], retained=column != DROP))
    output, _ = paths(root)
    output.mkdir(parents=True, exist_ok=True)
    summary = pd.DataFrame(summaries)
    detail = pd.DataFrame(details, columns=['split','poster_year','target_year','feature','value','retained'])
    summary.to_csv(output/'missingness_summary.csv', index=False)
    detail.to_csv(output/'missingness_locations.csv', index=False)
    return summary, detail

def prepare(root):
    root = Path(root)
    output, data = paths(root)
    output.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    handoff = root/'data/processed/training_handoff'
    annual = pd.read_csv(handoff/'annual_model_table.csv')
    dev = add_lags(pd.read_csv(handoff/'development.csv'), annual)
    dev = dev.loc[dev.poster_year.between(1951,1999)].reset_index(drop=True)
    assert len(dev) == 49 and dev.poster_year.is_unique
    assert dev.poster_year.diff().dropna().eq(1).all()
    assert (dev.target_year == dev.poster_year+1).all()
    finite(dev, SETS['full']+[TARGET], 'Development')
    dev = dev[['poster_year','target_year']+SETS['full']+[TARGET]]
    dev.to_csv(data/'development_modeling.csv', index=False)
    protocol = dict(version=VERSION, excluded_features=[DROP], feature_sets=SETS,
                    target=TARGET, random_states=SEEDS, autoregressive_features=AR,
                    cv=dict(n_splits=4,test_size=6,gap=1), primary_metric='RMSE',
                    primary_feature_set='without_archive', test_poster_years=[2001,2013],
                    development_poster_years=[1951,1999],
                    revision_disclosure='Feature exclusion decided after observing missingness in test inputs. Not a pristine untouched-test design. No automatic missing-column deletion.',
                    preprocessing='StandardScaler inside CV pipelines for Ridge, ElasticNet, SVR and KNN; no imputation.',
                    prediction_protocol='Fixed development-fitted models; sequential one-year-ahead forecasts with observed historical MID lags.',
                    source_hashes={f: hashlib.sha256((handoff/f).read_bytes()).hexdigest()
                                   for f in ['development.csv','annual_model_table.csv']})
    save_json(root/'results/modeling_preparation/modeling_protocol.json', protocol)
    fold_rows=[]
    for i,(tr,va) in enumerate(splits(dev),1):
        fold_rows.append(dict(fold=i,n_train=len(tr),n_validation=len(va),
                             train_start=int(dev.iloc[tr].poster_year.min()),train_end=int(dev.iloc[tr].poster_year.max()),
                             validation_start=int(dev.iloc[va].poster_year.min()),validation_end=int(dev.iloc[va].poster_year.max())))
    pd.DataFrame(fold_rows).to_csv(output/'cv_fold_summary.csv',index=False)
    save_json(output/'environment_versions.json', dict(python=platform.python_version(),packages={p:version(p) for p in ['numpy','pandas','scikit-learn','joblib','xgboost']}))
    return dev, protocol

def load_dev(root):
    output,data=paths(root)
    protocol=json.loads((Path(root)/'results/modeling_preparation/modeling_protocol.json').read_text(encoding='utf-8'))
    assert protocol['feature_sets']==SETS and protocol['version']==VERSION
    dev=pd.read_csv(data/'development_modeling.csv')
    finite(dev,SETS['full']+[TARGET],'Development')
    return dev

def splits(dev):
    return list(TimeSeriesSplit(n_splits=4,test_size=6,gap=1).split(dev))

def scores(actual,predicted):
    return dict(rmse=float(np.sqrt(mean_squared_error(actual,predicted))),mae=float(mean_absolute_error(actual,predicted)))

class TimeAwareXGB(RegressorMixin, BaseEstimator):
    def __init__(self,max_depth=2,learning_rate=.03,min_child_weight=1,reg_lambda=1.,random_state=42):
        self.max_depth=max_depth; self.learning_rate=learning_rate
        self.min_child_weight=min_child_weight; self.reg_lambda=reg_lambda; self.random_state=random_state
    def fit(self,X,y):
        from xgboost import XGBRegressor
        a=np.asarray(X,dtype=float); b=np.asarray(y,dtype=float)
        end=len(b)-4
        if end-1<10: raise ValueError('Insufficient inner training data')
        common=dict(objective='reg:squarederror',eval_metric='rmse',tree_method='hist',
                    max_depth=self.max_depth,learning_rate=self.learning_rate,
                    min_child_weight=self.min_child_weight,reg_lambda=self.reg_lambda,
                    random_state=self.random_state,subsample=.8,colsample_bytree=.8,n_jobs=1)
        early=XGBRegressor(**common,n_estimators=1500,early_stopping_rounds=50)
        early.fit(a[:end-1],b[:end-1],eval_set=[(a[end:],b[end:])],verbose=False)
        self.best_n_estimators_=int(early.best_iteration+1)
        self.model_=XGBRegressor(**common,n_estimators=self.best_n_estimators_)
        self.model_.fit(a,b); self.n_features_in_=a.shape[1]
        return self
    def predict(self,X):
        return self.model_.predict(np.asarray(X,dtype=float))

def specification(name,seed):
    if name=='RidgeAR':
        return make_pipeline(StandardScaler(),Ridge()), {'ridge__alpha':np.logspace(-3,3,13)}
    if name=='ElasticNet':
        return make_pipeline(StandardScaler(),ElasticNet(max_iter=100000,tol=1e-5,selection='cyclic',random_state=seed)), {'elasticnet__alpha':np.logspace(-3,2,11),'elasticnet__l1_ratio':[.1,.3,.5,.7,.9,1.]}
    if name=='SVR':
        return make_pipeline(StandardScaler(),SVR(kernel='rbf')), {'svr__C':[.1,1,10,100],'svr__gamma':['scale',.001,.01,.1,1],'svr__epsilon':[.1,.5,1.]}
    if name=='DecisionTree':
        return DecisionTreeRegressor(random_state=seed),dict(max_depth=[1,2,3,4],min_samples_leaf=[2,4,6],ccp_alpha=[0,.01,.1])
    if name=='RandomForest':
        return RandomForestRegressor(n_estimators=300,random_state=seed,n_jobs=-1),dict(max_depth=[2,4,None],min_samples_leaf=[2,4,6],max_features=[.5,1.])
    if name=='KNN':
        return make_pipeline(StandardScaler(),KNeighborsRegressor()),{'kneighborsregressor__n_neighbors':[3,5,7,9,11],'kneighborsregressor__weights':['uniform','distance'],'kneighborsregressor__p':[1,2]}
    if name=='XGBoost':
        return TimeAwareXGB(random_state=seed),dict(max_depth=[1,2,3],learning_rate=[.03,.1],min_child_weight=[1,5],reg_lambda=[1.,10.])
    raise ValueError(name)

def train(root,name):
    root=Path(root); output,_=paths(root); folder=model_folder(root,name); folder.mkdir(parents=True,exist_ok=True)
    dev=load_dev(root); y=dev[TARGET]; cv=splits(dev)
    runs=[]; folds=[]; predictions=[]
    sets={'AR_only':AR} if name=='RidgeAR' else SETS
    for feature_set,columns in sets.items():
        X=dev[columns]
        for seed in SEEDS:
            print(f'{name} | {feature_set} | seed={seed}',flush=True)
            model,grid=specification(name,seed)
            search=GridSearchCV(model,grid,scoring={'rmse':'neg_root_mean_squared_error','mae':'neg_mean_absolute_error'},refit='rmse',cv=cv,n_jobs=1,return_train_score=True,error_score='raise')
            search.fit(X,y)
            metrics=[]; training=[]
            for fold,(tr,va) in enumerate(cv,1):
                fitted=clone(search.best_estimator_).fit(X.iloc[tr],y.iloc[tr])
                pred=fitted.predict(X.iloc[va]); metric=scores(y.iloc[va],pred); metrics.append(metric)
                training.append(scores(y.iloc[tr],fitted.predict(X.iloc[tr]))['rmse'])
                folds.append(dict(model=name,feature_set=feature_set,random_state=seed,fold=fold,**metric))
                for pos,p in zip(va,pred):
                    predictions.append(dict(model=name,feature_set=feature_set,random_state=seed,fold=fold,target_year=int(dev.iloc[pos].target_year),y_true=float(y.iloc[pos]),y_pred=float(p)))
            model_path=folder/f'{name}_{feature_set}_seed_{seed}.joblib'
            joblib.dump(search.best_estimator_,model_path)
            if name=='XGBoost': search.best_estimator_.model_.save_model(str(model_path.with_suffix('.json')))
            save_json(model_path.with_suffix('.metadata.json'),dict(version=VERSION,features=columns,seed=seed,model=name))
            m=pd.DataFrame(metrics)
            np.testing.assert_allclose(m.rmse.mean(),-search.best_score_,rtol=1e-6,atol=1e-6)
            runs.append(dict(version=VERSION,model=name,feature_set=feature_set,random_state=seed,
                             best_params=json.dumps(search.best_params_),mean_cv_rmse=m.rmse.mean(),std_fold_rmse=m.rmse.std(),
                             mean_cv_mae=m.mae.mean(),mean_train_rmse=np.mean(training),model_file=model_path.relative_to(root).as_posix()))
            pd.DataFrame(search.cv_results_).to_csv(folder/f'grid_{feature_set}_seed_{seed}.csv',index=False)
            pd.DataFrame(runs).to_csv(folder/'runs.csv',index=False)
            pd.DataFrame(folds).to_csv(folder/'fold_scores.csv',index=False)
            pd.DataFrame(predictions).to_csv(folder/'cv_predictions.csv',index=False)
    return pd.DataFrame(runs)

def baseline_cv(root):
    output,_=paths(root); dev=load_dev(root); rows=[]; predictions=[]
    for fold,(tr,va) in enumerate(splits(dev),1):
        for name,pred in [('Persistence',dev.iloc[va].mid_lag1.to_numpy()),('Historical Mean',np.repeat(dev.iloc[tr][TARGET].mean(),len(va)))]:
            rows.append(dict(model=name,fold=fold,**scores(dev.iloc[va][TARGET],pred)))
            for pos,p in zip(va,pred):
                predictions.append(dict(model=name,fold=fold,target_year=int(dev.iloc[pos].target_year),y_true=float(dev.iloc[pos][TARGET]),y_pred=float(p)))
    frame=pd.DataFrame(rows); frame.to_csv(output/'baseline_fold_scores.csv',index=False)
    pd.DataFrame(predictions).to_csv(output/'baseline_cv_predictions.csv',index=False)
    return frame

def comparison(root):
    output,_=paths(root)
    tables=[]
    for name in MODELS+['RidgeAR']:
        table=pd.read_csv(model_folder(root,name)/'runs.csv')
        assert table.version.eq(VERSION).all()
        expected={'AR_only'} if name=='RidgeAR' else set(SETS)
        assert set(table.feature_set)==expected
        assert not table.duplicated(['feature_set','random_state']).any()
        for fs in expected: assert set(table.loc[table.feature_set.eq(fs),'random_state'])==set(SEEDS)
        tables.append(table)
    runs=pd.concat(tables,ignore_index=True)
    summary=runs.groupby(['model','feature_set'],as_index=False).agg(mean_cv_rmse=('mean_cv_rmse','mean'),std_seed_rmse=('mean_cv_rmse','std'),std_fold_rmse=('std_fold_rmse','mean'),mean_cv_mae=('mean_cv_mae','mean'))
    baseline=pd.read_csv(output/'baseline_fold_scores.csv').groupby('model',as_index=False).agg(mean_cv_rmse=('rmse','mean'),std_fold_rmse=('rmse','std'),mean_cv_mae=('mae','mean'))
    baseline['feature_set']='benchmark'
    summary=pd.concat([summary,baseline],ignore_index=True).sort_values('mean_cv_rmse')
    runs.to_csv(output/'all_runs.csv',index=False); summary.to_csv(output/'cv_summary.csv',index=False)
    return runs,summary

def freeze_selection(root):
    output,_=paths(root); runs,summary=comparison(root)
    eligible=runs.loc[runs.feature_set.eq('without_archive')].copy()
    selected=eligible.sort_values(['random_state','mean_cv_rmse','model']).groupby('random_state',as_index=False).head(1).sort_values('random_state')
    path=output/'selected_models_before_test.csv'
    if path.exists():
        previous=pd.read_csv(path)
        pd.testing.assert_frame_equal(previous.reset_index(drop=True),selected.reset_index(drop=True),check_dtype=False)
    else: selected.to_csv(path,index=False)
    return selected

def evaluate_test(root):
    root=Path(root); output,_=paths(root)
    selected=pd.read_csv(output/'selected_models_before_test.csv')
    dev=load_dev(root); handoff=root/'data/processed/training_handoff'
    annual=pd.read_csv(handoff/'annual_model_table.csv')
    test=add_lags(pd.read_csv(handoff/'test.csv'),annual)
    assert list(test.poster_year)==list(range(2001,2014))
    finite(test,SETS['full']+[TARGET],'Test')
    score_rows=[]; pred_rows=[]
    def record(name,seed,pred,kind):
        score_rows.append(dict(model=name,random_state=seed,type=kind,**scores(test[TARGET],pred)))
        for pos,p in enumerate(pred):
            actual=float(test.iloc[pos][TARGET]); p=float(p)
            pred_rows.append(dict(model=name,random_state=seed,type=kind,target_year=int(test.iloc[pos].target_year),y_true=actual,y_pred=p,residual=actual-p,absolute_error=abs(actual-p)))
    def predict_row(row,kind):
        path=root/row.model_file
        metadata=json.loads(path.with_suffix('.metadata.json').read_text())
        assert metadata['version']==VERSION
        model=joblib.load(path)
        record(row.model,int(row.random_state),model.predict(test[metadata['features']]),kind)
    for row in selected.itertuples(): predict_row(row,'Selected poster model')
    ridge=pd.read_csv(model_folder(root,'RidgeAR')/'runs.csv')
    for row in ridge.itertuples(): predict_row(row,'AR benchmark')
    record('Persistence',None,test.mid_lag1.to_numpy(),'Benchmark')
    record('Historical Mean',None,np.repeat(dev[TARGET].mean(),len(test)),'Benchmark')
    frame=pd.DataFrame(score_rows); predictions=pd.DataFrame(pred_rows)
    frame.to_csv(output/'test_scores.csv',index=False); predictions.to_csv(output/'test_predictions.csv',index=False)
    grouped=frame.copy(); grouped.loc[grouped.type.eq('Selected poster model'),'model']='CV-selected poster procedure'
    summary=grouped.groupby(['model','type'],as_index=False).agg(mean_test_rmse=('rmse','mean'),std_seed_test_rmse=('rmse','std'),mean_test_mae=('mae','mean'),std_seed_test_mae=('mae','std'),n_runs=('rmse','size'))
    summary.to_csv(output/'test_summary.csv',index=False)
    rep=selected.sort_values(['mean_cv_rmse','random_state']).iloc[len(selected)//2]
    save_json(output/'interpretation_handoff.json',dict(model=rep['model'],seed=int(rep.random_state),model_file=rep.model_file,features=SETS['without_archive'],selection='Median CV RMSE of selected seed runs; not chosen by test performance'))
    return frame,summary,predictions


def export_handoff(root):
    """Package CV-selected models and benchmark rules without reading test outcomes."""
    import shutil
    root=Path(root); output,_=paths(root)
    selected=freeze_selection(root)
    handoff=output/'handoff'; folder=handoff/'models'; folder.mkdir(parents=True,exist_ok=True)
    ridge=pd.read_csv(model_folder(root,'RidgeAR')/'runs.csv')
    records=[]
    for group,table in [('selected_poster_model',selected),('AR_benchmark',ridge)]:
        for row in table.itertuples():
            source=root/row.model_file
            destination=folder/source.name
            shutil.copy2(source,destination)
            metadata=source.with_suffix('.metadata.json')
            shutil.copy2(metadata,destination.with_suffix('.metadata.json'))
            info=json.loads(metadata.read_text(encoding='utf-8'))
            records.append(dict(role=group,model=row.model,seed=int(row.random_state),
                                mean_cv_rmse=float(row.mean_cv_rmse),features=info['features'],
                                model_file=destination.relative_to(root).as_posix()))
    dev=load_dev(root)
    manifest=dict(version=VERSION,selection_metric='Lowest mean development CV RMSE',
                  primary_feature_set='without_archive',models=records,
                  persistence=dict(rule='prediction = observed mid_lag1; no fitted estimator',features=['mid_lag1']),
                  historical_mean=dict(rule='constant mean of development modeling targets',value=float(dev[TARGET].mean())),
                  test_evaluated=False,test_instruction='Run rp.evaluate_test(ROOT) explicitly after selection is frozen; no retraining required.',
                  disclosure='Test inputs were inspected and a feature was excluded; test outcomes have not been scored in this revision.')
    save_json(handoff/'manifest.json',manifest)
    selected.to_csv(handoff/'selected_poster_models.csv',index=False)
    pd.read_csv(output/'cv_summary.csv').to_csv(handoff/'cv_comparison.csv',index=False)
    return manifest
