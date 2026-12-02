# Compare the judge with human labels

Chapter section 5.2. **Before** you trust a judge, compare its verdicts with human labels on the same answers. `cohens_kappa(a, b)` of problem p007 is given. Write `agreement_report(human, judge)`:

- `human` is a list of `bool` (True = the answer is correct); `judge` is a list of `True`, `False` or `None` (the judge's reply could not be read: an **abstention**); equal lengths, else `ValueError`;
- the **usable** pairs are those where the judge did not abstain; abstentions are reported but **excluded** from agreement and kappa;
- return a dict: `n` (all pairs), `n_used`, `abstain_rate` (abstentions / `n`, 0.0 if `n == 0`), `agreement` (share of usable pairs with equal labels, `None` if there are none), `kappa` (`cohens_kappa` of the usable labels, `None` if there are no usable pairs), `false_pass` (judge True, human False: the judge accepted a **wrong** answer), `false_fail` (judge False, human True).
