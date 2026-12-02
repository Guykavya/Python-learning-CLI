## Hint 1

Go through the facts one by one and ask of each: "would this matter if the network had been trained from scratch?" The facts that only
matter **because** the network is pretrained are your candidates.

## Hint 2

Section 8.8 lists the failure modes; section 8.3 shows what `requires_grad=False` does not freeze; section 8.5's domain-C row shows which
option suffers most when the domains differ. For part 3, how many images is 5 points of 32?
