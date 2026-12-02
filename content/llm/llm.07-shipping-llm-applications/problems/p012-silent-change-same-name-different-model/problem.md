# Silent change: same name, different model

Chapter sections 6.4 and 6.5.

Imagine this Monday-to-Tuesday story about the Kestrel service. On Monday the service answers well. On Tuesday morning support says *"the answers feel worse: they often have no source"*. Nobody deployed anything, the config still says `kestrel-chat@2025-01-15`, HTTP errors are at 0 %, p95 latency is **better** than last week, and the bill is **lower**. The only thing that moved is the share of answers that cite a source, which dropped from 100 % to 85 %.

Write `answer.md` (about 200 to 300 words) that explains:

1. **how** this can happen when the model id did not change (who changed what, and why nobody was told);
2. why the usual dashboard (errors, latency, cost) says everything is fine, and which signals would have noticed;
3. what you should have in place **before** it happens: pinning, a **golden set run on a schedule**, metrics labelled with the **model version**, and a way back;
4. how you would find out, on Tuesday morning, whether the change is the provider's or your own.

Use the words *silent change* and *golden set* in your answer.

## Example

A sentence in the expected style: *"A name is a promise that only you keep: the provider can change what is behind it, so the only way to know what you are running is to measure it."*
