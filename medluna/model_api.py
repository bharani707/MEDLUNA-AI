"""Explicit offline model-enabled entrypoint."""
import os
from medluna.api import create_app
from medluna.rag import load_encoder,load_generator
app=create_app(encoder=load_encoder(os.environ["MEDLUNA_ENCODER_PATH"]),generator=load_generator(os.environ["MEDLUNA_GENERATOR_PATH"]))
