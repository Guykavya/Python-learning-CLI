## Model answer

`pickle` (and so `joblib`) stores the **data** of an object (its attributes: learned numbers, parameters) and, for the class, only a **reference by name**: the module path and class name, for example `carlib.CarAge`. It does **not** store the code of the class. When the file is loaded, Python imports that module and looks for the class by name, then fills in the saved attributes.

A class written in a notebook cell or in the script that was run directly lives in the module called `__main__`, so the reference says `__main__.CarAge`. In the API process `__main__` is the API's own script, which has no `CarAge`: hence "Can't get attribute 'CarAge' on <module '__main__'>". The loading process must be able to import the **same module path** that held the class when it was saved.

The fix: put the class in a real, importable module (for example `carlib.py`, or a package installed in both environments), import it there in the training code (`from carlib import CarAge`) and train again, so the pickle refers to `carlib.CarAge`. The API installs or copies the same `carlib` version and loads the file. Treat the module as part of the model artefact and version them together.

Also match the library versions: a pipeline pickled with one scikit-learn (and pandas/NumPy) version can fail to load or behave differently with another, so record the versions in a sidecar file and check them at load time (the `Predictor` of problem 45 refuses a different scikit-learn version).

**Checklist: your answer should mention**
- [ ] ★ pickle stores attribute values and a class reference by module and name, not the code
- [ ] ★ a class from a notebook/script lives in `__main__`, which the API process does not have
- [ ] the fix: a real importable module, used in training, shared with (or installed in) the API
- [ ] the module and the file are versioned together
- [ ] library versions (scikit-learn, pandas, NumPy) must match; record them next to the model

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
