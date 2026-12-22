from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.global_macro_research.h6.shared_state.hmm_walk_forward import (
    _atomic_pickle_dump,
    _load_fold_checkpoint,
    _validate_checkpoint_prefix,
)


class HMMCheckpointTests(unittest.TestCase):
    def test_completed_fold_checkpoint_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fold_0001.pkl"
            payload = {
                "schema_version": "h6_hmm_fold_checkpoint_v1",
                "fold_id": "2020-01",
                "oos_parts": [pd.DataFrame({"decision_index": [1, 2]}) for _ in range(4)],
                "fit_rows": [{"fold_id": "2020-01", "status": "FITTED"} for _ in range(4)],
                "transform_rows": [{"fold_id": "2020-01"} for _ in range(4)],
                "alignment_rows": [{"fold_id": "2020-01"} for _ in range(4)],
                "train_models": {("HMM-A", "2020-01", 2, "X", 5): {"baseline": 0.1}},
                "previous_models": {("HMM-A", 2): "opaque-state"},
            }
            _atomic_pickle_dump(payload, path)
            restored = _load_fold_checkpoint(path, "2020-01")

            self.assertEqual(restored["fold_id"], "2020-01")
            self.assertEqual(len(restored["oos_parts"]), 4)
            self.assertEqual(restored["fit_rows"][0]["status"], "FITTED")
            self.assertIn(("HMM-A", 2), restored["previous_models"])
            self.assertFalse(path.with_suffix(".pkl.tmp").exists())

    def test_checkpoint_prefix_rejects_a_gap_before_later_fold(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "fold_0002.pkl").write_bytes(b"placeholder")
            with self.assertRaisesRegex(ValueError, "Non-contiguous"):
                _validate_checkpoint_prefix(root, 3)

    def test_checkpoint_prefix_accepts_contiguous_completed_prefix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "fold_0001.pkl").write_bytes(b"placeholder")
            (root / "fold_0002.pkl").write_bytes(b"placeholder")
            _validate_checkpoint_prefix(root, 3)

    def test_checkpoint_rejects_wrong_fold_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fold_0001.pkl"
            _atomic_pickle_dump(
                {
                    "schema_version": "h6_hmm_fold_checkpoint_v1",
                    "fold_id": "2020-01",
                    "oos_parts": [],
                    "fit_rows": [],
                    "transform_rows": [],
                    "alignment_rows": [],
                    "train_models": {},
                    "previous_models": {},
                },
                path,
            )
            with self.assertRaisesRegex(ValueError, "fold mismatch"):
                _load_fold_checkpoint(path, "2020-02")


if __name__ == "__main__":
    unittest.main()
