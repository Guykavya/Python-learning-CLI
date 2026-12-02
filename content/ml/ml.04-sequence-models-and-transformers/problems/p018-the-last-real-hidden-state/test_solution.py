import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence

from solution import last_states


def test_small_example():
    outputs = torch.arange(24.0).reshape(2, 3, 4)
    got = last_states(outputs, torch.tensor([3, 1]))
    assert got.tolist() == [[8.0, 9.0, 10.0, 11.0], [12.0, 13.0, 14.0, 15.0]], (
        f"got {got.tolist()}: row b is outputs[b, lengths[b] - 1]; sequence 1 has length 1, so its state is at step 0.")
    assert last_states(outputs, [1, 3]).tolist() == [[0.0, 1.0, 2.0, 3.0], [20.0, 21.0, 22.0, 23.0]], "lengths may be a list of ints."


def test_equals_pack_padded_sequence_and_running_alone():
    torch.manual_seed(0)
    emb = nn.Embedding(10, 8, padding_idx=0).double()
    gru = nn.GRU(8, 16, batch_first=True).double()
    seqs = [[3, 4, 5, 6, 7], [2, 1, 4], [5, 9], [8, 8, 8, 8, 1]]
    lengths = torch.tensor([len(s) for s in seqs])
    padded = torch.tensor([s + [0] * (5 - len(s)) for s in seqs])
    with torch.no_grad():
        out, _ = gru(emb(padded))
        got = last_states(out, lengths)
        packed = pack_padded_sequence(emb(padded), lengths, batch_first=True, enforce_sorted=False)
        _, h_packed = gru(packed)
        alone = torch.stack([gru(emb(torch.tensor([s])))[1][0, 0] for s in seqs])
    assert tuple(got.shape) == (4, 16), f"expected (B, H) = (4, 16), got {tuple(got.shape)}."
    torch.testing.assert_close(got, h_packed[0], atol=1e-10, rtol=0, msg="must equal the final state from pack_padded_sequence.")
    torch.testing.assert_close(got, alone, atol=1e-10, rtol=0, msg="must equal each sequence run on its own, without padding.")


def test_works_for_an_lstm_and_a_batch_of_one():
    torch.manual_seed(1)
    lstm = nn.LSTM(3, 5, batch_first=True)
    x = torch.randn(1, 6, 3)
    out, (h, _) = lstm(x)
    torch.testing.assert_close(last_states(out, torch.tensor([6])), h[0], msg="a full-length sequence's last state is h_n.")
    torch.testing.assert_close(last_states(out, torch.tensor([2])), lstm(x[:, :2])[1][0][0], msg="length 2: the state after step 1.")
