## What a good answer does

It reasons from the worst case ("the whole prompt will be printed one day") rather than from the model's good manners, and it names a **mechanism** for every category instead of a warning. It uses the chapter's measurement (six extraction attacks succeed with the key in the prompt, none without) as evidence, and it carries the idea beyond the prompt to the logs, where the same data lives much longer.

## Another way

Run the threat-model questions of section 1.1 on the prompt itself: assets (key, other customers' data), attackers (any user, any document author), trust boundary (the prompt is *inside* the model's reach, which makes it public), impact (a leaked key lets the attacker call your tools without the model at all). Then every line you keep must justify itself against that table.
