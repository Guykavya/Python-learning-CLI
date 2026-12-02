# Silent errors

Chapter section 13.2. Loud errors (an exception) are easy: you fix them. The dangerous bugs **run fine and give wrong numbers**. Three cases from a used-car price service:

1. The service builds a **NumPy array** from the request (`np.array([[2019, 46100, 2, ...]])`) and the order of the fields was changed in a refactoring. No error; prices are nonsense.
2. A request with the city `"Bengalooru"` (a spelling variant) comes in. The one-hot encoder was built with `handle_unknown="ignore"`. No error; the price is plausible but the city effect is silently missing.
3. The training table had `price_lakh` (lakh rupees). A new data source delivers prices in **rupees**; the data team retrains on the mixed table. No error; the model's predictions drift and its error figures look odd.

Write an explanation (about 200-300 words) in `answer.md`. For each case say **why it is silent** and name **one concrete check** that would catch it (in the service, in the tests or in monitoring). Finish with the general principle behind all three.

## After you answer

Compare with the model answer and tick the checklist.
