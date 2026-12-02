## What a good answer does

It starts from the **author of the text**, not from the model: the attacker is whoever can write an email, so the user is the victim, not the adversary. It maps each of the three conditions to a concrete part of the feature (inbox, incoming mail, send button), and it picks a control that works **even if the model is fully fooled** (a person approves outgoing mail), not a request to the model.

## Another way

Draw the data flow instead: strangers -> inbox -> model context -> draft -> send. Mark where trust changes (inbox -> context) and where data leaves (send). Every arrow you can cut or put a person on is a control. Section 5.1 of the chapter lists the more automatic versions: recipient allow-lists, budgets and output handling.
