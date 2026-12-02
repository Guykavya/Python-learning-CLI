## Model answer

**1. SUM skips text.** Excel adds 10 + 5 + 3.5 = **18.5** and skips the text `"7"` (and the blank), without a warning. In pandas, `pd.to_numeric(s, errors="coerce").sum()` converts `"7"` to 7 first and gives **25.5**; a plain `s.sum()` on the object column
would try to add numbers and text and raise an error or concatenate. A column of numbers stored as text therefore gives Excel totals that are too small.

**2. AVERAGE ignores blanks, not zeros.** Excel's `AVERAGE` of the column skips the text `"7"` and the blank: (10 + 5 + 3.5) / 3 = **6.17**. In pandas, after `pd.to_numeric(..., errors="coerce")`, `.mean()` skips only the NaN: 25.5 / 4 = **6.375**; with the blank filled with 0 (`fillna(0)`) it gives 25.5 / 5 = **5.10**.
One column, three averages: whether text counts and whether a blank is "missing" or "zero" decides the number.

**3. ROUND goes away from zero.** `ROUND(2.5, 0)` is **3** and `ROUND(-2.5, 0)` is **-3**. Python's `round(2.5)` and `Series.round()` use round-half-to-even and give **2** (and -2); `round(3.5)` is 4 in both.

**4. Criteria are case-insensitive but exact about spaces.** `SUMIFS(..., "North")` includes the rows `North` and `north`, but not `"North "`. In pandas, `df[df["region"] == "North"]` is case-sensitive and gives a smaller sum (it misses `north`);
it also misses `"North "`, the same as Excel.

**Checklist: your answer should mention**
- [ ] ★ for each rule, a pandas expression and the different number it gives
- [ ] SUM skips text numbers (18.5 against 25.5 after conversion)
- [ ] a blank is not 0 in AVERAGE (Excel 6.17; pandas 6.375, or 5.10 with fillna(0))
- [ ] ROUND half away from zero against Python's half to even
- [ ] case-insensitive criteria in Excel against case-sensitive `==`; the trailing-space trap
- [ ] neither tool is wrong: they follow different rules

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
