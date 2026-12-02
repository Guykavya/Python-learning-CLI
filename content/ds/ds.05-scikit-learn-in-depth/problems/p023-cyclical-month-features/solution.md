## Walk-through

Month 12: angle 360 degrees, point `(0, 1)`. Month 1: 30 degrees, `(0.5, 0.866)`. Month 6: 180 degrees, `(0, -1)`. Distances: December to January on the circle is `sqrt(0.5^2 + 0.134^2) = 0.518`; December to June is the diameter, `2.0`. With plain month numbers the same pairs are `11` and `6` apart: the plain number says December is the farthest month from January and *closer* to June than to January.

## The lesson

For anything that wraps around (month, hour, weekday, wind direction) use the sine and the cosine of the angle. One column alone cannot work: the sine of month 2 and month 4 are equal, so two columns are needed to tell the points of the circle apart.
