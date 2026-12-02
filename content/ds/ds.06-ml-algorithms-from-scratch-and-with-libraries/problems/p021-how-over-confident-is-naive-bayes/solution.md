## Walk-through

A strong answer has a chain: independence assumption → sum of per-feature log-likelihoods → correlated features counted several times →
inflated log-odds → probabilities at 0/1, ranking kept → calibrate. The duplicated-column thought experiment is the clearest demonstration:
the predictions barely move while the probabilities become even more extreme; logistic regression, which fits weights jointly, simply
splits the weight.
