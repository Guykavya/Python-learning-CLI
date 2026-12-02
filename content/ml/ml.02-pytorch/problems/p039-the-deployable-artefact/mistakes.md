- **Saving the model object.** `weights_only=True` refuses it, and an unsafe load can run code.
- **Forgetting the normalisation.** The model then sees raw 0–16 pixels while it was trained on standardised ones; predictions are
  confidently wrong, with no error.
- **Recomputing mean and std from the input batch.** One image would be normalised differently from a batch; use the training values.
- **Train mode in the Predictor.** Dropout makes predictions random, and batch norm uses the batch's own statistics.
- **Accepting `(N, 64)` rows** by reshaping silently: a caller who passes the wrong layout gets nonsense instead of an error.
- **Forgetting the channel axis.** `(N, 8, 8)` into `Conv2d(1, ...)` fails or is read as one image with N channels.
