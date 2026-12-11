import numpy as np
import pandas as pd

from src.config import ROOT, load_config
from src.data.loader import prepare_features
from src.repository.local import LocalModelRepository


def main():
    version = load_config()["version"]
    directory = ROOT / "artifacts" / version
    pipeline, schema, _ = LocalModelRepository().load(version)
    sample = pd.read_json(directory / "verification_input.json", orient="records")
    expected = np.load(directory / "verification_predictions.npy")
    actual = pipeline.predict(prepare_features(sample)[schema["feature_order"]])
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
    print("Verified five predictions in a fresh process.")


if __name__ == "__main__":
    main()
