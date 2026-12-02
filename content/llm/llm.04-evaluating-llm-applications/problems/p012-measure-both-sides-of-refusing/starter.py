def refusal_rates(records):
    refused = sum(r["refused"] for r in records)
    return {"false_answer_rate": 0.0, "n_unanswerable": 0, "wrong_refusal_rate": refused / max(1, len(records)), "n_answerable": len(records)}
