## Approach

Build the answer around one idea, **trust follows authorship**: GitHub gives secrets and write rights to code written by
people with rights in the repository, and none to code from a fork. Each of the five questions is that idea applied to a
different place: the event (`pull_request`), the exception made for trusted jobs (`pull_request_target`), the way the
exception goes wrong (checking out the pull request), the size of the token (`permissions`), and the code of the actions you
call (pinning). See `answer.md` for the full text.

## Code

Not applicable (an explanation). The facts come from chapter sections 6.1, 6.2, 6.3 and 6.4. The linter of section 6.5 (problem
p006) checks the last two mechanically.

## Complexity

Not applicable.

## Another way

Think of a house with a safe. A visitor from outside (a fork) may come into the hall and read a notice board (read-only), but
the safe is in another room. `pull_request_target` is a door into the safe room that you open for the caretaker's own,
checked tasks (putting a label on a parcel). If you also let the visitor's own parcel be opened and run in that room, you gave the
visitor the key. The GitHub documentation is the authority on the exact rules, and it does change details.
