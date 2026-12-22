from __future__ import annotations

import pickle
import tempfile
import unittest
from pathlib import Path

from scripts.global_macro_research.h6.shared_state.m3_walk_forward import (
    _atomic_pickle_dump,
    _validate_checkpoint_prefix,
)


class M3CheckpointTests(unittest.TestCase):
    def test_atomic_checkpoint_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fold_0001.pkl"
            payload = {"fold_id": "2020-01", "rows": [1, 2, 3]}
            _atomic_pickle_dump(payload, path)
            with path.open("rb") as handle:
                self.assertEqual(pickle.load(handle), payload)
            self.assertFalse(path.with_suffix(".pkl.tmp").exists())

    def test_contiguous_checkpoint_prefix_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fold_0001.pkl").write_bytes(b"one")
            (root / "fold_0002.pkl").write_bytes(b"two")
            _validate_checkpoint_prefix(root, 3)

    def test_later_checkpoint_after_gap_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fold_0002.pkl").write_bytes(b"two")
            with self.assertRaisesRegex(ValueError, "Non-contiguous"):
                _validate_checkpoint_prefix(root, 3)


if __name__ == "__main__":
    unittest.main()
