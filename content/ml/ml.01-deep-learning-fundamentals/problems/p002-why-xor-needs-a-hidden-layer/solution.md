## Walk-through

A strong answer is a chain of three steps: one linear layer gives a straight-line boundary → XOR's classes sit on crossing diagonals,
so no line separates them → stacking linear layers is still one linear layer (`W1 W2`) → an activation between the layers bends the
map, and in the hidden space `(OR, AND)` the four points `(0,0), (1,0), (1,0), (1,1)` are separated by one line. The last layer is
then just a linear model on a better representation, which is the idea behind every deep network.
