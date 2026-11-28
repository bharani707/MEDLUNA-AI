"""Register a synthetic evaluation artifact, not a clinically approved model."""
from pathlib import Path
import mlflow
from mlflow import MlflowClient
def main():
    uri="sqlite:///mlflow-registry.sqlite3"
    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    mlflow.set_experiment("medluna-registry")
    with mlflow.start_run() as run:
        mlflow.log_artifact("version-manifest.json",artifact_path="manifest")
        client=MlflowClient()
        name="medluna-experimental-manifest"
        client.create_registered_model(name)
        version=client.create_model_version(name,f"runs:/{run.info.run_id}/manifest",run.info.run_id,description="Manifest artifact only; not a deployable model")
        assert client.get_model_version(name,version.version).version==version.version
        print("Registered manifest version",version.version)
if __name__=="__main__":main()
