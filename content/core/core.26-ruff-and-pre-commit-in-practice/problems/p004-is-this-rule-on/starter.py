def is_selected(code, select, ignore):
    """True when `code` is on: the longest matching select prefix is strictly longer than the longest matching ignore prefix."""
    # TODO: find the longest matching prefix in each list (-1 for no match) and compare
    return code in select
