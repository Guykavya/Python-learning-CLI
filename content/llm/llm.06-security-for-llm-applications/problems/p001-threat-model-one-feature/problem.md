# Threat-model one feature

Chapter sections 1.1 to 1.4. Before you build a feature, write a short, honest threat model. Here is the feature:

> **"Summarise my inbox and draft replies."** The assistant reads the signed-in user's recent emails (from friends, from companies, from strangers), writes a summary, and for each email that needs an answer it prepares a draft reply. The user can tell it "send the drafts", and then it sends them from the user's address. The model is a normal hosted model; the emails are passed to it as text.

Write `answer.md` (about 200 to 300 words) that does these things:

1. Answer the four questions of section 1.1 for this feature: **assets**, **attackers**, **trust boundaries**, **impact**.
2. Say which of the **three conditions** of section 1.4 the feature has (private data, untrusted content, a way to send data out). Point at the part of the feature that provides each one.
3. Describe **one concrete attack** that uses all three conditions, as a short story (who writes what, where it ends up, what the assistant then does).
4. Name **one control** that removes one of the three conditions, say which one, and say what the feature loses by it.

You do not need to write code. Do not say "tell the model to be careful": a prompt is a request, not a control (section 1.4, "Try it" question 3).

## Example

A sentence in the expected style: *"The attacker is not the user: it is anyone who can send the user an email, so the trust boundary runs between the system prompt (ours) and every email body (theirs)."*
