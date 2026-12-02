## Walk-through

Everything follows from one fact: a tokeniser trades **vocabulary size** for **sequence length**. The vocabulary is paid for in
parameters (embedding and output layer, both `V × C`); the length is paid for in compute (every layer runs on every token, attention on
every pair of tokens) and in how much text fits in the context window. Words sit at the cheap-sequence end but fail on unseen words,
which become `<unk>`; characters never fail but make sequences long. BPE is a dial between the two that keeps the characters' guarantee,
and byte-level BPE extends the guarantee to every possible text. The right number of merges is a measurement, not a rule.
