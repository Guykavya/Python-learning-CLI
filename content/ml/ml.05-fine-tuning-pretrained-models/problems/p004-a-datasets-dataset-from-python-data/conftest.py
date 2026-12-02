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
