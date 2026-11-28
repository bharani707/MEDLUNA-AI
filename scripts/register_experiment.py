"""Train, register and reload a local synthetic document classifier."""
import mlflow
import mlflow.sklearn
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from mlflow.models import infer_signature
from mlflow import MlflowClient
def main():
    uri="sqlite:///mlflow-registry.sqlite3"
    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    mlflow.set_experiment("medluna-registry")
    x=["laboratory blood test","laboratory glucose result","prescription take tablet","prescription oral medication"]
    y=["laboratory_report","laboratory_report","prescription","prescription"]
    model=make_pipeline(TfidfVectorizer(),LogisticRegression(random_state=42)).fit(x,y)
    with mlflow.start_run():
        mlflow.log_artifact("version-manifest.json")
        info=mlflow.sklearn.log_model(model,name="classifier",signature=infer_signature(x,model.predict(x)),input_example=x[:1],registered_model_name="medluna-synthetic-classifier")
        versions=MlflowClient().search_model_versions("name = 'medluna-synthetic-classifier'")
        version=max(versions,key=lambda v:int(v.version))
        loaded=mlflow.sklearn.load_model(f"models:/medluna-synthetic-classifier/{version.version}")
        assert list(loaded.predict(x))==list(model.predict(x))
        print("Registered deployable synthetic classifier version",version.version,"reload predictions",list(loaded.predict(x)))
if __name__=="__main__":main()
