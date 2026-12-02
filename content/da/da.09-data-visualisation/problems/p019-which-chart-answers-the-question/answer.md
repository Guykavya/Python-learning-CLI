## Model answer

1. **Sorted horizontal bars**, largest on top, from zero: bars compare categories by length, which the eye reads best. Avoid a pie chart (six slices that are hard to rank).
2. **Line chart** of monthly revenue: time is ordered and the line shows the direction and the season. Avoid bars for a dense time series.
3. **Histogram or ECDF** (a box plot as a summary): they show the spread, the skew and the outliers; a bare average would hide all three.
4. **Scatter plot** (small, see-through dots if there are thousands): two numbers per customer, so the relationship is the shape of the cloud. Avoid a dual-axis line chart.
5. **100% stacked bars** (one per store): every bar has the same total, so only the shares differ. Avoid a pie per store with many slices.
6. **Diverging stacked bars**: negative answers to the left of zero, positive to the right, neutral split in the middle, so the balance is visible at once.
7. **Heatmap** with the value written in each cell and a colour bar: a number for every weekday-hour pair is a matrix. Avoid a rainbow colour map.
8. **A dot with an interval** (error bar, labelled "95% CI"): the dot shows the difference, the whisker shows how sure we are. Avoid bare bars with no uncertainty.

**Checklist: your answer should mention**
- [ ] ★ a chart and a one-sentence reason for each of the eight questions
- [ ] sorted bars (not a pie) to compare categories; 100% stacked bars for shares
- [ ] a line for change over time; a histogram or ECDF for a distribution
- [ ] a scatter plot for two numbers; a heatmap for the weekday-hour matrix
- [ ] diverging stacked bars for the 1 to 5 satisfaction scale
- [ ] a dot with an interval (error bars) to show how sure we are
- [ ] at least three charts to avoid, with the reason

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
