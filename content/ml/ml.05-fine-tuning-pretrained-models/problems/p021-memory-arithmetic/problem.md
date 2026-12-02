# Memory arithmetic

Chapter section 6.1. Training with Adam in `float32` needs, for every **trainable** parameter, the weight (4 bytes), its gradient
(4 bytes) and two moment estimates (8 bytes): 16 bytes. A frozen parameter needs only its weight: 4 bytes. The chapter's function
(activations and data come on top):

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
def memory_gb(n_total, n_trainable):
    return (4 * n_total + 12 * n_trainable) / 1e9


full = memory_gb(67e6, 67e6)                 # DistilBERT, everything trains
lora = memory_gb(67e6, 0.6e6)                # DistilBERT, LoRA: 0.6 million trainable
print(f"full {full:.2f}")
print(f"lora {lora:.2f}")
print(f"saved {full - lora:.2f}")
print(f"ratio {full / lora:.1f}")
print(f"7B full {memory_gb(7e9, 7e9):.2f}")
print(f"7B lora {memory_gb(7e9, 0.005 * 7e9):.2f}")
print("bytes per trainable", 4 + 12)
```

## Example

`memory_gb(1e9, 0)` is `4.0`: a 1-billion-parameter model, fully frozen, needs 4 GB for its weights alone.

## After you answer

Why does LoRA save so much here but not make training several times *faster* on a CPU (chapter 6.6)?
