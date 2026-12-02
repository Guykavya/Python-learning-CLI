def refusal_rates(records):
    unans = [r for r in records if not r["answerable"]]
    ans = [r for r in records if r["answerable"]]
    return {"false_answer_rate": sum(not r["refused"] for r in unans) / len(unans) if unans else None, "n_unanswerable": len(unans),
            "wrong_refusal_rate": sum(r["refused"] for r in ans) / len(ans) if ans else None, "n_answerable": len(ans)}
