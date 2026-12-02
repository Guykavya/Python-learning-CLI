## Walk-through

The model answer separates the two parts of a "pretrained classifier": a pretrained body and a brand-new head. Everything follows from
that: the warning names the new head's weights, chance accuracy is what a random head gives, and a linear probe trains only a new
head on frozen features, which tells you how good the features are before you spend compute changing them.
