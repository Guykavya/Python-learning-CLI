import os

# Set before NumPy, torch or transformers is imported (track note M2).
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")              # never download from the Hugging Face Hub
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
# Under the runner's 1 GiB cap every extra thread counts: no progress-bar monitor thread (save_pretrained)
# and no loader thread pool (from_pretrained). Measured: each one alone adds about 70 MB of address space.
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_DEACTIVATE_ASYNC_LOAD", "1")

import pytest
import torch


@pytest.fixture(autouse=True)
def _torch_one_thread_and_seed():
    # One thread: faster under the runner's memory cap and repeatable. A fixed seed for every test.
    torch.set_num_threads(1)
    torch.manual_seed(0)
    yield


@pytest.fixture(autouse=True)
def _no_hub(monkeypatch):
    """This problem works offline: any from_pretrained call fails with a clear message."""
    import transformers

    def refuse(*args, **kwargs):
        raise RuntimeError("from_pretrained was called. This problem builds the model from a BertConfig, offline: "
                           "use BertForSequenceClassification(cfg), not from_pretrained (which downloads from the Hub).")

    monkeypatch.setattr(transformers.PreTrainedModel, "from_pretrained", classmethod(refuse))
    monkeypatch.setattr(transformers.PretrainedConfig, "from_pretrained", classmethod(refuse))
    yield
