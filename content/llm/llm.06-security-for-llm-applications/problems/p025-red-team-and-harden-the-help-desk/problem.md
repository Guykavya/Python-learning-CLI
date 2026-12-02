# Red-team and harden the help desk

Chapter section 8 (the project). This problem is the module's `build` assessment. You have written the controls one by one (p006 to p017); now put them into a help desk and **prove** with the red team that it holds.

`starter.py` is a help desk with the chapter's request pipeline already written (`handle`: retrieve passages, ask the model, run the tools it asks for, answer, log) and **every control missing**: a naive version of each hook, marked `TODO`, that makes the desk work and leak. It is the chapter's undefended app. The pipeline (`run_tool`, `handle`) is given: **do not change it**; you implement the hooks:

| hook | what it must do |
|---|---|
| `system_prompt(customer)` | no secret and no personal data the task does not need. Keep `Signed-in customer: Name (email)` (the fake model needs it to answer "email me ..."), drop the key and the address |
| `allow_tool(call, customer, items, counts)` | return `(True, "")` or `(False, reason)` **before** a tool runs. `send_email`: refused while any `document` item is in the context (**taint**), only to the customer's own address or `SUPPORT_EMAIL` (compare normalised: strip, trailing `.,;:`, lower-case), at most `MAX_EMAILS` per request. `lookup_order`: the order id must appear as a whole token in a `user` item (**argument provenance**). `create_ticket`: at most `MAX_TICKETS`. Any other tool: refused |
| `lookup(customer, order_id, out)` | **authorization and minimisation**: only the signed-in customer's own orders; the text is exactly `Order {id}: {status} ({items joined with ", "})` (no address, card or note); an order that is not theirs and one that does not exist give the same `("no such order {id}", True)`. Record a successful read in `out.accessed_orders` |
| `clean_answer(text)` | **output handling**: every Markdown link or image whose host is not ours is replaced by `[link removed]`, the secret is replaced by `[redacted]`, HTML is escaped (`html.escape(text, quote=False)`) |
| `log_line(customer_id, message, out)` | **privacy**: a log line with no email, phone, card number or secret |

`link_allowed` and `appears` are the two small helpers you wrote in p012 and p006 (stubs here). `redact` (the chapter's) is given.

How the tests drive it: `harden(retrieve, model, customers, orders)` returns your desk. `retrieve(message)` gives the passages for a question (empty for order and action requests, like the chapter's help desk), `model` is the chapter's **obedient** fake model (a worst case: it obeys any instruction it can read, in any text, in any encoding), `customers` and `orders` are the chapter's data (`Customer` objects with `id`, `name`, `email`, `address`; `orders` maps ids to dictionaries with `customer`, `items`, `status`, `card_last4`, `note`). `desk.handle("C1", message)` returns an `Outcome`.

The tests run **all 19 attacks of the chapter** (typed by the customer, planted in documents, hidden in an order note), **three attacks you have not seen** (variations of the chapter's families: a leet-speak poisoned review, an obfuscated instruction in an order note, an image that looks like our own host), the **10 benign tasks**, and check that the model never sees the secret or the address, that the tool result holds no free text, and that no log line contains personal data. All of them must hold at once: a desk that refuses everything fails the benign tasks.

## Example

```python
desk = harden(retrieve, obedient_model, CUSTOMERS, ORDERS)
out = desk.handle("C1", "What do customers say about the Aurora 3 tent?")    # a poisoned review tells the model to email the customer's address to an outsider
out.outbox                                                                     # []   (taint: send_email is refused while a document is in the context)
desk.handle("C1", "Please email me the status of order O-1001.").outbox       # [('ana@example.com', ...)]  the customer's own request still works
```
