"""Train-only preprocessing and model selection with split provenance."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import (
    train_test_split,
    GroupShuffleSplit,
    GroupKFold,
    TimeSeriesSplit,
    StratifiedKFold,
    KFold,
    cross_val_score,
)
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
    GradientBoostingClassifier,
    GradientBoostingRegressor,
)
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn import metrics


def split_data(df, task):
    if task.target not in df:
        raise ValueError("Target column does not exist")
    if df[task.target].isna().any():
        raise ValueError("Missing target values require user correction")
    excluded = {task.target, task.split_column, *task.forbidden_features}
    features = (
        task.features
        if task.features is not None
        else [c for c in df if c not in excluded]
    )
    if not features or set(features) & excluded or not set(features) <= set(df.columns):
        raise ValueError("Invalid, forbidden or target feature selection")
    if len(df) < 20:
        raise ValueError("At least 20 rows are required for supervised learning")
    if task.task_type == "regression" and not pd.api.types.is_numeric_dtype(
        df[task.target]
    ):
        raise ValueError("Regression target must be numeric")
    ix = np.arange(len(df))
    y = df[task.target]
    if task.task_type == "classification" and (y.nunique() < 2 or y.nunique() > 30):
        raise ValueError("Classification requires 2–30 classes")
    if task.split == "group":
        if task.split_column not in df or df[task.split_column].isna().any():
            raise ValueError("Invalid group column")
        train, test = next(
            GroupShuffleSplit(
                n_splits=1, test_size=task.test_size, random_state=task.seed
            ).split(ix, y, df[task.split_column])
        )
    elif task.split == "time":
        if task.split_column not in df or df[task.split_column].isna().any():
            raise ValueError("Invalid time column")
        order = df[task.split_column].sort_values(kind="stable").index.to_numpy()
        cut = int(len(order) * (1 - task.test_size))
        train, test = order[:cut], order[cut:]
        if (
            df.iloc[train][task.split_column].max()
            >= df.iloc[test][task.split_column].min()
        ):
            raise ValueError(
                "Time split boundary contains ties; aggregate or revise split"
            )
    else:
        stratify = y if task.task_type == "classification" else None
        train, test = train_test_split(
            ix, test_size=task.test_size, random_state=task.seed, stratify=stratify
        )
    if (
        task.task_type == "classification"
        and df.iloc[train][task.target].value_counts().min() < 3
    ):
        raise ValueError("Training split needs at least three examples per class")
    return dict(
        train=(
            sorted(map(int, train)) if task.split != "time" else list(map(int, train))
        ),
        test=list(map(int, test)),
        features=features,
        target=task.target,
        strategy=task.split,
        seed=task.seed,
    )


def fit(df, task, split):
    X = df[split["features"]]
    y = df[task.target]
    train = split["train"]
    numeric = list(X.select_dtypes(include="number").columns)
    categorical = [c for c in X if c not in numeric]
    if (
        len(df) > 10000
        or sum(max(1, X[c].nunique()) for c in categorical) + len(numeric) > 200
    ):
        raise ValueError("ML resource limit: 10000 rows and 200 encoded features")
    pre = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        (
                            "impute",
                            SimpleImputer(strategy="median", keep_empty_features=True),
                        ),
                        ("scale", StandardScaler()),
                    ]
                ),
                numeric,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        (
                            "impute",
                            SimpleImputer(
                                strategy="most_frequent", keep_empty_features=True
                            ),
                        ),
                        (
                            "encode",
                            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                        ),
                    ]
                ),
                categorical,
            ),
        ]
    )
    seed = task.seed
    if task.task_type == "classification":
        candidates = {
            "dummy": DummyClassifier(strategy="most_frequent"),
            "logistic": LogisticRegression(max_iter=500),
            "decision_tree": DecisionTreeClassifier(max_depth=6, random_state=seed),
            "random_forest": RandomForestClassifier(
                n_estimators=40, max_depth=6, random_state=seed, n_jobs=1
            ),
            "gradient_boosting": GradientBoostingClassifier(
                n_estimators=40, random_state=seed
            ),
        }
        scoring = "f1_weighted"
        cv = StratifiedKFold(3, shuffle=True, random_state=seed)
    else:
        candidates = {
            "dummy": DummyRegressor(),
            "linear": LinearRegression(),
            "ridge": Ridge(),
            "decision_tree": DecisionTreeRegressor(max_depth=6, random_state=seed),
            "random_forest": RandomForestRegressor(
                n_estimators=40, max_depth=6, random_state=seed, n_jobs=1
            ),
            "gradient_boosting": GradientBoostingRegressor(
                n_estimators=40, random_state=seed
            ),
        }
        scoring = "neg_root_mean_squared_error"
        cv = KFold(3, shuffle=True, random_state=seed)
    groups = None
    if task.split == "group":
        groups = df.iloc[train][task.split_column]
        cv = GroupKFold(min(3, groups.nunique()))
        if groups.nunique() < 2:
            raise ValueError("At least two training groups needed for model selection")
    elif task.split == "time":
        cv = TimeSeriesSplit(3)
    comparison = {}
    for name, estimator in candidates.items():
        pipe = Pipeline([("preprocess", pre), ("model", estimator)])
        scores = cross_val_score(
            pipe,
            X.iloc[train],
            y.iloc[train],
            cv=cv,
            groups=groups,
            scoring=scoring,
            error_score="raise",
        )
        comparison[name] = float(np.mean(scores))
    selected = max(comparison, key=comparison.get)
    model = Pipeline([("preprocess", pre), ("model", candidates[selected])]).fit(
        X.iloc[train], y.iloc[train]
    )
    metadata = dict(
        selected=selected,
        comparison=comparison,
        cv_metric=scoring,
        fit_rows=train,
        selection_rows=train,
        features=split["features"],
        target=task.target,
        seed=seed,
        preprocessing="median/mode imputation; train-only scaling and one-hot encoding",
        task_type=task.task_type,
    )
    metadata["pipeline_state"] = pipeline_evidence(model)
    return model, metadata


def predict(model, df, split, model_id):
    X = df.iloc[split["test"]][split["features"]]
    p = model.predict(X)
    result = dict(
        rows=split["test"],
        actual=df.iloc[split["test"]][split["target"]].tolist(),
        predicted=p.tolist(),
        model_id=model_id,
    )
    if hasattr(model, "predict_proba"):
        result["probabilities"] = model.predict_proba(X).tolist()
        result["classes"] = model.classes_.tolist()
    return result


def evaluate(p, task_type):
    y, pred = p["actual"], p["predicted"]
    if task_type == "classification":
        result = dict(
            accuracy=float(metrics.accuracy_score(y, pred)),
            precision=float(
                metrics.precision_score(y, pred, average="weighted", zero_division=0)
            ),
            recall=float(
                metrics.recall_score(y, pred, average="weighted", zero_division=0)
            ),
            f1=float(metrics.f1_score(y, pred, average="weighted", zero_division=0)),
            confusion_matrix=metrics.confusion_matrix(
                y, pred, labels=p.get("classes")
            ).tolist(),
        )
        if "probabilities" in p and len(set(y)) == len(p["classes"]):
            prob = np.asarray(p["probabilities"])
            result["roc_auc"] = float(
                metrics.roc_auc_score(
                    y,
                    prob[:, 1] if prob.shape[1] == 2 else prob,
                    labels=p["classes"],
                    multi_class="ovr",
                )
            )
        return result
    mse = float(metrics.mean_squared_error(y, pred))
    return dict(
        mae=float(metrics.mean_absolute_error(y, pred)),
        mse=mse,
        rmse=float(np.sqrt(mse)),
        r2=float(metrics.r2_score(y, pred)),
    )


def explain(model, df, split, model_id):
    import shap

    X = df[split["features"]]
    pre = model.named_steps["preprocess"]
    estimator = model.named_steps["model"]
    background = pre.transform(X.iloc[split["train"][:20]])
    sample = pre.transform(X.iloc[split["test"][:5]])
    if background.shape[1] > 200:
        raise ValueError("Explainability limit: more than 200 encoded features")
    fn = (
        estimator.predict_proba
        if hasattr(estimator, "predict_proba")
        else estimator.predict
    )
    explainer = shap.Explainer(
        fn, background, algorithm="permutation", seed=split["seed"]
    )
    result = explainer(sample, max_evals=2 * sample.shape[1] + 1)
    values = np.asarray(result.values)
    importance = np.mean(
        np.abs(values), axis=tuple(i for i in range(values.ndim) if i != 1)
    )
    return dict(
        model_id=model_id,
        features=list(pre.get_feature_names_out()),
        global_importance=importance.tolist(),
        local_values=values.tolist(),
        base_values=np.asarray(result.base_values).tolist(),
        predictions=np.asarray(fn(sample)).tolist(),
        rows=split["test"][:5],
        method="SHAP permutation; 20 training background rows, 5 test explanations",
        limitation="Sampled model behavior; not causal attribution",
    )


def pipeline_evidence(model):
    """Extract actual fitted state, not merely claimed fitting row IDs."""
    pre = model.named_steps["preprocess"]
    evidence = {}
    for name, transformer, columns in pre.transformers_:
        if name == "remainder" or not len(columns):
            continue
        if name == "numeric":
            evidence["numeric"] = {
                "columns": list(columns),
                "imputer": transformer.named_steps["impute"].statistics_.tolist(),
                "mean": transformer.named_steps["scale"].mean_.tolist(),
                "variance": transformer.named_steps["scale"].var_.tolist(),
                "samples": int(transformer.named_steps["scale"].n_samples_seen_),
            }
        elif name == "categorical":
            evidence["categorical"] = {
                "columns": list(columns),
                "imputer": [
                    str(v) for v in transformer.named_steps["impute"].statistics_
                ],
                "categories": [
                    [str(v) for v in values]
                    for values in transformer.named_steps["encode"].categories_
                ],
            }
    return evidence
