## Model answer

The two numbers measure different things. Generated questions are built from the document's sentences, so they **share the document's words**: **lexical overlap favours keyword retrieval**, and a keyword matcher looks excellent on them. Real users paraphrase ("is anyone available at the weekend?" for "Monday to Saturday"), make typos and ask what the templates never thought of. The 44 hand-written questions include such phrasing, so 0.71 is the more honest estimate of what customers will experience, and 0.97 mostly measures how closely the questions copy the text. There is **no real user phrasing** in the synthetic set, and it covers only the few facts the templates know.

It is still useful. It is cheap and plentiful, so it gives **coverage**: a regression test that every product's weight and rating is retrievable, run on every change, and a way to find documents or chunks that are badly extracted (a product whose own template question fails). It can also grow quickly when new documents are added.

Use it safely: keep it **out of the headline number** (report hand-written and synthetic scores separately, with the `source` tag), **dedupe against the hand-written set** so one fact is not counted twice (same gold document and phrase), validate every case (the gold phrase must really be in the gold document), read a sample by eye, and never tune on it and then report it as the final score. Use synthetic cases for coverage and smoke tests, hand-written (ideally real, logged) questions for the number you show.

**Checklist: your answer should mention**
- [ ] ★ **lexical overlap favours keyword retrieval** (questions copy the document's words)
- [ ] **no real user phrasing**; narrow coverage of the templates
- [ ] ★ useful for **coverage and regression, not the headline number**
- [ ] **dedupe against hand-written** cases and validate the gold answers
- [ ] report the two sets separately (tag the source)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
