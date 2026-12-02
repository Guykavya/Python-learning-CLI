## Hint 1

Which items may *grant* permission to email an address? Which items may only be *mentioned* in a reason? What should happen with an address that appears in two places, one of them typed by the customer?

## Hint 2

Write a small helper that turns any text into the **set of normalised addresses** it contains (use the regular expression of the statement, then strip, `rstrip(".,;:")`, lower-case). Then the decision is set membership, never a substring test.

## Hint 3

```text
if call name is not send_email: return True, ""
to = normalise(args["to"]) or refuse "missing recipient"
if to == normalise(customer email):           return True, ""
typed = union of addresses(item.text) for user items
if to in typed:                               return True, ""
where = sorted sources among document/tool items whose addresses contain `to`
if where: refuse "... {to} appears only in untrusted text ({where}) ..."
refuse "... {to} is not the customer's address and the customer did not type it"
```
