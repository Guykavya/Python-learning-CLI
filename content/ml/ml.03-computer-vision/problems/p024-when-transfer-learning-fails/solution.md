## Walk-through

Transfer learning is a bet that the source features fit the target and that the recipe preserves them. Each fact in the story breaks one
part of that bet: the domain (features do not fit), the learning rate (the recipe destroys them), batch norm with batch size 4 (the
"frozen" extractor still changes), and the normalisation (inputs the features were never trained on). The fixes follow directly, and the
last question is the usual honesty check: 32 validation images cannot separate 0.60 from 0.55.
