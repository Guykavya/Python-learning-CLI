# What must never be cached?

Chapter section 3.4 (*What can go wrong*) and the pipeline of section 5.1. This problem is the module's `explain` assessment.

A teammate has just seen the cache save 97 % of the model cost in the chapter's traffic experiment and proposes: *"Let's cache **every** answer the service produces, for a day. A one-day TTL is plenty of protection, and the key can just be the question."*

Write `answer.md` (about 200 to 300 words) that explains, to that teammate, **which answers must never be cached or must never be shared, and why**:

1. an answer that is **personal to one user** ("your order O-1001 has shipped"): what goes wrong, and what must be in the key if you still want to cache it;
2. an answer served by the **fallback model** while the primary was down, and an answer that is really an **error turned into text** (a refusal or an apology caused by a failure, not by the documents): what the cache then does to your service after the incident is over;
3. an answer produced **before a model, prompt or index change**: why the key must carry the **versions** and why a TTL alone does not protect you;
4. why **"a one-day TTL is plenty of protection"** is the wrong mental model: what is the TTL for, and what is it not for?

Use the words *scope*, *poisoned* and *index version* in your answer.

## Example

A sentence in the expected style: *"A cache returns what it was given, with full confidence and no memory of the circumstances: it is the key and the decision to store that carry the correctness."*
