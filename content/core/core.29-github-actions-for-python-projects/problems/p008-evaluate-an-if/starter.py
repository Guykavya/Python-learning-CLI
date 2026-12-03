def should_run(expr, ctx, status="success"):
    """Evaluate a small subset of GitHub's `if:` language. Raise ValueError for anything wrong. No eval()."""
    # TODO: 1) tokenize: && || == != ! ( ) 'strings' words (success() ... or a context path)
    #       2) parse by precedence: || loosest, then &&, then == and !=, then ! and ( )
    #       3) success()/failure()/cancelled() depend on `status`; always() is True
    return False
