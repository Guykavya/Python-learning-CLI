# Seeing an algorithm run (offline, no AI)

The chapters have optional "Visualise it" prompts for an AI chat. These tools do the same job without one.

## In VS Code (already installed: Python + debugpy)

1. Click left of a line number to set a breakpoint, then press F5 and choose "Python File".
2. Step with F10 (over) and F11 (into). The Variables panel shows every list, dict and pointer as it changes.
3. Add expressions to the Watch panel, for example `arr[lo:hi+1]` or `len(stack)`.

## Extension worth installing

- **Debug Visualizer** (`hediet.debug-visualizer`): draws lists, trees and graphs while you debug.
  Install: `code --install-extension hediet.debug-visualizer`.
  Open it with "Debug Visualizer: New View", then type an expression such as `arr`. I confirmed the extension
  exists in the marketplace but have not tried it with Python; if a structure does not draw, wrap it in a
  plain list or dict first.

## In the browser (nothing to install)

- **Python Tutor** (pythontutor.com): paste a short function and step through it forwards and backwards. It
  draws the call stack and object pointers, so it suits recursion, linked lists and trees. It needs internet.

## Which to use

| You want to see | Use |
|---|---|
| Variables changing in your own solution | VS Code debugger |
| A list, tree or graph as a picture | Debug Visualizer |
| Recursion call stack, pointers | Python Tutor |
