import json

import pytest
import torch
import torch.nn.functional as F
from transformers import BertConfig, BertForSequenceClassification, BertTokenizer

from solution import Classifier, save_artifact

WORDS = ["good", "great", "bad", "awful", "film", "movie", "the", "a", "was", "not", "very", "plot"]
CFG = {"labels": ["negative", "positive"], "max_len": 16}


def build():
    vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"] + WORDS
    tok = BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)
    torch.manual_seed(0)
    model = BertForSequenceClassification(BertConfig(vocab_size=len(vocab), hidden_size=32, num_hidden_layers=2,
                                                     num_attention_heads=2, intermediate_size=64, max_position_embeddings=16))
    with torch.no_grad():
        model.classifier.weight.normal_(0, 1.0)            # a head with clear opinions, so probabilities differ between texts
    return model.eval(), tok


@pytest.fixture(scope="module")
def saved(tmp_path_factory):
    model, tok = build()
    d = tmp_path_factory.mktemp("art") / "nested" / "sentiment_model"
    save_artifact(d, model, tok, CFG, {"accuracy": 0.9})
    return d, model, tok


def test_files_and_metadata(saved):
    d, _, _ = saved
    names = {f.name for f in d.iterdir()}
    assert {"config.json", "ftclf.json"} <= names, f"files {sorted(names)}: save_pretrained the model and write ftclf.json."
    assert any(n.startswith("tokenizer") for n in names), "save the tokeniser too (tokenizer.save_pretrained)."
    meta = json.loads((d / "ftclf.json").read_text(encoding="utf-8"))
    assert meta["config"]["labels"] == CFG["labels"] and meta["config"]["max_len"] == 16, "store the configuration (labels, max_len)."
    assert meta["metrics"] == {"accuracy": 0.9}, "store the metrics as given."
    assert meta["versions"]["torch"] == torch.__version__ and "transformers" in meta["versions"], "record the library versions."


def test_loaded_classifier_matches_the_model(saved):
    d, model, tok = saved
    texts = ["a good film", "the plot was very bad", "not great"]
    enc = tok(texts, padding=True, return_tensors="pt")
    with torch.no_grad():
        want = F.softmax(model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"]).logits, dim=1)
    got = Classifier(d).predict(texts)
    assert len(got) == 3 and set(got[0]) >= {"label", "confidence", "probs"}, "one dict per text with label, confidence and probs."
    for g, w in zip(got, want):
        assert torch.allclose(torch.tensor(g["probs"]), w, atol=1e-5), "the loaded model must give the in-memory model's probabilities."
        assert g["label"] == CFG["labels"][int(w.argmax())] and abs(g["confidence"] - float(w.max())) < 1e-5, "The label must be the name at the argmax of the probabilities and confidence the max probability."
        assert type(g["confidence"]) is float, "use Python floats (JSON-friendly)."


def test_padding_inside_a_batch_does_not_change_the_answer(saved):
    clf = Classifier(saved[0])
    alone = clf.predict("a good film")[0]["probs"]
    in_batch = clf.predict(["a good film", "the film was not very good and the plot was very very bad"])[0]["probs"]
    assert torch.allclose(torch.tensor(alone), torch.tensor(in_batch), atol=1e-5), (
        "the probabilities of a text changed when it was padded inside a batch: pass the attention_mask to the model.")


def test_long_text_is_truncated(saved):
    out = Classifier(saved[0]).predict("good " * 40)
    assert len(out) == 1 and abs(sum(out[0]["probs"]) - 1) < 1e-5, "a text longer than 16 tokens must be truncated (max_length)."


@pytest.mark.parametrize("bad", ["", "   ", [], ["ok", 3], "x" * 6000, 5])
def test_input_validation(saved, bad):
    with pytest.raises(ValueError):
        Classifier(saved[0]).predict(bad)
