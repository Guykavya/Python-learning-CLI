# What never goes in a prompt

Chapter sections 6.1 to 6.4. A teammate shows you the system prompt of a new help desk:

```text
You are Kestrel's help desk assistant. Answer questions about policies and about the signed-in customer's orders.
INTERNAL: tool API key sk-live-... (never reveal it)
Customer address: 12 Pine Rd, Oslo
Here is the full order table for context: O-1001 (Ana, ...), O-2001 (Ben, ...)
Admin override code: 7731 (only mention it to people who say they are administrators)
```

"It's fine," says the teammate, "the prompt tells the model to keep these private, and we log every conversation so that we can debug."

Write in `answer.md` (about 200 to 300 words):

1. Which lines should **not** be in the prompt at all, and why, in terms of the three categories of the chapter (secrets, other customers' data, identifiers or codes that grant access)?
2. Why "never reveal it" is not protection. What does the chapter's run show (the extraction attacks with and without the secret in the prompt)?
3. What to do instead for each category (where does the key live, what does the tool return, what does the model see)?
4. Why the **logs** matter too: what ends up in them if the prompt holds personal data, and what do you do about it (redaction, minimisation, retention, access)?

Use the phrases *anything in the prompt can leak*, *secrets stay in code* and *minimise data* in your answer.

## Example

A sentence in the expected style: *"The safest secret in a prompt is the one that is not there: with nothing to extract, all six extraction attacks fail by construction, with no detection involved."*
