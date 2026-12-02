import os

# Set before NumPy or torch is imported (track note M2): OpenBLAS sizes its buffers by thread count.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import pytest
import torch


@pytest.fixture(autouse=True)
def _torch_one_thread_and_seed():
    # One thread: faster under the runner's memory cap and repeatable. A fixed seed for every test.
    torch.set_num_threads(1)
    torch.manual_seed(0)
    yield
