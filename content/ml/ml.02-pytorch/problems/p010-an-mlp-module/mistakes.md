- **A plain list of layers.** The model runs, but `parameters()` is empty, so the optimiser updates nothing and `state_dict()` saves
  nothing. The parameter-count test catches it.
- **ReLU after the last layer.** Logits must be able to be negative; `CrossEntropyLoss` applies the softmax itself.
- **Dropout always present.** `nn.Dropout(0.0)` is harmless but clutters the model; the problem asks for none when `dropout == 0`.
- **Forgetting `super().__init__()`.** Assigning a module before it raises "cannot assign module before Module.__init__() call".
- **`F.dropout(x, p)` without `training=self.training`.** It drops units in eval mode too.
