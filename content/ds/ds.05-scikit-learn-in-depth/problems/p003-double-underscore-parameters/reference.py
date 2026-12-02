def set_alpha(pipe, value):
    pipe.set_params(ridge__alpha=value)
    return pipe
