## Hint 1

For one user the problem is `min_p Σ (y_i − p·q_i)² + lam · n_a · ‖p‖²` over the user's ratings. Write the normal equations and solve them: what are the matrix and the right-hand side? Which indices do you need for "the ratings of user a" and "the ratings of item b"?

## Hint 2

```text
by_user[a] = indices of the ratings of user a (same for items)
for each user with ratings:  A = Q[items of those ratings];  P[a] = solve(A.T @ A + lam*n_a*I, A.T @ y[those ratings])
for each item the same way with P fixed
objective = sum((y - sum(P[u]*Q[i]))**2) + lam * (sum(n_u * |P_u|^2) + sum(n_i * |Q_i|^2))
```
