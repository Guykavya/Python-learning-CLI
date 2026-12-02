def feature_names(pipe):
    return list(pipe[:-1].get_feature_names_out())
