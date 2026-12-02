## Hint 1

Write the history at each turn after the user message is added: turn 1 `[1]`, turn 2 `[1, 2, 3]`, turn 3 `[1, 2, 3, 4, 5]` … and take the last three each time. A user message costs 14, a reply costs 24.

## Hint 2

From turn 3 on the window always holds user, reply, user (14 + 24 + 14 = 52); the total is `14 + 4 × 52`.
