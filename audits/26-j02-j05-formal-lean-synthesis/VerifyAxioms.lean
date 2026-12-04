-- SPDX-License-Identifier: MIT
import J02Lattice
import J05Pincer
import FibonacciCollapse
import ObstructionBlueprints
import CommutatorAndWielandtWintner

/-! Axiom inventory for every authored public theorem. The package policy
accepts declarations and imports only. Replay these commands from this
directory using the stdin invocation in PROOF.md.

#print axioms J02.f_to_i
#print axioms J02.i_to_f
#print axioms J02.f_to_ii
#print axioms J02.f_to_a02
#print axioms J02.a02_to_i
#print axioms J02.comparator_window_bound
#print axioms J02.a03_to_f
#print axioms J02.i_to_ii
#print axioms J02.i_to_a02
#print axioms J02.a02_to_f
#print axioms J02.a02_to_ii
#print axioms J02.a03_to_i
#print axioms J02.a03_to_ii
#print axioms J02.a03_to_a02
#print axioms J02.compressed_mass_can_decrease
#print axioms J02.finite_window_evaluations
#print axioms J02.f_not_a03
#print axioms J02.i_not_a03
#print axioms J02.ii_not_a03
#print axioms J02.a02_not_a03
#print axioms J02.compact_has_a03
#print axioms J02.signed_net_error
#print axioms J02.infinite_has_ii
#print axioms J02.infinite_cut_evaluations
#print axioms J02.ii_not_f
#print axioms J02.ii_not_i
#print axioms J02.ii_not_a02
#print axioms J02.identity_trace_escapes
#print axioms J02.identity_subtraction_pos
#print axioms J02.identity_subtraction_neg
#print axioms J02.identity_subtraction_precludes_limit
#print axioms J02.uniform_margin_forces_finite_rank
#print axioms J02.markov_quarter
#print axioms J02.exterior_markov_sharp
#print axioms J02.golden_parameter_not_rational
#print axioms J02.golden_gap_factorization
#print axioms J02.golden_sharp_envelope
#print axioms J02.qPositive_iff_bracket
#print axioms J02.qLt_trichotomy
#print axioms J02.qLt_trans
#print axioms J02.qLt_irrefl
#print axioms J02.golden_power_below_markov
#print axioms J02.golden_attains_envelope
#print axioms J02.golden_optimizer_witness

#print axioms J05Pincer.spectral_split
#print axioms J05Pincer.compact_tail_and_floor
#print axioms J05Pincer.effect_cs
#print axioms J05Pincer.sharp_escape_pincer
#print axioms J05Pincer.sharp_escape_of_tail_cap
#print axioms J05Pincer.compress_coordinate_effect
#print axioms J05Pincer.plane_positive_contraction
#print axioms J05Pincer.sharp_planar_witness
#print axioms J05Pincer.planar_energy_cap_gap
#print axioms J05Pincer.spectral_vector_pincer_of_cap
#print axioms J05Pincer.spectral_vector_pincer
#print axioms J05Pincer.compactness_escape_pincer

#print axioms FibonacciCollapse.occupied_spec
#print axioms FibonacciCollapse.occupied_nodup
#print axioms FibonacciCollapse.vectors_spec
#print axioms FibonacciCollapse.vectors_nodup
#print axioms FibonacciCollapse.tuple_spec
#print axioms FibonacciCollapse.tuple_representation
#print axioms FibonacciCollapse.tuples_nodup
#print axioms FibonacciCollapse.oddCount_eq_zero_of_lt
#print axioms FibonacciCollapse.sum_oddCount_eq_fib
#print axioms FibonacciCollapse.oddCount_le_fib_sub_one
#print axioms FibonacciCollapse.weighted_tuple_spec
#print axioms FibonacciCollapse.weighted_gap
#print axioms FibonacciCollapse.weighted_fib_bound
#print axioms FibonacciCollapse.weighted_collapse

#print axioms Blueprint.signed_prefixes
#print axioms Blueprint.conditional_sum_zero
#print axioms Blueprint.square_envelope
#print axioms Blueprint.hilbert_schmidt_prefix
#print axioms Blueprint.dyadic_absolute_lower
#print axioms Blueprint.blockIndex_permutation
#print axioms Blueprint.reordered_block_excursion
#print axioms Blueprint.absolute_sums_unbounded
#print axioms Blueprint.dyadic_grouped_oscillation
#print axioms Blueprint.grouped_prefixes_have_no_limit
#print axioms Blueprint.hermitian_parametrization
#print axioms Blueprint.trace_words_real
#print axioms Blueprint.trace_difference_hs
#print axioms Blueprint.alt_trace_le
#print axioms Blueprint.commutator_of_square
#print axioms Blueprint.alt_equality_iff
#print axioms Blueprint.strict_psd_example
#print axioms Blueprint.indefinite_equality_example

#print axioms WW.re_inner_commutator_eq_zero
#print axioms WW.im_inner_commutator_eq
#print axioms WW.uncertainty_bounds
#print axioms WW.pauli_selfAdjoint
#print axioms WW.pauli_sharpness
#print axioms WW.trace_commutator_zero
#print axioms WW.finite_scalar_zero
#print axioms WW.commutator_power
#print axioms WW.power_norm_inequality
#print axioms WW.wielandt_wintner
#print axioms WW.polynomial_commutator
#print axioms WW.rational_zero_commutator
#print axioms WW.polynomial_unit_witness
#print axioms WW.unit_commutator_power
#print axioms WW.unit_commutator_impossible
#print axioms WW.central_unit_commutator_impossible
#print axioms WW.Triangular.matrix_units_do_not_commute
#print axioms WW.Triangular.scalar_commutator_zero
-/
