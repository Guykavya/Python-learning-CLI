- Calling degradation "overfitting". The symptom is a higher **training** error; overfitting would show low training and high validation
  error.
- Saying the residual gradient is "exactly 1". The identity term guarantees a direct path, not a fixed size; in the toy it even grows.
- Explaining vanishing gradients only by "ReLU kills gradients". The table uses `tanh`, and the cause is the product of many factors below
  1, whatever the activation.
- Forgetting that a projection shortcut is not an identity.
- Claiming residual networks are always better. On small, shallow problems they buy nothing measurable.
