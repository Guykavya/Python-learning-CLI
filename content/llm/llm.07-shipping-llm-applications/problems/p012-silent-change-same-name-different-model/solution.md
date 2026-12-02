## What a good answer does

It separates three different things that are easy to blur: **who controls the change** (you, with a pinned id; the provider, behind it), **what you can observe** (plumbing metrics versus quality metrics), and **what you can do about it** (detect, diagnose, roll back). It also resists the tempting conclusion "the new numbers are better, so it is an improvement": a cheaper and faster model that cites less is a regression that looks like a win, which is exactly why the chapter's release gate looks at several signals at once.

## Where the chapter does it

- Section 6.4 simulates the silent change by swapping the *behaviour* behind a pinned id and runs the same golden set before and after. The nightly check reports `correct 0.84 to 0.66`, `wrong refusals 0.08 to 0.46`, `cited 1.00 to 0.85` and the alert names the three signals that dropped.
- Section 4.4 gives the alert rules (`citations_dropped`, `too_many_refusals`) that catch the symptom in live traffic. Section 6.3 adds the cohort comparison for canaries.
- Section 6.5 gives the migration checklist whose steps 3 and 8 (gate on the golden set, keep the old version available) are the rollback path.

## Another way

Think of it as three layers of defence against a change you did not choose: **prevent** what you can (pin, a provider-neutral adapter), **detect** the rest (scheduled golden set, quality alerts, metrics by version), **recover** quickly (rollback in one command, a second provider, a cache that is safe to flush). A strong answer says which layer each sentence belongs to.
