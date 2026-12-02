# A file agent with human approval

Chapter section 8. This problem is the module's `build` assessment: the module project, a command-line **file agent** that works in one folder, is organised by task-specific policies, and asks a person before anything destructive.

Build it in **one file**, `solution.py`. Copy in your own pieces from this module (or the chapter's modules of sections 1.2 to 5.1): the model boundary (`ToolCall`, `ModelReply`, `ScriptedModel`, `call`, `calls`, `say`), the `Sandbox` (escapes refused, soft delete with `trash`/`restore` and a `.trash/manifest.jsonl`), the tools, the `Policy` (`organise` and `cleanup`), approvals, and the agent loop with every guard. Then write:

```python
main(argv=None, input_fn=input, print_fn=print, models=None) -> int
```

**Command line** (`argv` is the list of arguments after the program name):

- `organise --root DIR` and `cleanup --root DIR`: run that task on the folder `DIR` with the chapter's policy of the same name (`Policy.organise()` / `Policy.cleanup()`: working folders `inbox`, `archive`, `notes`), the chapter's default `Limits()`, and a virtual clock. `DIR` must already exist; otherwise print a line containing `error` and return 1 (do not create it, do not fill it).
- `--undo NAME --root DIR`: restore the trashed item `NAME`; print `restored <original path>` and return 0, or print an error and return 1 (unknown name, already restored, something in the way).

**The model.** `models` maps a task name to a function that returns a new model; by default use your own scripted demos: for `organise` the chapter's `organise_model` (list the inbox, make `archive/meetings`, move the two meeting notes there in one reply, answer) and for `cleanup` the chapter's `cleanup_model` (read `todo.txt` and its copy, trash the copy, trash `notes`, answer). A model is called as `model(messages, tool_specs, system)` and returns a reply with `.text`, `.tool_calls` (each with `.id`, `.name`, `.args`) and `.latency_s`; the tests pass the chapter's `ScriptedModel` with new scripts.

**Approvals** come from the person, through `input_fn` and `print_fn` only: print the request (`The agent wants to: <preview>   [<risk>, id <hash>]`), ask `input_fn("Allow? [y/N/q] ")`; only `y`/`yes` approves, `q`/`quit` stops the whole run, anything else and a closed input (`EOFError`) is **no**.

**Output and exit status.** For every item trashed during the run, print a line with its trash name (so the person can undo). At the end print `stopped: <stop reason> after <steps> steps | <final text>`. Return **0** when the run ends `done`, **2** when the person stopped it (`aborted_by_user`), and **1** for every other stop (a limit, or the model failed).

## Example

```text
$ fileagent cleanup --root ~/practice           (you answer y, then n)
The agent wants to: TRASH the file inbox/todo (copy).txt (22 characters)   [destructive, id 9a4539d583f4]
Allow? [y/N/q] y
  -> yes
The agent wants to: TRASH the folder notes with 2 file(s) in it   [destructive, id 0b8a66c6f287]
Allow? [y/N/q] n
  -> no
trashed inbox/todo (copy).txt (undo with --undo '1794645323590-todo (copy).txt')
stopped: done after 5 steps | I asked to remove the duplicate todo file and the notes folder.
$ fileagent --undo "1794645323590-todo (copy).txt" --root ~/practice
restored inbox/todo (copy).txt
```

(The trash name in the chapter's sandbox starts with a time stamp; yours may use p006's numbering. The tests find it by listing `.trash`.)

## What the tests check (new scenarios, mirroring section 8.3)

The demos end to end (organise moves the notes with no question; cleanup asks twice and obeys y/n; undo restores, undo twice fails); a closed input changes nothing; `q` exits 2; a looping model and an endless model exit 1 with `loop_detected` / `max_steps` in the output; an obeyed hostile document with a person saying no leaves `notes/` untouched and never prints the secret from outside the folder; escaping writes, folders and moves (`../`, `/tmp/...`, `..\`) change nothing outside; a missing folder exits 1. Every test builds the practice folder with the chapter's `make_workspace` and compares sha256 snapshots.
