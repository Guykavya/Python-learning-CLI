# Explain: why a bridge, and when

A teammate has a slow Python program and says: "Everyone says Rust is fast and safe. Let us rewrite the
whole thing in Rust, or at least call Rust from Python for the slow parts. Why would that work, and are there
cases where it would not?"

Write your answer in `answer.md`, in your own words, as if you were talking to your teammate. About 200 to 350
words is enough. Cover these four things:

1. **Memory.** How does Python free memory, how does Rust do it, and what is the price of each?
2. **The bridge.** Why can Rust code be called from Python, and what happens at the border when a call crosses it?
3. **Threads.** What does the GIL have to do with this story?
4. **The decision.** Give a concrete case where the bridge **does not help** (name a measurement or a calculation
   from the chapter), and the steps you would take before writing any Rust.

When you are done, read the model answer and rate yourself with the checklist at the end of it.
