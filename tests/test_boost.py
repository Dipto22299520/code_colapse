"""Attention boost while sampling, checked on a tiny random model (CPU)."""
import math
import random
import sys
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")
tf = pytest.importorskip("transformers")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collapse import boost  # noqa: E402


def tiny():
    torch.manual_seed(0)
    cfg = tf.Qwen2Config(vocab_size=50, hidden_size=32, intermediate_size=64, num_hidden_layers=3, num_attention_heads=4,
                         num_key_value_heads=2, tie_word_embeddings=True, initializer_range=0.3)
    return tf.Qwen2ForCausalLM(cfg).eval()


def test_factor():
    assert boost.factor("boost-16") == 16 and boost.factor("boost-0.5") == 0.5
    with pytest.raises(ValueError):
        boost.factor("boost-0")


def test_boost_1_is_the_plain_model_and_boost_matches_the_layer_code():
    from analysis.mech.ban_layers import Probe

    model = tiny()
    ids = [random.Random(0).randrange(50) for _ in range(12)]
    # plain greedy decoding, no cache, before any hook is added
    want, cur = [], list(ids)
    with torch.no_grad():
        for _ in range(6):
            want.append(int(model(torch.tensor([cur])).logits[0, -1].argmax()))
            cur.append(want[-1])
    B = boost.Booster(model, eos={-1})
    assert B.generate(ids, (2, 5), 1.0, 1, 0.0, 6)[0] == want

    got = B.generate(ids, (2, 5), 8.0, 1, 0.0, 6)[0]
    P = Probe(model)  # the other implementation: full forward pass, edit from the end of the sentence on
    cur = list(ids)
    for g in got:
        h = P.forward(cur, 1, edits=[[{"layers": set(range(3)), "cols": (2, 5), "from": 5, "add": math.log(8)}]])
        assert int(P.logp(h[0, -1]).argmax()) == g
        cur.append(g)
    assert got != want  # and the boost does change this model's output


def test_sampling_is_repeatable_and_stops_at_the_end_token():
    B = boost.Booster(tiny(), eos={7})
    ids = [random.Random(1).randrange(50) for _ in range(10)]
    a = B.generate(ids, (1, 4), 4.0, 5, 1.0, 20, seed=3)
    assert a == B.generate(ids, (1, 4), 4.0, 5, 1.0, 20, seed=3) and a != B.generate(ids, (1, 4), 4.0, 5, 1.0, 20, seed=4)
    assert len({tuple(r) for r in a}) > 1 and all(7 not in r and len(r) <= 20 for r in a)
    assert B.mask is None


def test_sentence_span():
    class Tok:  # one token per character
        def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
            return {"input_ids": [ord(c) for c in text], "offset_mapping": [(i, i + 1) for i in range(len(text))]}
        chat_template = None
    t = {"task_id": "t", "statement": "Add.", "ban": {"phrase": "Do not sort."}}
    ids, (a, b) = boost.sentence_span(Tok(), t, "chat")
    assert "".join(map(chr, ids[a:b])) == "Constraint: Do not sort."
    with pytest.raises(ValueError):
        boost.sentence_span(Tok(), {"statement": "Add."}, "chat")
