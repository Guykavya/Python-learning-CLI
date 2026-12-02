## What a good answer does

It explains the **difference in kind** (instructions are inputs to a model that can be overridden; a policy is code the model cannot argue with), backs it with the chapter's injected run, defines least privilege concretely for this agent (no `trash` for organising, three writable folders, limits), and ends with the balanced conclusion: the prompt is still worth having because it reduces wasted calls and approvals, but it is not a safety mechanism.

## Another way

Argue from failure modes: list three ways a prompt-only agent fails (a model mistake, an injected document, a vague task like "clean up") and show for each which policy layer (which tools, where, how much, ask) stops the damage and how much damage is still possible inside the allowed scope (section 5.6: the policy does not catch harmful actions inside the allowed scope; that is why approvals and soft delete exist).
