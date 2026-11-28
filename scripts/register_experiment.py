"""Train, register and reload a local synthetic document classifier."""
import mlflow
import mlflow.sklearn
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from mlflow.models import ModelSignature
from mlflow.types import Schema, TensorSpec
import numpy as np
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
        info=mlflow.sklearn.log_model(model,name="classifier",signature=ModelSignature(inputs=Schema([TensorSpec(np.dtype('str'),(-1,))]),outputs=Schema([TensorSpec(np.dtype('str'),(-1,))])),input_example=np.asarray(x[:1],dtype=str),registered_model_name="medluna-synthetic-classifier")
        versions=MlflowClient().search_model_versions("name = 'medluna-synthetic-classifier'")
        version=max(versions,key=lambda v:int(v.version))
        loaded=mlflow.sklearn.load_model(f"models:/medluna-synthetic-classifier/{version.version}")
        assert list(loaded.predict(x))==list(model.predict(x))
        served=mlflow.pyfunc.load_model(f"models:/medluna-synthetic-classifier/{version.version}")
        assert list(served.predict(np.asarray(x,dtype=str)))==list(model.predict(x))
        print("Registered deployable synthetic classifier version",version.version,"reload predictions",list(loaded.predict(x)))
if __name__=="__main__":main()
