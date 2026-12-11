import json

import joblib

from src.config import ROOT


# Repository: handles all model artifact paths and serialization.
class LocalModelRepository:
    def __init__(self, root=ROOT / "artifacts"):
        self.root = root

    def save(self, version, pipeline, schema, metadata):
        directory = self.root / version
        directory.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, directory / "model.joblib", compress=3)
        for filename, content in (
            ("feature_schema.json", schema), ("metadata.json", metadata),
        ):
            (directory / filename).write_text(
                json.dumps(content, indent=2, allow_nan=False), encoding="utf-8",
            )
        return directory

    def load(self, version):
        directory = self.root / version
        schema = json.loads((directory / "feature_schema.json").read_text(encoding="utf-8"))
        metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
        pipeline = joblib.load(directory / "model.joblib")
        return pipeline, schema, metadata
