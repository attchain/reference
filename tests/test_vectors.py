"""The test vectors (vectors/*.json): the code reproduces them, and generating them again gives the same
files."""
import json
import unittest
from pathlib import Path

from attn.errors import Refused
from attn.numbers import ceil_div, cost, first_height, last_height, units, window
from attn import params
from attn.params import Params

VECTORS = Path(__file__).resolve().parent.parent / "vectors"


def load(name: str) -> dict:
    return json.loads((VECTORS / name).read_text(encoding="utf-8"))


class Numbers(unittest.TestCase):
    def test_reproduced(self):
        v = load("numbers.json")
        for c in v["ceil_div"]:
            self.assertEqual(str(ceil_div(int(c["a"]), int(c["b"]))), c["result"])
        for c in v["units"]:
            self.assertEqual(str(units(int(c["body_size"]))), c["result"])
        for c in v["cost"]:
            self.assertEqual(str(cost(int(c["n"]), int(c["price"]))), c["result"])
        for c in v["windows"]:
            w = window(int(c["height"]))
            self.assertEqual([str(w), str(first_height(w)), str(last_height(w))],
                             [c["window"], c["first_height"], c["last_height"]])


class Parameters(unittest.TestCase):
    def test_reproduced(self):
        v = load("params.json")
        for name, value in v["constants"].items():
            expected = getattr(params, name)
            got = [int(x) for x in value] if isinstance(value, list) else int(value)
            self.assertEqual(got, list(expected) if isinstance(expected, tuple) else expected, name)
        default = {k: int(x) for k, x in v["default"].items()}
        self.assertEqual(default, Params().names())
        for c in v["cases"]:
            values = {k: x for k, x in default.items() if k not in c["remove"]}
            values.update({k: int(x) for k, x in c["set"].items()})
            try:
                Params.from_names(values)
                result = "ok"
            except Refused as r:
                result = r.code
            self.assertEqual(result, c["result"], c["about"])


class Stable(unittest.TestCase):
    def test_generated_again_identically(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("make_vectors", VECTORS.parent / "tools" / "make_vectors.py")
        make_vectors = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(make_vectors)
        for name, make in make_vectors.FILES.items():
            with self.subTest(name=name):
                first, second = make_vectors.render(make), make_vectors.render(make)
                self.assertEqual(first, second)
                self.assertEqual(first.encode("utf-8"), (VECTORS / name).read_bytes())   # byte for byte


if __name__ == "__main__":
    unittest.main()
