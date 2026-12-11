import argparse
import json
from datetime import datetime, timezone
from itertools import product

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from src.api.schemas import HouseFeatures
from src.config import load_config
from src.data.loader import CATEGORICAL, FEATURES, load_data
from src.data.split import split_data
from src.evaluation.metrics import evaluate
from src.evaluation.plots import save_plots
from src.features.selector import make_selector
from src.models.factory import create_component, create_model
from src.preprocessing.engineer import DERIVED, add_features
from src.preprocessing.preprocess import RareNeighborhoods, make_preprocessor
from src.repository.local import LocalModelRepository


def build_pipeline(config, model, scaler, use_derived, selected):
    scaling = create_component(config["scalers"], scaler)
    return Pipeline([
        ("engineer", FunctionTransformer(add_features) if use_derived else "passthrough"),
        ("rare", RareNeighborhoods(config["rare_threshold"])),
        ("preprocess", make_preprocessor(scaling, use_derived)),
        ("select", make_selector(config["selected_features"]) if selected else "passthrough"),
        ("regressor", create_model(config, model)),
    ])


def train(csv_path=None):
    config = load_config()
    X, y = load_data(csv_path)
    train_set, val_set, test_set = split_data(X, y, config["random_state"])
    trials = []
    best_pipeline = None
    best_trial = None

    for model, scaler in config["candidates"]:
        variants = [(False, False)] if model == "dummy" else product((False, True), repeat=2)
        for use_derived, selected in variants:
            pipeline = build_pipeline(config, model, scaler, use_derived, selected)
            pipeline.fit(*train_set)
            trial = {
                "model": model,
                "scaler": scaler,
                "derived_features": use_derived,
                "selected_features": config["selected_features"] if selected else "all",
                "metrics_train": evaluate(train_set[1], pipeline.predict(train_set[0])),
                "metrics_val": evaluate(val_set[1], pipeline.predict(val_set[0])),
            }
            trials.append(trial)
            if best_trial is None or trial["metrics_val"]["mae"] < best_trial["metrics_val"]["mae"]:
                best_pipeline = pipeline
                best_trial = trial

    if best_trial["model"] == "dummy":
        raise RuntimeError("No trained model improved on the median baseline")

    predictions = best_pipeline.predict(test_set[0])
    version = config["version"]
    schema = HouseFeatures.model_json_schema()
    schema["feature_order"] = FEATURES
    schema["derived_features"] = DERIVED if best_trial["derived_features"] else []
    rare = best_pipeline.named_steps["rare"]
    trained_categories = (
        best_pipeline.named_steps["preprocess"].named_transformers_["categorical"]
        .named_steps["encode"].categories_
    )
    schema["categorical_values"] = {
        name: values.tolist() for name, values in zip(CATEGORICAL, trained_categories)
    }
    schema["categorical_values"]["Neighborhood"] = sorted(
        set(schema["categorical_values"]["Neighborhood"])
        | rare.rare_ | set(train_set[0]["Neighborhood"].dropna().unique())
    )
    metadata = {
        **best_trial,
        "version": version,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "metrics_test": evaluate(test_set[1], predictions),
        "library_versions": {
            "scikit-learn": sklearn.__version__, "pandas": pd.__version__,
            "numpy": np.__version__, "joblib": joblib.__version__,
        },
    }
    repository = LocalModelRepository()
    directory = repository.save(version, best_pipeline, schema, metadata)
    save_plots(test_set[1], predictions, directory)
    (directory / "experiments.json").write_text(
        json.dumps(trials, indent=2, allow_nan=False), encoding="utf-8",
    )
    sample = val_set[0].head(5)
    sample.to_json(directory / "verification_input.json", orient="records", double_precision=15)
    np.save(directory / "verification_predictions.npy", best_pipeline.predict(sample))
    return metadata


def main():
    parser = argparse.ArgumentParser(description="Train Ames Housing price models")
    parser.add_argument("--csv", help="Optional local Ames Housing train.csv")
    args = parser.parse_args()
    print(json.dumps(train(args.csv), indent=2))


if __name__ == "__main__":
    main()
