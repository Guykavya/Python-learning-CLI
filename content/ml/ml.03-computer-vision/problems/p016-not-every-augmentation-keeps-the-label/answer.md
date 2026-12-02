## Model answer

**1. Flips and labels.** An augmentation is a claim: "this transformed image has the same label and could occur at test time". For
digits both parts fail. (a) **The label changes or becomes undefined**: a mirrored 2, 3, 4, 5, 7 or 9 is not that digit (a mirrored 2 looks
like an S-shaped mark, a mirrored 5 is close to a 2), so the network is trained on wrong labels. (b) **Mirrored digits never occur** at test
time: the network spends capacity learning to recognise images it will never see, and it is pushed to be **invariant** to left-right
orientation, which is exactly the feature that separates some digits. The table shows both effects: no gain anywhere, clean accuracy
down from 0.898 to 0.841. For cats, a mirrored cat is still a cat and mirrored scenes are as likely as the originals (cats face either
way), so the flip is label-preserving **and** realistic: it doubles the effective data for free.

**2. Safe or not.**
- Vertical flip for digits: **unsafe**; a 6 becomes something like a 9, and upside-down digits do not occur.
- Any rotation for satellite images of fields: **safe**; there is no "up" in an image taken from above, and the class does not depend on
  orientation.
- Left-right flip for chest X-rays: **it depends, usually unsafe**; anatomy is asymmetric (the heart is on one side), some conditions are
  side-specific, and a flipped X-ray looks like a rare medical condition (situs inversus). Fine for some tasks (is there a fracture?),
  wrong for others (which side?).
- Colour jitter (hue) for traffic lights: **unsafe**; the colour *is* the label. Brightness changes (day/night) are fine.
- Small random crops for birds: **safe** as long as the bird stays in the frame; it teaches robustness to framing and scale.

**3. Reading the table.** Each augmentation buys robustness to **the variation it adds**, and costs accuracy where that robustness is
not needed: shifts lifted shifted-image accuracy from 0.561 to 0.841 and cost about six points on clean images; adding noise brought the
noisy column back to 0.695 and cost a little more on clean ones. With only 150 images and a fixed training budget, learning invariances
competes with learning the classes. So "best" depends on the conditions at deployment: if production images are well centred and clean,
no augmentation wins; if they are off-centre, shifts win. Evaluate on validation data that look like deployment, not only on clean images.
Differences of a point or two over 4 seeds are noise.

**4. A procedure.** (1) List the variations the deployed model will really meet (position, scale, lighting, noise, orientation). (2) For
each, check that the transform keeps the label **for this task** (domain knowledge; ask an expert for medical or legal data). (3) Augment
the training data only. (4) Build validation sets that contain the realistic variations, and compare candidate augmentations on them
over several seeds, against no augmentation. (5) Keep what helps on the conditions you care about; drop what only costs.

**Checklist: your answer should mention**
- [ ] ★ an augmentation must keep the label **for this task** (a flipped 2 is not a 2; a flipped cat is a cat)
- [ ] flipped digits never occur at test time and force left-right invariance, the feature some digits need
- [ ] a safe / unsafe / "it depends" verdict with a reason for each of the five tasks
- [ ] ★ each augmentation buys robustness to the variation it adds and costs some clean accuracy
- [ ] "best" depends on what you evaluate on: validation data that look like deployment
- [ ] procedure: list real variations, check the label survives, compare with no augmentation over seeds

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
