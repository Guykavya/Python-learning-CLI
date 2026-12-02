## What a good answer does

It matches the setting to the **need for consistency or diversity**, gives a reason in terms of the job, and corrects the belief "temperature 0 means right". It also separates two things people mix up: testing **your code** (a fake, deterministic by construction) and measuring **the model's quality** (evaluation, a later module).

## Another way

Change one setting at a time and check the provider's documentation for the exact ranges and the order in which temperature and top-p are applied; some newer models ignore or restrict these settings. A judge at temperature 0 is also better for reproducible evaluation numbers, but you should still check its agreement with human labels.
