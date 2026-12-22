from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.hmm_sequences import contiguous_runs, sequence_lengths, filter_with_gaps
from scripts.global_macro_research.h6.shared_state.hmm_model import fit_diagonal_hmm, HMM_SEEDS, DiagonalGaussianHMM, _forward_backward
from scripts.global_macro_research.h6.shared_state.hmm_alignment import align_centroids, project_prior_hmm_a_centroids
from scripts.global_macro_research.h6.shared_state.hmm_inputs import _fit_robust_matrix, fit_hmm_a, transform_hmm_a_raw, fit_hmm_b, transform_hmm_b, HMM_B_COLUMNS
from scripts.global_macro_research.h6.shared_state.coordinates import MACRO_FEATURES, WINDOWS
from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS


class _ToyFilter:
    n_states=2
    startprob_=np.array([0.6,0.4])
    transmat_=np.array([[0.9,0.1],[0.2,0.8]])
    def filter_one(self,x,previous,*,transition=True):
        prior=np.asarray(previous)@self.transmat_ if transition else np.asarray(previous)
        likelihood=np.array([np.exp(-0.5*(x[0]+1)**2),np.exp(-0.5*(x[0]-1)**2)])
        posterior=prior*likelihood
        return posterior/posterior.sum()


class HMMCoreTests(unittest.TestCase):
    def test_registered_seeds_are_exact(self):
        self.assertEqual(HMM_SEEDS,(29,30,31,32,33))

    def test_contiguous_runs_split_at_every_missing_canonical_position(self):
        positions=np.array([0,1,3,4,8,9,10])
        runs=contiguous_runs(positions)
        self.assertEqual([x.tolist() for x in runs],[[0,1],[2,3],[4,5,6]])
        self.assertEqual(sequence_lengths(positions),[2,2,3])

    def test_one_row_sequence_is_kept_as_emission_run(self):
        self.assertEqual(sequence_lengths(np.array([1,4,5])),[1,2])

    def test_filtered_recursion_resets_after_gap_and_never_bridges(self):
        model=_ToyFilter()
        x=np.array([[-1.0],[1.0],[-1.0]])
        post,resets,reasons,_,_=filter_with_gaps(model,x,np.array([10,11,13]))
        self.assertTrue(np.allclose(post.sum(axis=1),1.0))
        self.assertEqual(resets.tolist(),[True,False,True])
        self.assertEqual(reasons.tolist(),["INITIAL","CONTINUATION","GAP_RESET"])
        restarted=model.filter_one(x[2],model.startprob_,transition=False)
        self.assertTrue(np.allclose(post[2],restarted))

    def test_filtered_output_at_t_does_not_depend_on_future_observations(self):
        model=_ToyFilter()
        first,_,_,_,_=filter_with_gaps(model,np.array([[-1.0],[1.0]]),np.array([1,2]))
        changed,_,_,_,_=filter_with_gaps(model,np.array([[-1.0],[-100.0]]),np.array([1,2]))
        self.assertTrue(np.allclose(first[0],changed[0]))

    def test_hungarian_alignment_is_global_and_handles_permutation(self):
        previous=np.array([[0.,0.],[10.,10.],[20.,20.]])
        current=previous[[2,0,1]]
        mapping,cost=align_centroids(previous,current)
        self.assertEqual(mapping.tolist(),[2,0,1])
        self.assertEqual(cost.shape,(3,3))
        self.assertTrue(np.allclose(cost[np.arange(3),np.argsort(mapping)],0.0))

    def test_train_only_robust_scaler_does_not_use_oos_values(self):
        train=pd.DataFrame({"a":[0.,1.,2.,3.,4.],"b":[10.,11.,12.,13.,14.]})
        med,scale=_fit_robust_matrix(train,["a","b"])
        changed=pd.DataFrame({"a":[0.,1.,2.,3.,4.,1e9],"b":[10.,11.,12.,13.,14.,-1e9]})
        med2,scale2=_fit_robust_matrix(changed.iloc[:5],["a","b"])
        self.assertTrue(np.array_equal(med,med2))
        self.assertTrue(np.array_equal(scale,scale2))



    def test_hmm_a_pca_is_train_only_and_oos_uses_frozen_transform(self):
        rng=np.random.default_rng(99)
        columns=[f"{iid}__h{window}" for iid in TARGET_IDS for window in WINDOWS]+list(MACRO_FEATURES)
        train=pd.DataFrame(rng.normal(size=(180,len(columns))),columns=columns)
        transform,train_x=fit_hmm_a(train)
        altered=train.iloc[:5].copy()
        altered.iloc[0,:]=1e7
        oos_x=transform_hmm_a_raw(altered,transform)
        self.assertEqual(train_x.shape[1],transform.pca.n_components_)
        self.assertTrue(np.isfinite(oos_x).all())
        transform2,_=fit_hmm_a(train.copy())
        self.assertTrue(np.allclose(transform.pca.components_,transform2.pca.components_))


    def test_hmm_a_centroids_reconstruct_into_common_m0_space(self):
        rng=np.random.default_rng(101)
        columns=[f"{iid}__h{window}" for iid in TARGET_IDS for window in WINDOWS]+list(MACRO_FEATURES)
        train=pd.DataFrame(rng.normal(size=(180,len(columns))),columns=columns)
        transform,train_x=fit_hmm_a(train)
        class Model:
            means_=train_x[:2].copy()
        projected=project_prior_hmm_a_centroids(Model(),transform,transform)
        self.assertEqual(projected.shape,(2,transform.pca.n_components_))
        self.assertTrue(np.isfinite(projected).all())

    def test_hmm_b_train_transform_is_frozen_for_extreme_oos_values(self):
        rng=np.random.default_rng(7)
        train=pd.DataFrame(rng.normal(size=(160,len(HMM_B_COLUMNS))),columns=HMM_B_COLUMNS)
        transform,_=fit_hmm_b(train)
        oos=train.iloc[:3].copy()
        oos.iloc[0,:]=1e8
        transformed=transform_hmm_b(oos,transform)
        self.assertTrue(np.isfinite(transformed).all())
        self.assertTrue(np.allclose(transform.medians,np.median(train.to_numpy(),axis=0)))
        self.assertTrue(np.allclose(transform.scales,np.quantile(train.to_numpy(),.75,axis=0)-np.quantile(train.to_numpy(),.25,axis=0)))


    def test_one_row_sequence_contributes_no_transition_count(self):
        model=DiagonalGaussianHMM(
            startprob_=np.array([0.5,0.5]),
            transmat_=np.array([[0.8,0.2],[0.2,0.8]]),
            means_=np.array([[-1.0],[1.0]]),
            covars_=np.array([[1.0],[1.0]]),
            converged_=True,n_iter_=1,log_likelihood_=0.0,n_states=2)
        x=np.array([[-1.0],[-0.8],[1.0]])
        gamma,xi,ll=_forward_backward(model,x,[1,2])
        self.assertEqual(gamma.shape,(3,2))
        self.assertAlmostEqual(float(xi.sum()),1.0,places=8)
        self.assertTrue(np.isfinite(ll))

    def test_train_oos_boundary_continues_only_when_adjacent(self):
        model=_ToyFilter()
        previous=np.array([0.8,0.2])
        x=np.array([[0.5]])
        continued,resets,_,_,_=filter_with_gaps(
            model,x,np.array([11]),initial_posterior=previous,previous_position=10)
        self.assertFalse(bool(resets[0]))
        expected=model.filter_one(x[0],previous)
        self.assertTrue(np.allclose(continued[0],expected))

    def test_hmm_emits_valid_filtered_probabilities(self):
        rng=np.random.default_rng(42)
        x=np.vstack([rng.normal(-1,0.25,(180,2)),rng.normal(1,0.25,(180,2))])
        model=fit_diagonal_hmm(x,[180,180],2)
        self.assertIsNotNone(model)
        post=model.filter_sequences(x,[180,180])
        self.assertTrue(np.isfinite(post).all())
        self.assertTrue(np.all(post>=0))
        self.assertTrue(np.allclose(post.sum(axis=1),1.0,atol=1e-8))
        self.assertTrue(model.converged_)


if __name__=="__main__":
    unittest.main()
