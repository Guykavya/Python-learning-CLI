def sort_imports(lines, stdlib, third_party):
    """isort-lite: three groups (stdlib, third party, local), sorted, one "" between groups."""
    # TODO: classify each line, drop duplicates, sort inside each group, join the groups with ""
    return list(lines)
