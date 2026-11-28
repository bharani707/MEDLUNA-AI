"""Local MLflow tracking of synthetic evaluation artifacts only."""
import json
from pathlib import Path
import mlflow
def main():
    mlflow.set_tracking_uri("sqlite:///mlflow-registry.sqlite3")
    mlflow.set_experiment("medluna-synthetic-evaluation")
    with mlflow.start_run():
        mlflow.log_param("scope","synthetic academic evaluation")
        mlflow.log_artifact("version-manifest.json")
        for name in ("/tmp/medluna-stage12.json","/tmp/medluna-e2e.json"):
            p=Path(name)
            if p.exists():
                mlflow.log_artifact(str(p))
                data=json.loads(p.read_text())
                for key,value in data.get("extraction",{}).items():
                    if isinstance(value,(int,float)): mlflow.log_metric("extraction_"+key,value)
        print("MLflow run:",mlflow.active_run().info.run_id)
if __name__=="__main__":main()
