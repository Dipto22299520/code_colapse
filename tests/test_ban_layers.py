"""Decision points and layer edits, checked on a tiny random model (CPU)."""
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.mech import ban_points as bp  # noqa: E402


@pytest.mark.parametrize("code,feature,word", [
    ("a = [1]\nprint(max(a))", "c:maxmin", "max("), ("é = [2]; é.sort()", "c:sort", "sort("),
    ("import sys, math\nx = math.pi", "m:math", "math\n"), ("from collections import Counter", "c:dict", "Counter"),
    ("x = {}\ny = dict()", "c:dict", "{}"), ("print(','.join(a))", "a:join", "join(")])
def test_first_use(code, feature, word):
    assert code[bp.first_use(code, feature):].startswith(word)


def test_first_use_refuses_reused_names():
    assert bp.first_use("sum = 0\nprint(sum)", "b:sum") is None


def test_edits_do_what_they_say():
    torch = pytest.importorskip("torch")
    tf = pytest.importorskip("transformers")
    from analysis.mech.ban_layers import Probe

    torch.manual_seed(0)
    cfg = tf.Qwen2Config(vocab_size=50, hidden_size=32, intermediate_size=64, num_hidden_layers=3, num_attention_heads=4,
                         num_key_value_heads=2, tie_word_embeddings=True, initializer_range=0.3)
    model = tf.Qwen2ForCausalLM(cfg).eval()
    a, b = [random.Random(0).randrange(50) for _ in range(12)], [random.Random(1).randrange(50) for _ in range(9)]
    with torch.no_grad():
        plain = model(torch.tensor([a])).logits[0].log_softmax(-1)
    P = Probe(model)
    same = lambda x, y: torch.allclose(x, y, atol=1e-4)  # noqa: E731
    ha = P.forward(a, keep=True)
    ra = P.keep
    assert same(P.logp(ha[0]), plain)                                         # hooks change nothing by themselves
    assert same(P.logp(P.model.model.norm(ra[-1][None, None]))[0, 0], plain[-1])  # last lens = output
    assert same(P.logp(P.forward(a, attn_rows=([3, 11], (0, 12)))[0]), plain)
    assert all(torch.allclose(x.sum(), torch.tensor(8.0), atol=1e-3) for x in P.attn_out)  # attention sums to 1
    hb = P.forward(b, 3, patch={"layers": [0, 1, 2], "vec": ra})
    assert same(P.logp(hb[2, -1]), plain[-1]) and not same(P.logp(hb[0, -1]), plain[-1])  # last-layer patch = full swap
    assert torch.allclose(P.patched_last(b, ra, 2), hb[:, -1], atol=1e-3)     # the cached shortcut = the full run
    # cutting columns 2:5 everywhere = those tokens have no influence on later positions
    c = a[:2] + [(x + 1) % 50 for x in a[2:5]] + a[5:]
    cut = [[P.cut(range(3), (2, 5), 5)]]
    assert same(P.forward(a, 1, edits=cut)[0, 5:], P.forward(c, 1, edits=cut)[0, 5:])
    assert not same(P.forward(a)[0, 5:], P.forward(c)[0, 5:])
    # c, not a: this random model gives a's tokens 2:5 no attention, so cutting them changes nothing
    pc = P.logp(P.forward(c)[0])
    two = P.logp(P.forward(c, 2, edits=[cut[0], []]))
    assert same(two[1], pc) and (two[0, 5:] - pc[5:]).abs().max() > 0.05      # edits stay in their own row
