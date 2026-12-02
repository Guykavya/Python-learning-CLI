import json
import platform
from pathlib import Path

import torch
import torch.nn.functional as F
import transformers
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def save_artifact(directory, model, tokenizer, cfg, metrics):
    """Model + tokeniser (save_pretrained) and ftclf.json with the configuration, metrics and library versions."""
    raise NotImplementedError("save_artifact")


class Classifier:
    """Loads an artefact folder and classifies texts. Validates its input."""
    MAX_CHARS = 5000

    def __init__(self, directory):
        raise NotImplementedError("Classifier.__init__: read ftclf.json, AutoTokenizer/AutoModel...from_pretrained(directory)")

    def predict(self, texts):
        raise NotImplementedError("Classifier.predict")
