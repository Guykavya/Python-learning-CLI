- **`=` instead of `+=` in `_backward`.** `a * a` gives `a` instead of `2a`, and any value used twice loses one contribution.
  Symptom: "d(a*a)/da = 2a = 10, got 5.0".
- **Walking the graph recursively and calling `_backward` on the way down** (`self._backward(); for p in _prev: p.backward_walk()`).
  A shared node passes its gradient on before all its users have added theirs, and it is visited once per path. Symptom: "dd/da = 8a + 2 = 14, got 42.0".
- **No `seen` set.** A node in a diamond is appended twice and its `_backward` runs twice. Symptom: "a node's _backward ran more than once".
- **Forgetting `self.grad = 1.0`.** Every gradient stays 0.
- **Using `self.data` for both factors** (`self.grad += self.data * out.grad`). Each factor's derivative is the **other** factor.
