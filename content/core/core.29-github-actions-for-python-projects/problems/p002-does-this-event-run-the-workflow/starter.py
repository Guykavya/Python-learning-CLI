from fnmatch import fnmatchcase  # noqa: F401  (use fnmatchcase: it is case-sensitive)


def triggers(workflow, event, branch=None):
    """Does this event (and branch) start the workflow? See the problem statement for every rule."""
    # TODO: on = workflow.get("on", workflow.get(True)); then text / list / dict; then the branch filters
    return False
