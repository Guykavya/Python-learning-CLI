import re  # noqa: F401


def lint_workflow(wf):
    """Return a sorted list of policy problems of a workflow dict (four rules, exact messages: see the statement)."""
    # TODO: rule 1 permissions, rule 2 unpinned uses, rule 3 echo of a secret, rule 4 pull_request_target + checkout
    return []
