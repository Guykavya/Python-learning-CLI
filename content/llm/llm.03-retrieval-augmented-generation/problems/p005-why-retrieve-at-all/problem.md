# Why retrieve at all?

Chapter section 1. A manager asks: "The model already knows a lot. Why do we need retrieval for our support bot? Can't we just paste all our documents into every prompt, or fine-tune the model on them?"

Facts from the chapter: the Kestrel library has 22 short documents about returns, warranty, shipping and products, and **every fact in it is specific to this company** (a refund within 7 business days, free return shipping only for defective items, a $12 zip repair). The pipeline has two phases: **ingestion** (read, clean, chunk, index) and **query** (retrieve a few chunks, build a prompt with numbered sources, generate, check the citations). Retrieval can be measured (recall@k), and answers carry citations to a document and page.

Write a reply (about 200 to 300 words) in `answer.md` that explains

1. what retrieval-augmented generation fixes, and why the alternatives (only the model, the whole library in every prompt) are worse here;
2. what it does **not** fix;
3. how you would know it works.
