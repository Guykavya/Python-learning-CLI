# Undo beats a perfect approval

Chapter sections 4.1, 4.3, 4.4 and 5.5. Your team is adding three new tools to the file agent and arguing about approvals:

| tool | what it does |
|---|---|
| `rename` | renames a file inside `notes/` |
| `empty_trash` | permanently deletes everything in `.trash` |
| `email_summary` | sends a summary of the notes to an address the model chooses |

Teammate A: *"To be safe, every action should ask the person first, renames included."*
Teammate B: *"Approvals are enough. If the person approved it, it is their responsibility."*

Using the chapter's `injected` run with the **careless approver** (section 5.5: the person approved the trash of `notes/`, and the restore brought both files back) as evidence, write in `answer.md` (about 250 to 350 words):

1. what goes wrong with A's plan, and with B's;
2. for each of the three tools: does it need a person, how strict should the approval be, and what can make it reversible (or why it cannot be);
3. why the chapter says that **undo beats a perfect approval**.

## Example

A sentence in the expected style: *"In the careless run the approval layer failed completely: the person said yes to trashing notes/. What saved the files was not the question but the fact that the trash keeps them."*
