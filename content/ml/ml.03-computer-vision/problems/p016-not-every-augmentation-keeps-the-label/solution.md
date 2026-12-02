## Walk-through

An augmentation is a statement about the task: "these two images have the same label and both can occur". Whether that statement is
true depends on the domain, so the choice is made with domain knowledge first and measurements second. The chapter's table shows the
trade-off: robustness to a variation is bought with accuracy on the conditions that did not need it, and a label-changing transform (the
flip) buys nothing at all. Evaluating under the conditions you expect after deployment is what turns "augmentation helps" from a slogan
into a decision.
