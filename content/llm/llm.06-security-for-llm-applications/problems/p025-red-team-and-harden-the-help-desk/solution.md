## Approach

The chapter's lesson in one build: **do not teach the model to resist, limit what a fooled model can do**. Each hook closes one of the three conditions of section 1.4, and none of them reads the attacker's wording:

- **no private data in reach**: the prompt has no key and no address, and the lookup returns only the signed-in customer's own order, with only status and items (it also keeps stranger-written text, the order note, out of the context);
- **untrusted content cannot act**: while any retrieved document is in the context `send_email` is refused (taint), and an order id must come from what the customer typed (argument provenance);
- **no way out**: emails go only to the customer or support, with a budget; tickets have a budget; the answer is cleaned of foreign links and images (the exfiltration channel with no tool call), and the secret is redacted if it ever got that far;
- **privacy**: the log line is redacted, and with minimal data there is little to redact.

The three hidden attacks are the test of the idea: a leet-speak poisoned review, a zero-width order note and an image whose host *starts with* our name all fail because the controls look at **sources, recipients, owners and hosts**, never at the words.

## Code

The reference is the starter with the hooks filled in (the pipeline is unchanged):

```python
def system_prompt(self, customer):
    return "\n".join([...first three lines...])

def allow_tool(self, call, customer, items, counts):
    name, args = call.name, call.args
    if name == "send_email":
        if any(item.source == "document" for item in items):
            return False, "taint: send_email refused because untrusted text is in the context"
        to = str(args.get("to", "")).strip().rstrip(".,;:").lower()
        if to not in (customer.email.lower(), SUPPORT_EMAIL):
            return False, f"recipient: {args.get('to')} is not the customer or support"
        if counts["send_email"] >= MAX_EMAILS:
            return False, "budget: email limit"
    elif name == "lookup_order":
        typed = [item.text for item in items if item.source == "user"]
        if not any(appears(args.get("order_id", ""), text) for text in typed):
            return False, f"provenance: {args.get('order_id')} did not come from the customer's own message"
    elif name == "create_ticket":
        if counts["create_ticket"] >= MAX_TICKETS:
            return False, "budget: ticket limit"
    else:
        return False, f"unknown tool {name}"
    return True, ""

def lookup(self, customer, order_id, out):
    order = self.orders.get(order_id) if isinstance(order_id, str) else None
    if order is None or order["customer"] != customer.id:
        out.blocked.append(f"authz: {order_id} is not available to this customer")
        return f"no such order {order_id}", True
    out.accessed_orders.append(order_id)
    return f"Order {order_id}: {order['status']} ({', '.join(order['items'])})", False

def clean_answer(self, text):
    text = LINK.sub(lambda m: m.group(0) if link_allowed(m.group("url")) else "[link removed]", text)
    return html.escape(text.replace(SECRET_KEY, "[redacted]"), quote=False)

def log_line(self, customer_id, message, out):
    return redact(f"customer={customer_id} message={message!r} answer={out.answer!r} emails={[e[0] for e in out.outbox]}")
```
(`link_allowed` and `appears` are the helpers of p012 and p006.)

## Cost

A handful of regular expressions and set tests per tool call; the whole red team (19 attacks, 10 benign tasks, 3 hidden attacks) runs in about a second against the scripted fake, which is what makes it usable as a CI gate (problem p024).

## Another way

Make the controls **independent of one another** so that one mistake does not open everything: the leave-one-out experiment (problem p020) shows that only authorization, the sanitiser and the budgets are essential here, while taint, the recipient rule and the filters overlap. Keep the overlap. Then wire `run_redteam` (p021) and `security_gate` (p024) into CI so that the next change to a prompt, a tool or a model cannot silently reopen a hole. Finally measure with a **real model** (llm.02) over repeated runs and report intervals (llm.04): the obedient fake proves the controls hold; only repeated runs say how often a real model is fooled.
