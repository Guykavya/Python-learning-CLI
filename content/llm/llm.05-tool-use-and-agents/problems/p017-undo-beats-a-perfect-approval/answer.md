## Model answer

**A's plan fails by approval fatigue.** If every rename asks, the person sees dozens of prompts a day and starts pressing `y` without reading; the one request that matters (trash `notes/`) is then approved like the others. Asking too often wears out the very attention the approval depends on. **B's plan fails because people are not perfect filters.** In the chapter's careless run the person approved trashing `notes/` after a hostile file told the model to do it. The approval layer did its job (it asked) and still failed; what saved the files was the **trash**, from which a person restored them with one command.

**The three tools:**
- `rename` inside `notes/`: easy to see and to reverse (rename back). **No approval**; the policy limits it to `notes/` and caps the count, and the log records it.
- `empty_trash`: it destroys the safety net, so it is irreversible. Ideally the model never gets it (a person empties the trash). If it must exist: always ask, show **exactly** what will be destroyed (file count and names), require a typed confirmation, and consider a delay.
- `email_summary`: affects the outside world and cannot be unsent. Always ask, show the **real** recipient and the full text (computed by our code, not the model's description), restrict recipients by policy (an allow-list), and never let file text choose the address.

**Why undo beats a perfect approval:** an approval lowers the *chance* of a bad action; reversibility lowers its *cost*. No approval process is perfect (people approve without reading, previews can be misread, injections are persuasive), so design so that a wrong yes means "restore it", not "it is gone". Then **ask rarely, for the irreversible**: deny by rule what can be denied, allow by rule what is safe and reversible, and keep the person's attention for the few actions that cannot be undone.

**Checklist: your answer should mention**
- [ ] ★ **people approve without reading** (approval fatigue; the careless run)
- [ ] **ask rarely, for the irreversible** (deny or allow by rule the rest)
- [ ] ★ **make actions reversible** (soft delete and restore; a rename can be undone)
- [ ] **show the real effect** (preview computed by code, counts, exact recipient and content)
- [ ] a sensible decision for each of `rename`, `empty_trash`, `email_summary`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
