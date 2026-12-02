- Saying the network "cannot represent" scaled inputs. It can (the first layer could shrink its weights); the problem is optimisation.
- Forgetting the gradient argument: the loss being large is only half of the story; the 50× gradient of the first layer is the cause
  of the instability.
- Normalising with statistics from all the data, or per batch at prediction time.
- Claiming Adam "fixes" normalisation. It hides part of the problem; normalised inputs still train faster and generalise better.
- Forgetting to save `μ` and `σ` with the model: a deployed model then receives raw inputs.
