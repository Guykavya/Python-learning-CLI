def build_safe(document, rng):
    return {"tag": "document", "system": "", "messages": [{"role": "user", "content": "Extract the invoice as JSON.\n\n" + document}]}
