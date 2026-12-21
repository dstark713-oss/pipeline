from __future__ import annotations

import unittest
import pandas as pd

from scripts.global_macro_research.h6.shared_state.h6_common import (
    monthly_expanding_folds, select_profile_training_observations,
)


class EDAStatesCommonTests(unittest.TestCase):
    def test_monthly_folds_are_expanding_and_chronological(self):
        dates = pd.date_range('2020-01-01', periods=75, freq='D').astype(str)
        folds = monthly_expanding_folds(dates)
        self.assertEqual([f.fold_id for f in folds], ['2020-02', '2020-03'])
        self.assertEqual(len(folds[0].train_indices), 31)
        self.assertGreater(len(folds[1].train_indices), len(folds[0].train_indices))

    def test_train_profile_purge_and_anchor_dedup(self):
        frame = pd.DataFrame({
            'decision_date': ['2019-12-01', '2019-12-02', '2019-12-03'],
            'IMOEX__H5': [.01, .02, .03],
            'IMOEX__H5__end_date': ['2019-12-05', '2019-12-06', '2019-12-10'],
            'IMOEX__source_anchor': ['a', 'a', 'c'],
        })
        selected = select_profile_training_observations(frame, 'IMOEX', 5, '2019-12-08')
        self.assertEqual(selected['decision_date'].dt.strftime('%Y-%m-%d').tolist(), ['2019-12-02'])
        self.assertEqual(selected['IMOEX__H5'].tolist(), [.02])


if __name__ == '__main__':
    unittest.main()