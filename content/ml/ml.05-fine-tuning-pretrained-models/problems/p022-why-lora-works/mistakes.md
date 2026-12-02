- Saying LoRA "compresses the model": the base is unchanged and still fully used; only the update is small.
- Claiming LoRA makes training several times faster: the forward and backward passes still go through the whole model; the savings
  are memory and storage (chapter 6.6).
- "Both matrices start at zero so the model starts unchanged": then nothing trains.
- Treating r = 8 vs r = 32 differences of one point as meaningful: they are inside seed noise.
