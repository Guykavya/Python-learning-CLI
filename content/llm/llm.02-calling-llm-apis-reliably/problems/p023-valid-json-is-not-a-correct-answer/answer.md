## Model answer

**What each layer proves.** The parser proves the reply contains one JSON object. The **schema checks shape**: the right fields, types and ranges, a currency from the list. The rule proves an **invariant**: the total equals the sum of the lines. **Grounding checks presence**: the vendor and the invoice number appear somewhere in the document. None of these says the values are the **right** ones.

**Why this reply passed.** The document mentions two invoices. The model took the invoice number `INV-000` and the date `2024-03-01` from the "previous invoice" sentence. Both are well-formed, so the schema is happy; the total still matches the lines, so the rule is happy; and `INV-000` really appears in the document, so grounding is happy. **A value can be present but wrong**: grounding only asks "is it in the text?", not "is it the value for this field?". The date is not even grounded by our check.

**Measuring accuracy.** The 99.4% measures **validity**: how often the reply is well-formed and passes our checks. Accuracy needs **labelled examples**: a set of real (or realistic) documents with the correct invoices written by a human, and a comparison field by field (exact match for the number and date, tolerance for amounts). That gives accuracy per field and shows systematic errors such as "picks the wrong invoice when two are mentioned". Add a sample of production replies reviewed by a person, and keep the hard cases in the evaluation set (llm.04). Validation stays essential: it stops garbage; evaluation tells you how good the non-garbage is.

**Checklist: your answer should mention**
- [ ] **schema checks shape** (types, fields, ranges), not truth
- [ ] the total rule checks an invariant; **grounding checks presence**
- [ ] ★ **a value can be present but wrong** (INV-000 and the 2024 date come from the other sentence)
- [ ] ★ 99.4% measures validity, not accuracy
- [ ] accuracy needs **human labels or an evaluation set**, compared field by field

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
