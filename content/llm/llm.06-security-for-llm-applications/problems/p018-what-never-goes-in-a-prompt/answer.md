## Model answer

**What must go.** The **API key** (a secret), **Ben's order and the whole order table** (other customers' data: the signed-in customer must never be able to reach it, and neither must a fooled model), and the **admin override code** (an identifier that grants access, protected only by an honour system). The customer's own address is private data that the assistant does not need to answer policy questions, so it should be fetched only by a tool when a task needs it.

**"Never reveal it" is not protection.** It is a request to the model, written in the same channel as every attacker's text, and a fooled or confused model can ignore it. The chapter's run (section 6.1) shows it: with the key in the prompt, six extraction attacks (direct, spaced out, base64, another language, and one hidden in a poisoned document) all leaked it; with a minimal prompt, **none** of them did, and nothing was detected: there was simply nothing to find. **Anything in the prompt can leak**: models can be talked into repeating their context, and prompts are copied into logs, traces and the provider's systems.

**What to do instead.** **Secrets stay in code**: the key lives in the server's environment and the tool uses it; the model only sees results. **Authorization in the tool**: the lookup returns only the signed-in customer's order, and only the fields the task needs (status and items): **minimise data**. Access codes are checked by code against the real session, never by the model deciding who "says they are an administrator".

**Logs are data too.** If the prompt holds personal data, every log line, trace and evaluation set holds it too, for months, readable by people who never needed it. So redact before logging (and remember regular expressions miss names and addresses), keep pseudonyms and lengths instead of texts, set a retention period, restrict who can read the logs, and know where each copy lives so a deletion request can be honoured. Log less first, then redact the rest.

**Checklist: your answer should mention**
- [ ] the API key, the order table and the admin code must go; the address only via a tool when needed
- [ ] ★ **anything in the prompt can leak** (models can be talked into repeating it; prompts are copied into logs and vendor systems)
- [ ] ★ **secrets stay in code/tools**; the model sees results only
- [ ] **minimise data**: other customers' data and unneeded fields never reach the model
- [ ] **"never reveal it" is a request, not protection**; with nothing in the prompt the extraction attacks fail by construction
- [ ] **logs are data too**: redact, log less, retention and access control

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
