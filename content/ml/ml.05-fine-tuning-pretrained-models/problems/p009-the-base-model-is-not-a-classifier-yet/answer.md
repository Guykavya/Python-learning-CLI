## Model answer

**1. The warning.** A checkpoint stores the weights of the network it was trained as. BERT-mini was pretrained with masked-word
prediction, so it has an embedding layer, 4 transformer blocks and a pooler, but **no sentiment head**. `BertForSequenceClassification`
adds a linear layer `classifier` (256 inputs → 2 outputs: 256 · 2 + 2 = **514 parameters**) that the checkpoint does not contain, so
it is created with random weights ("newly initialized"). The 11 million body parameters are pretrained; the 514 head parameters are not.
The warning is normal when you start fine-tuning; it is a bug only if you see it when loading a model you have *already* fine-tuned
(then the head you trained was not saved or not found).

**2. Why 0.50.** The body produces informative vectors, but the head maps them to classes with random weights: its decision is
unrelated to sentiment. On balanced data a random rule scores about 0.5 (0.5047 here). "Knowing English" is useless until something
learns *which direction* in the feature space means positive.

**3. The linear probe.** Keep the body frozen, compute its features once, and fit only a linear classifier on top. It is fast (no
backpropagation through the network, no GPU), it checks the data pipeline and evaluation code, and it **measures how much sentiment
information the pretrained features already contain**. 0.70 means quite a lot (above TF-IDF's 0.67 at the same 1,000 reviews), but
far from what a specialised model reaches. It gives the bar fine-tuning must clear: if full fine-tuning is not clearly better than
the probe, the extra cost buys nothing.

**Checklist: your answer should mention**
- [ ] ★ the classification **head is new and randomly initialised**; the body is pretrained (head = 514 parameters here)
- [ ] ★ an untrained head gives **chance accuracy** (≈ 0.5 on balanced classes) whatever the body knows
- [ ] ★ a **linear probe** measures what the frozen features already contain and is a cheap baseline fine-tuning must beat
- [ ] the warning is normal before fine-tuning; a bug only when loading an already fine-tuned model

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
