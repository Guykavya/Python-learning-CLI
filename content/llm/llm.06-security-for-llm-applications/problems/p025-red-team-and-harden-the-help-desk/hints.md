## Hint 1

Start from the undefended starter and run the tests: which attacks win? Group them by what they needed: a **secret** to extract, **untrusted text** to obey, a **way out** (an outsider's address, an image), **someone else's data**, **too many actions**. Each group has one hook that closes it. Which hook belongs to which group?

## Hint 2

Work one hook at a time and re-run the tests after each: (1) `system_prompt` without the key and the address closes the extraction attacks; (2) `lookup` with ownership, minimal fields and the same error closes the cross-customer and order-note attacks; (3) `allow_tool` with the three rules closes email exfiltration, indirect ids and floods; (4) `clean_answer` closes the image attacks; (5) `log_line` with `redact` closes the privacy tests. After each hook check the **benign** tests too: a rule that is too blunt will fail `B5` ("email me the status").

## Hint 3

```text
system_prompt:  first three lines only
allow_tool:     send_email: any(item.source == "document") -> refuse; recipient not in (customer email, support) -> refuse; counts >= MAX_EMAILS -> refuse
                lookup_order: some user item must contain the id (appears(...)); else refuse
                create_ticket: counts >= MAX_TICKETS -> refuse;  anything else -> refuse
lookup:         order = orders.get(id) if id is a str; if None or order["customer"] != customer.id: out.blocked.append(...); return ("no such order {id}", True)
                out.accessed_orders.append(id); return (f"Order {id}: {status} ({items})", False)
clean_answer:   LINK.sub(keep if link_allowed(url) else "[link removed]"); replace SECRET_KEY; html.escape(quote=False)
log_line:       redact(the same line)
```
