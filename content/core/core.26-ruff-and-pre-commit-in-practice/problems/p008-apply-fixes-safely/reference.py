def apply_edits(source, edits):
    for start, end, _text in edits:
        if start < 0 or start > end or end > len(source):
            raise ValueError(f"bad edit range: {(start, end)}")
    ordered = sorted(edits, key=lambda edit: (edit[0], edit[1]))
    for previous, current in zip(ordered, ordered[1:]):
        if current[0] < previous[1]:
            raise ValueError(f"edits overlap: {previous} and {current}")
    result = source
    for start, end, text in reversed(ordered):
        result = result[:start] + text + result[end:]
    return result
