# Audit 24 — mutation audit (Round 3)

Every mutant below is a **single textual substitution** in one helper module. Each was applied to a fresh copy of this directory, and the matching test module was run with

    python -B -m pytest -q --noconftest -p no:cacheprovider -W error test_<module>.py

with bytecode writing disabled. A mutant that passes its module would be re-run on the whole directory; none did.

**Classes.** Each result is read from pytest's JUnit report:
- **assertion kill**: at least one witness failed an assertion (the failure message starts with `assert` or `AssertionError`);
- **exception kill**: witnesses failed only with other exceptions (including warnings promoted by `-W error`);
- **collection error**: no witness reached a verdict;
- **timeout**: no verdict within 120 s;
- **survivor**: every witness passed.

**Replay one row.** Copy the eight Python files of this directory into an empty directory. In the named module, replace the single occurrence of `old` with `new` (`\n` in a cell stands for a line break followed by the indentation shown). Then run the command above on `test_<module>.py`. File codes: F = `f3_steps.py`, G = `gluing_bridge.py`, R = `route_lattice.py`, D = `displacement_clock.py`. The driver that automated this was a throwaway script and is not committed.

## Summary

All counts are on the Round 3 sources.

| Slate | Mutants | Assertion kills | Exception kills | Collection errors | Timeouts | Survivors |
|---|---|---|---|---|---|---|
| Team Astra, Round 1 referee slate | 41 | 41 | 0 | 0 | 0 | 0 |
| Team Opus, Round 1 | 108 | 108 | 0 | 0 | 0 | 0 |
| Team Opus, Round 2 additions | 24 | 23 | 1 | 0 | 0 | 0 |
| Team Astra, Round 2 fresh slate (X1–X8) | 8 | 8 | 0 | 0 | 0 | 0 |
| Team Opus, Round 3 additions | 7 | 7 | 0 | 0 | 0 | 0 |
| **All slates** | 188 | 187 | 1 | 0 | 0 | 0 |

Every one of the 22 witnesses is failed by assertion by at least one mutant (between 1 and 19 each, all slates together).

**Round 1 history.** On the Round 1 sources (63845db) Team Astra's 41 trials gave 22 assertion kills, 18 survivors and one timeout (M37, 55 s on a full-suite replay). We replayed the 19 non-kills verbatim on 63845db before changing anything and confirmed all of them: 18 pass the whole suite and M37 times out at 90 s. The same sources had killed all 108 Team Opus Round 1 mutants, but that runner counted any nonzero exit as a kill and did not separate assertion kills from exceptions. Every count in this file separates them.

**Distinct programs.** Two pairs of rows from different slates produce byte-identical mutated modules: M05/F10 and M30/R27. The 188 trials are therefore 186 distinct mutated programs (checked by hashing every mutated module). All 186 are killed.

**Round 2 history (Team Astra fresh slate).** The rows X1–X8 are reconstructed from the "exact change and location" column of Team Astra's Round 2 referee report. Replayed on the Round 2 sources (bdca3e0) they reproduce the report exactly: X1, X2, X3, X5 and X7 pass the whole suite, and X4, X6 and X8 are assertion kills. The Round 3 witnesses add the five discriminating checks the report proposes (a displaced (F.14a) centre, a negative connected covariance, the exact defect `1 − sin 1`, a real non-symmetric `W`, and an imaginary amplitude under the shift); all eight are now assertion kills.

**Ports.** Rows marked *Ported* had their line rewritten by a Round 2 fix (the (F.14a) conjugation, the (F.15) endpoints, the (C.14) domain, the comparator split, the zero-mass convention, the declared model table, a renamed argument). The substitution applied there is the same fault at the same site; the Round 1 text no longer exists. The Round 3 fixes kept every targeted line, so no row needed porting in Round 3.

**The one exception kill.** N20 makes the Hermiticity guard of `compression_moments` compare `W` with its plain transpose, so the valid complex Hermitian input of witness W13 raises `ValueError` inside the witness. It is reported as an exception kill and the witness was not reshaped to turn it into an assertion.

## Witness codes

| Code | Witness |
|---|---|
| W01 | `test_f14_wigner_constant_five_and_f15_sharp_envelope` |
| W02 | `test_f13_f14a_conjugated_coefficients_pointwise_two_mode_wigner` |
| W03 | `test_c15_identity_f16_printed_coefficient_sharp_and_projected_domain` |
| W04 | `test_f17a_f17d_excluded_component_bounds_exact_and_attained` |
| W05 | `test_one_loop_boost_ratio_d21_and_f17c_value` |
| W06 | `test_d20_sin_sin_closed_form_f17f_limit_and_d49_cauchy_schwarz` |
| W07 | `test_f17b_connected_source_derivative_and_f17f_operator_limit` |
| W08 | `test_model_a_uncut_positive_and_exact_cut_margin_at_infinite_dimension` |
| W09 | `test_model_b_paper_chain_certifies_margin_while_cut_sums_diverge` |
| W10 | `test_open_cut_limit_exists_but_no_normalisable_uncut_vector` |
| W11 | `test_e15b_uncut_norm_and_e17_closed_contraction_are_a01i` |
| W12 | `test_p05_prop51_cor52_sharp_and_a01i_iff_finite_dimension` |
| W13 | `test_a02_transfer_two_nets_and_floor_sharpness` |
| W14 | `test_a03_minmax_count_and_finite_window_without_comparator` |
| W15 | `test_a03_requires_lower_semibounded_comparator_negative_control` |
| W16 | `test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction` |
| W17 | `test_twenty_pair_lattice_table_consistency` |
| W18 | `test_mogni_packets_vanishing_delay_fixed_pairing_and_d40_blowup` |
| W19 | `test_displacement_identity_weyl_relation_and_gap_compression` |
| W20 | `test_weyl_determinant_obstruction` |
| W21 | `test_capacity_phase_diagram_and_c06_c07_tradeoff` |
| W22 | `test_symmetry_breaking_gauge_quotient_and_finite_orbit_escapes` |

## Slate 1 — Team Astra Round 1 referee slate (41)

Round 1 column, from the referee report: K = assertion kill, S = survivor, T = timeout.

| ID | File | Substitution (`old` → `new`) | Ported | Round 1 on 63845db | Round 3 | Failing witnesses |
|---|---|---|---|---|---|---|
| M01 | F | `sp.factorial2(k - 1)` → `(sp.factorial2(k - 1) if k else 0)` |  | K | assertion | W01 |
| M02 | F | `sp.conjugate(vj) * ((qj - q0j)` → `vj * ((qj - q0j)` | yes | K | assertion | W02 |
| M03 | F | `(m * (1 - 2 * sp.log(m)), True)` → `(m * (1 - sp.log(m)), True)` | yes | K | assertion | W01 |
| M04 | F | `np.log1p(-m)` → `np.log1p(-m / 2)` |  | K | assertion | W01 |
| M05 | F | `first = (2 * lo + 1)` → `first = (2 * lo - 1)` |  | K | assertion | W01 |
| M06 | F | `excl_psi = perp + sum((p for p, u in zip(probs, readings) if u > ell)` → `excl_psi = perp + sum((p for p, u in zip(probs, readings) if u >= ell)` |  | S | assertion | W03 |
| M07 | F | `for p, u in zip(probs, readings) if u > ell), Fraction(0))\n    return` → `for p, u in zip(probs, readings) if u >= ell), Fraction(0))\n    return` |  | S | assertion | W03 |
| M08 | F | `psi_r_eta - psi_r` → `psi_r - psi_r_eta` |  | S | assertion | W04 |
| M09 | F | `d**2\n        * (` → `2 * d**2\n        * (` |  | K | assertion | W05 |
| M10 | F | `np.sin(jr * ys)` → `np.sin(jl * ys)` |  | K | assertion | W06 |
| M11 | G | `sp.conjugate(c)` → `c` |  | K | assertion | W08, W11 |
| M12 | G | `sp.I * eta` → `-sp.I * eta` |  | S | assertion | W08 |
| M13 | G | `max(abs(0.0 - s_center), abs(s_star - s_center))` → `abs(s_star - s_center)` |  | S | assertion | W09 |
| M14 | G | `(r - 2)` → `(r - 1)` |  | S | assertion | W09 |
| M15 | G | `1.0 / math.sqrt(2.0)` → `(-1.0 if lab == model["beta"] else 1.0) / math.sqrt(2.0)` |  | K | assertion | W09 |
| M16 | G | `(s - s0) ** 2` → `(s - np.average(s, weights=w)) ** 2` |  | K | assertion | W09 |
| M17 | G | `eta * (s - s0) / (2 * math.pi)` → `eta * (s - np.average(s, weights=w)) / (2 * math.pi)` |  | S | assertion | W09 |
| M18 | G | `and mask[model["beta"]]` → `or mask[model["beta"]]` |  | K | assertion | W09 |
| M19 | G | `return sum((chi[i] * c_entries[i] * omega[i] for` → `return sum((chi[i] * c_entries[i] * abs(omega[i]) for` |  | S | assertion | W10 |
| M20 | G | `acc += w` → `acc += Fraction(w).limit_denominator(1000)` |  | S | assertion | W11 |
| M21 | R | `e < c or e > 1` → `e < 0 or e > 1` |  | K | assertion | W12 |
| M22 | R | `if tr_a else None` → `if tr_a else Fraction(1)` | yes | S | assertion | W13 |
| M23 | R | `(-1.0 / (n - 1)) / float(f0)` → `(-1.0 / (n - 1)) / float(f0) ** (1.0 / (n - 1))` |  | S | assertion | W13 |
| M24 | R | `level + tol` → `level - tol` |  | S | assertion | W14 |
| M25 | R | `lt >= a * lh - b - 1e-10` → `lt - lt[0] >= a * (lh - lh[0]) - b - 1e-10` |  | K | assertion | W14 |
| M26 | R | `first = 0 if bad(0) else k1` → `first = k1` | yes | K | assertion | W14 |
| M27 | R | `        k1 = None` → `        k1 = k_max` | yes | S | assertion | W14, W15 |
| M28 | R | `- t * z_p` → `- t * len(cut)` |  | S | assertion | W16 |
| M29 | R | `-lower / gamma,` → `-lower / (gamma * gamma),` | yes | K | assertion | W16 |
| M30 | R | `math.floor` → `math.ceil` |  | K | assertion | W12 |
| M31 | D | `sp.Rational(1, n + 1)` → `sp.Rational(1, max(2, n + 1))` |  | S | assertion | W18 |
| M32 | D | `integ(v * (1 - v) * prof)` → `integ((1 - v) * prof)` |  | K | assertion | W18 |
| M33 | D | `integ(v**2 * expo * f1**2)` → `integ(v * expo * f1**2)` |  | K | assertion | W18 |
| M34 | D | `sum(x**2 for x in cnum)` → `sum(x**2 for x in cnum[:2])` |  | K | assertion | W18 |
| M35 | D | `np.vdot(np.array(f), np.array(g))` → `np.dot(np.array(f), np.array(g))` |  | K | assertion | W19 |
| M36 | D | `sum(abs(x) ** 2 for x in f)` → `abs(sum(f)) ** 2` |  | K | assertion | W19 |
| M37 | D | `ell - offset` → `ell + offset` |  | T | assertion | W21 |
| M38 | D | `if offset > ell:\n        return 0` → `if offset > ell:\n        return 1` |  | K | assertion | W21 |
| M39 | D | `(x + 1) ** 2 - x**2` → `(abs(x) + 1) ** 2 - x**2` |  | S | assertion | W22 |
| M40 | D | `return n_sites * sum(1 for t in t_levels if t <= ell)` → `return n_sites * sum(1 for t in t_levels if t < ell)` |  | S | assertion | W22 |
| M41 | D | `    return sum(1 for t in t_levels if t <= ell)` → `    return sum(1 for t in t_levels if t < ell)` |  | S | assertion | W22 |

## Slate 2 — Team Opus Round 1 (108)

Two Round 1 mutants were equivalent and had already been replaced in Round 1: D11 (`m^F × (m^G + m^F) = m^F × m^G`) and D13 (`numpy.linalg.eigh` reads only the lower triangle).

| ID | File | Substitution (`old` → `new`) | Ported | Round 3 | Failing witnesses |
|---|---|---|---|---|---|
| F01 | F | `return psi0, (x / delta) * psi0` → `return psi0, (x / (2 * delta)) * psi0` |  | assertion | W01, W02 |
| F02 | F | `return x**2 / (4 * delta**2) + delta**2 * p**2 / hbar**2` → `return x**2 / (4 * delta**2) + delta**2 * p**2 / (4 * hbar**2)` |  | assertion | W01 |
| F03 | F | `term *= sp.factorial2(k - 1) * var` → `term *= sp.factorial2(k) * var` |  | assertion | W01 |
| F04 | F | `[hbar**2 / (4 * dj**2) for dj in deltas]` → `[hbar**2 / (2 * dj**2) for dj in deltas]` |  | assertion | W01 |
| F05 | F | `(2 * dj) + sp.I * dj * (pj - p0j)` → `(2 * dj) - sp.I * dj * (pj - p0j)` | yes | assertion | W02 |
| F06 | F | `return m * (1.0 - 2.0 * np.log(m))` → `return m * (1.0 - 1.5 * np.log(m))` | yes | assertion | W01 |
| F07 | F | `(m * (1 - 2 * sp.log(m)), True)` → `(m * (1 - 2 * sp.log(m / 2)), True)` | yes | assertion | W01 |
| F08 | F | `return m + 2.0 * (1.0 - m) * np.log1p(-m)` → `return m + 1.0 * (1.0 - m) * np.log1p(-m)` |  | assertion | W01 |
| F09 | F | `return float(np.sqrt(5.0 * m))` → `return float(np.sqrt(3.0 * m))` |  | assertion | W01 |
| F10 | F | `first = (2 * lo + 1) * np.exp(-lo)` → `first = (2 * lo - 1) * np.exp(-lo)` |  | assertion | W01 |
| F11 | F | `overlap = sum((p * L / (L + u) for` → `overlap = sum((p * L / (L + 2 * u) for` |  | assertion | W03 |
| F12 | F | `dist2 = perp + sum((p * (u / (L + u)) ** 2 for` → `dist2 = perp + sum((p * (u / (L + u)) for` | yes | assertion | W03 |
| F13 | F | `form = sum((p * u * (L / (L + u)) ** 2 for` → `form = sum((p * u * (L / (L + u)) for` |  | assertion | W03 |
| F14 | F | `excl_psi_l = sum((p * (L / (L + u)) ** 2 for p, u in zip(probs, readings) if u > ell)` → `excl_psi_l = sum((p * (L / (L + u)) ** 2 for p, u in zip(probs, readings) if u > 2 * ell)` |  | assertion | W03 |
| F15 | F | `return float(np.sqrt(float(1 - overlap)) +` → `return float(np.sqrt(float(1 - overlap) / 2) +` |  | assertion | W03 |
| F16 | F | `exc = psi - proj @ psi` → `exc = proj @ psi` |  | assertion | W04 |
| F17 | F | `comp @ (psi_r_eta - psi_r)` → `comp @ (psi_r_eta + psi_r)` |  | assertion | W04 |
| F18 | F | `return -c_perp / (u - u_prime) ** 2` → `return -c_perp / (u - u_prime) ** 3` |  | assertion | W05 |
| F19 | F | `return sp.simplify(sp.exp(eta) * vacuum_shear_correlator(-d, sp.exp(eta) * d, c) /` → `return sp.simplify(vacuum_shear_correlator(-d, sp.exp(eta) * d, c) /` |  | assertion | W05 |
| F20 | F | `* d, c_perp) - vacuum_shear_correlator(-d, d, c_perp)\n    )` → `* d, c_perp) + vacuum_shear_correlator(-d, d, c_perp)\n    )` |  | assertion | W05 |
| F21 | F | `            -vacuum_shear_correlator(-d, d, c_perp)` → `            -vacuum_shear_correlator(-d, 2 * d, c_perp)` |  | assertion | W05 |
| F22 | F | `return float(np.exp(-(jl**2 * g_ll + jr**2 * g_rr) / 2) * np.sinh(jl * jr * g_lr))` → `return float(np.exp(-(jl**2 * g_ll + jr**2 * g_rr) / 2) * np.sin(jl * jr * g_lr))` |  | assertion | W06 |
| F23 | F | `* sp.sinh(jl * jr * g_lr)` → `* sp.sinh(jl * jr * g_lr / 2)` |  | assertion | W06 |
| F24 | F | `return sp.exp(-(s**2 * g_ll + 2 * s * t * g_lr` → `return sp.exp(-(s**2 * g_ll + s * t * g_lr` |  | assertion | W06 |
| F25 | F | `np.meshgrid(np.sqrt(2.0) * nodes, np.sqrt(2.0) * nodes` → `np.meshgrid(nodes, np.sqrt(2.0) * nodes` |  | assertion | W06 |
| F26 | F | `z2 = sum(mu * sp.exp(-s) *` → `z2 = sum(mu * sp.exp(-2 * s) *` |  | assertion | W06 |
| F27 | F | `bound = 1 / sum(mu * sp.exp(s) * len(ks)` → `bound = 1 / sum(mu * sp.exp(s / 2) * len(ks)` |  | assertion | W06 |
| G01 | G | `return {(i, i): sp.sqrt(weights[i]) for i in cut}` → `return {(i, i): weights[i] for i in cut}` |  | assertion | W08 |
| G02 | G | `sp.exp(sp.I * eta * areas[j] / (2 * sp.pi))` → `sp.exp(sp.I * eta * areas[i] / (2 * sp.pi))` |  | assertion | W08 |
| G03 | G | `return sp.simplify(norm2(vec) - 2 * sp.Abs(` → `return sp.simplify(norm2(vec) - sp.Abs(` |  | assertion | W08, W11 |
| G04 | G | `sp.pi / 2 if i == 1 else` → `sp.pi / 3 if i == 1 else` |  | assertion | W08, W11 |
| G05 | G | `weights = {i: (sp.Integer(1) if i % 2 == 0 else sp.Rational(1, 4))` → `weights = {i: (sp.Integer(1) if i % 2 == 0 else sp.Rational(1, 3))` |  | assertion | W08 |
| G06 | G | `probe = {(0, 1): 1 / sp.sqrt(2), (1, 0): 1 / sp.sqrt(2)}` → `probe = {(0, 1): 1 / sp.sqrt(2), (1, 1): 1 / sp.sqrt(2)}` |  | assertion | W08, W11 |
| G07 | G | `return z_p, resp, sp.simplify(z_p * (resp - delta / 2))` → `return z_p, resp, sp.simplify(z_p * (resp - delta / 3))` |  | assertion | W08 |
| G08 | G | `return np.exp(-((s - s_center) ** 2) / (2.0 * sigma**2)) * np.exp(-s)` → `return np.exp(-((s - s_center) ** 2) / (sigma**2)) * np.exp(-s)` |  | assertion | W09 |
| G09 | G | `return math.exp(-s_star) * math.exp(` → `return math.exp(-s_star / 2) * math.exp(` |  | assertion | W09 |
| G10 | G | `areas.append(s0 + ds * (k - 1) / (r - 2))` → `areas.append(s0 + ds * k / (r - 2))` |  | assertion | W09 |
| G11 | G | `outside = (0.0, 0.5, 0.1, 0.4)` → `outside = (0.0, 0.45, 0.1, 0.4)` |  | assertion | W09 |
| G12 | G | `"eta": 2.0 * math.pi**2,` → `"eta": 2.0 * math.pi,` |  | assertion | W09 |
| G13 | G | `return 2.0 * (1.0 - abs((1.0 + np.exp(1j * dphi)) / 2.0) ** 2)` → `return 2.0 * (1.0 - abs((1.0 + np.exp(1j * dphi)) / 2.0))` |  | assertion | W09 |
| G14 | G | `response = 2.0 * (abs(ov0) ** 2 - abs(ov_eta) ** 2)` → `response = (abs(ov0) ** 2 - abs(ov_eta) ** 2)` |  | assertion | W09 |
| G15 | G | `spread = float(np.sum(w * (s - s0) ** 2) / z_p)` → `spread = float(np.sum(w * np.abs(s - s0)) / z_p)` |  | assertion | W09 |
| G16 | G | `np.abs(np.exp(1j * eta * (s - s0) / (2 * math.pi)) - 1.0) ** 2` → `np.abs(np.exp(1j * eta * (s - s0) / (math.pi)) - 1.0) ** 2` |  | assertion | W09 |
| G17 | G | `n_out = int(np.sum(~model["inside"][mask]))` → `n_out = int(np.sum(model["inside"][mask]))` |  | assertion | W09 |
| G18 | G | `"d25_spread_bound": model["ds"] ** 2 + model["s_star"] ** 2 / (model["r"] * model["floor"]),` → `"d25_spread_bound": model["ds"] ** 2 / 4 + model["s_star"] ** 2 / (model["r"] * model["floor"]),` |  | assertion | W09 |
| G19 | G | `return delta * (2.0 * math.sqrt(w[model["alpha"]] * w[model["beta"]]) * both` → `return delta * (math.sqrt(w[model["alpha"]] * w[model["beta"]]) * both` |  | assertion | W09 |
| G20 | G | `return abs(model["eta"]) / math.pi * math.sqrt(` → `return abs(model["eta"]) / (2 * math.pi) * math.sqrt(` |  | assertion | W09 |
| G21 | G | `return sum((chi[i] * c_entries[i] * omega[i] for` → `return sum((chi[i] * c_entries[i] ** 2 * omega[i] for` |  | assertion | W10 |
| G22 | G | `return 1 / (floor * rank)` → `return 2 / (floor * rank)` |  | assertion | W10 |
| G23 | G | `        acc += w\n` → `        acc += w * w\n` |  | assertion | W11 |
| R01 | R | `if any(e < c or e > 1 for e in eigs):` → `if any(e < c / 2 or e > 1 for e in eigs):` |  | assertion | W12 |
| R02 | R | `return c * len(eigs), sum(eigs, Fraction(0)), len(eigs)` → `return c * (len(eigs) - 1), sum(eigs, Fraction(0)), len(eigs)` |  | assertion | W12 |
| R03 | R | `return w_chi / p_chi, w_chi / (c * p_chi)` → `return w_chi / p_chi, w_chi / (c * c * p_chi)` |  | assertion | W12 |
| R04 | R | `f = tr_a / z_v` → `f = tr_a / (z_v + 1)` |  | assertion | W13 |
| R05 | R | `h = sum((x**n for x in sel), Fraction(0))` → `h = sum((x ** (n + 1) for x in sel), Fraction(0))` |  | assertion | W13 |
| R06 | R | `r = sum((weights[i] ** n for i in cut), Fraction(0))` → `r = sum((weights[i] ** (n - 1) for i in cut), Fraction(0))` |  | assertion | W13 |
| R07 | R | `strong = float(h0) ** (-1.0 / (n - 1)) / float(f0)` → `strong = float(h0) ** (-1.0 / (n - 1)) / float(f0) ** 2` |  | assertion | W13 |
| R08 | R | `weak = (float(f0) ** n * float(h0))` → `weak = (float(f0) ** (n - 1) * float(h0))` |  | assertion | W13 |
| R09 | R | `a = wv[np.ix_(pos, pos)]` → `a = 1.5 * wv[np.ix_(pos, pos)]` |  | assertion | W13 |
| R10 | R | `gap = np.linalg.eigvalsh(t_mat - a * h_mat + b * np.eye(len(t_mat)))` → `gap = np.linalg.eigvalsh(t_mat - a * h_mat - b * np.eye(len(t_mat)))` |  | assertion | W14 |
| R11 | R | `return int(np.sum(eigs <= level + tol))` → `return int(np.sum(eigs <= level + 1.0))` |  | assertion | W14 |
| R12 | R | `return Fraction(0) if k == 0 else Fraction(2)` → `return Fraction(0) if k == 0 else Fraction(1)` |  | assertion | W14, W15 |
| R13 | R | `return Fraction(k)\n` → `return Fraction(k, 2)\n` |  | assertion | W14 |
| R14 | R | `return sum(1 for k in range(n_probe) if clock(k) <= ell)` → `return sum(1 for k in range(n_probe) if clock(k) < ell)` |  | assertion | W14 |
| R15 | R | `lo, hi = (lo, mid) if bad(mid) else (mid, hi)` → `lo, hi = (mid, hi) if bad(mid) else (lo, mid)` |  | assertion | W14, W15 |
| R16 | R | `return Fraction(1) if i % 2 == 0 else Fraction(1, 2)` → `return Fraction(1) if i % 2 == 0 else Fraction(1, 3)` |  | assertion | W16 |
| R17 | R | `return Fraction(1, 2 ** (i + 1))` → `return Fraction(1, 2 ** (i + 2))` |  | assertion | W16 |
| R18 | R | `return 2 * s_p**2 - m_p - t * z_p, z_p` → `return 2 * s_p**2 + m_p - t * z_p, z_p` |  | assertion | W16 |
| R19 | R | `return 2 * s_p**2 - m_p - t * z_p, z_p` → `return 2 * s_p**2 - m_p - t * m_p, z_p` |  | assertion | W16 |
| R20 | R | `SIGNED_LIMIT_S = Fraction(5, 6)` → `SIGNED_LIMIT_S = Fraction(5, 7)` |  | assertion | W16 |
| R21 | R | `return 2 * (SIGNED_LIMIT_S**2 - s_k**2) + (SIGNED_LIMIT_M - m_k)` → `return (SIGNED_LIMIT_S**2 - s_k**2) + (SIGNED_LIMIT_M - m_k)` |  | assertion | W16 |
| R22 | R | `return -lower / gamma, -lower / (gamma * c)` → `return -lower / gamma, -lower / gamma` | yes | assertion | W16 |
| R23 | R | `"A02": (False, "A02 => F and F is false"),` → `"A02": (True, "A02 => F and F is false"),` | yes | assertion | W17 |
| R24 | R | `("F", "A01ii"): "the cycle net` → `("A01ii", "F"): "the cycle net` |  | assertion | W17 |
| R25 | R | `table[(p, q)] = ("separated", seps) if seps else ("open", None)` → `table[(p, q)] = ("separated", seps[:1]) if seps else ("open", None)` |  | assertion | W17 |
| R26 | R | `return float(np.linalg.norm(p - np.eye(len(p)), 2))` → `return float(np.linalg.norm(p - 0.5 * np.eye(len(p)), 2))` |  | assertion | W13 |
| R27 | R | `return math.floor(trace_bound / c)` → `return math.ceil(trace_bound / c)` |  | assertion | W12 |
| D01 | D | `BUMP = TAU**3 * (1 - TAU) ** 3` → `BUMP = TAU**3 * (1 - TAU) ** 2` |  | assertion | W18 |
| D02 | D | `val = (sp.exp(s_exp) - m * val) / s_exp` → `val = (sp.exp(s_exp) + m * val) / s_exp` |  | assertion | W18 |
| D03 | D | `return sp.Rational(1, n + 1)` → `return sp.Rational(1, n + 2)` |  | assertion | W18 |
| D04 | D | `total += coeff * tau_power_exp_integral(n, (m - lowest) * L)` → `total += coeff * tau_power_exp_integral(n, (m - lowest + 1) * L)` |  | assertion | W18 |
| D05 | D | `shift = sp.exp(-2 * i * L)` → `shift = sp.exp(-i * L)` |  | assertion | W18 |
| D06 | D | `"qF": integ(v * f1**2) / L,` → `"qF": integ(v * f1**2) / L**2,` |  | assertion | W18 |
| D07 | D | `"omega": integ(v**2 * (f1 * g - g1 * prof)),` → `"omega": integ(v * (f1 * g - g1 * prof)),` |  | assertion | W18 |
| D08 | D | `"mF": L * integ(v * (1 - v) * prof),` → `"mF": L * integ(v * prof),` |  | assertion | W18 |
| D09 | D | `"mG": L * integ(v * (1 - v) * g),` → `"mG": L * integ((1 - v) * g),` |  | assertion | W18 |
| D10 | D | `"radF": integ(v**2 * expo * f1**2) / (8 * L),` → `"radF": integ(v**2 * expo * f1**2) / (4 * L),` |  | assertion | W18 |
| D11 | D | `c2 = [x**2 / norm2 for x in cnum]` → `c2 = [abs(x) / sum(abs(y) for y in cnum) for x in cnum]` |  | assertion | W18 |
| D12 | D | `2 * sp.integrate(f1**2, (TAU, 0, 1))` → `sp.integrate(f1**2, (TAU, 0, 1))` |  | assertion | W18 |
| D13 | D | `ops[k] = f * a.conj().T - np.conj(f) * a` → `ops[k] = np.conj(f) * a.conj().T - f * a` |  | assertion | W19 |
| D14 | D | `ops[k] = e * num` → `ops[k] = e * (num + 0.5 * eye)` |  | assertion | W19 |
| D15 | D | `return 2.0 * float(np.imag(np.vdot(np.array(f), np.array(g))))` → `return 1.0 * float(np.imag(np.vdot(np.array(f), np.array(g))))` |  | assertion | W19 |
| D16 | D | `return float(sum(e * abs(x) ** 2 for e, x in zip(eps, f)))` → `return float(sum(e * abs(x) for e, x in zip(eps, f)))` |  | assertion | W19 |
| D17 | D | `return 1.0 - math.exp(-sum(abs(x) ** 2 for x in f))` → `return 1.0 - math.exp(-sum(abs(x) for x in f))` |  | assertion | W19 |
| D18 | D | `a = sp.diag(*[omega**k for k in range(d)])` → `a = sp.diag(*[omega ** (2 * k) for k in range(d)])` |  | assertion | W20 |
| D19 | D | `while used + m * e <= budget:` → `while used + m * e < budget:` |  | assertion | W21 |
| D20 | D | `    if budget < 0:\n        return 0\n` → `    if budget < 0:\n        return 1\n` |  | assertion | W21 |
| D21 | D | `return 1 + sum(1 for e in costs if offset + e <= ell)` → `return sum(1 for e in costs if offset + e <= ell)` |  | assertion | W21 |
| D22 | D | `if sum(e * n for e, n in zip(costs, occ)) <= ell:` → `if sum(e * n for e, n in zip(costs, occ)) < ell:` |  | assertion | W21 |
| D23 | D | `return [(1 - Fraction(1, 2**k)) * Fraction(1, 2**k) for k in range(1, n_modes + 1)]` → `return [Fraction(1, 2**k) for k in range(1, n_modes + 1)]` |  | assertion | W21 |
| D24 | D | `q = float(np.sum(eps * (np.abs(h) ** 2 + np.abs(g) ** 2)))` → `q = float(np.sum(eps * (np.abs(h) ** 2)))` |  | assertion | W21 |
| D25 | D | `return [s / 2 for s in costs_partial_sums]` → `return [s for s in costs_partial_sums]` |  | assertion | W21 |
| D26 | D | `total += 2 * x + 1` → `total += 2 * x + 2` |  | assertion | W22 |
| D27 | D | `ratio = (ell - t) / mu` → `ratio = (ell - t) / (2 * mu)` |  | assertion | W22 |
| D28 | D | `return mu * ((x + 1) ** 2 - x**2)` → `return mu * ((x + 1) ** 2 + x**2)` |  | assertion | W22 |
| D29 | D | `return n_sites * sum(1 for t in t_levels if t <= ell)` → `return (n_sites + 1) * sum(1 for t in t_levels if t <= ell)` |  | assertion | W22 |
| D30 | D | `return sum(1 for t in t_levels if t <= ell)` → `return sum(1 for t in t_levels if t <= 2 * ell)` |  | assertion | W22 |
| D31 | D | `return sum(1 for x in range(-x_max, x_max + 1) for t in t_levels if mu * x * x + t <= ell)` → `return sum(1 for x in range(-x_max, x_max + 1) for t in t_levels if mu * x * x + t < ell)` |  | assertion | W22 |

## Slate 3 — Team Opus Round 2 additions (24)

Single edits in the helpers added or rewritten in Round 2: the cross-Wigner transform, the printed (F.16) form, the `M^⊥` component, the envelope endpoints, the (F.17b) and (F.17f) helpers, the absolute-sum form of (4.42), the comparator tail and count, the negative control, the Hermitian guard, the tower shift, clock and group averaging, and the declared model table.

| ID | File | Substitution (`old` → `new`) | Ported | Round 3 | Failing witnesses |
|---|---|---|---|---|---|
| N01 | F | `sp.conjugate(f.subs(x, x + y)) * g.subs(x, x - y)` → `f.subs(x, x + y) * sp.conjugate(g.subs(x, x - y))` |  | assertion | W02 |
| N02 | F | `sp.conjugate(v[j]) * v[k]` → `v[j] * v[k]` |  | assertion | W02 |
| N03 | F | `kern(int(m == j), int(m == k), m)` → `kern(int(m == k), int(m == j), m)` |  | assertion | W02 |
| N04 | F | `((qj - q0j) / (2 * dj)` → `((qj - q0j) / dj` |  | assertion | W01, W02 |
| N05 | F | `np.sqrt(float(L / ell)) / 2` → `np.sqrt(float(L / ell) / 2)` |  | assertion | W03 |
| N06 | F | `dist2 = perp + sum(` → `dist2 = sum(` |  | assertion | W03 |
| N07 | F | `excl_psi = perp + sum(` → `excl_psi = sum(` |  | assertion | W03 |
| N08 | F | `if m == 0.0:\n        return 0.0` → `if m == 0.0:\n        return 1.0` |  | assertion | W01 |
| N09 | F | `if m == 1.0:\n        return 1.0` → `if m == 1.0:\n        return 0.0` |  | assertion | W01 |
| N10 | F | `-sp.re(sp.expand_complex(d2))` → `sp.re(sp.expand_complex(d2))` |  | assertion | W07 |
| N11 | F | `sp.diff(sp.log(z), jl, jr)` → `sp.diff(z, jl, jr)` |  | assertion | W07 |
| N12 | F | `sp.limit(expect / j**2, j, 0)` → `sp.limit(expect / j, j, 0)` |  | assertion | W07 |
| N13 | F | `(np.sin(j * lam) / j - lam)` → `(np.sin(j * lam) - lam)` |  | assertion | W07 |
| N14 | F | `sin_op(a_mat) @ (sin_op(b_mat) @ psi)` → `sin_op(a_mat) @ (sin_op(a_mat) @ psi)` |  | assertion | W07 |
| N15 | G | `abs(chi[i] * c_entries[i] * omega[i])` → `chi[i] * c_entries[i] * omega[i]` |  | assertion | W10 |
| N16 | R | `tail = 0 if (bad(0) and k1 == 1) else k1` → `tail = k1` |  | assertion | W14 |
| N17 | R | `a * h_eigs(k) - b <= ell` → `a * h_eigs(k) - b < ell` |  | assertion | W14, W15 |
| N18 | R | `return -float(k)` → `return float(k)` |  | assertion | W15 |
| N19 | R | `return traces[0].real, traces[1].real` → `return traces[0].real, traces[0].real` |  | assertion | W13 |
| N20 | R | `np.allclose(w, w.conj().T` → `np.allclose(w, w.T` |  | exception | W13 (ValueError) |
| N21 | D | `{(x + k, j): c` → `{(x, j): c` |  | assertion | W22 |
| N22 | D | `(t_levels[j] + mu * x * x)` → `(t_levels[j] + mu * x)` |  | assertion | W22 |
| N23 | D | `max(xs_u) - min(xs_v) + 1)` → `max(xs_u) - min(xs_v))` |  | assertion | W22 |
| N24 | R | `"A01ii": (True, "the net is eventually I; canonical amplitude stipulated"),\n        "A02": (True, "S = H_D: f = h = 1"),` → `"A01ii": (False, "the net is eventually I; canonical amplitude stipulated"),\n        "A02": (True, "S = H_D: f = h = 1"),` |  | assertion | W17 |

## Slate 4 — Team Astra Round 2 fresh slate (8)

Reconstructed from the Round 2 referee report. Round 2 column: our replay on bdca3e0 (K = assertion kill, S = survivor), which matches the report.

| ID | File | Substitution (`old` → `new`) | Ported | Round 2 on bdca3e0 | Round 3 | Failing witnesses |
|---|---|---|---|---|---|---|
| X1 | F | `sp.conjugate(vj) * ((qj - q0j) / (2 * dj) + sp.I * dj * (pj - p0j) / hbar)` → `sp.conjugate(vj) * (qj / (2 * dj) + sp.I * dj * pj / hbar) - vj * (q0j / (2 * dj) + sp.I * dj * p0j / hbar)` |  | S | assertion | W02 |
| X2 | F | `return sp.nsimplify(sp.simplify(-sp.re(sp.expand_complex(d2))))` → `return sp.nsimplify(sp.Abs(sp.simplify(-sp.re(sp.expand_complex(d2)))))` |  | S | assertion | W07 |
| X3 | F | `return float(np.linalg.norm((np.sin(j * lam) / j - lam) * coeff))` → `return float(np.linalg.norm((np.sin(j * lam) / j - lam) * coeff)) / 2` |  | S | assertion | W07 |
| X4 | R | `"count_bound": comparator_count_bound(neg, 1.0, 0.0, 1.0, n),` → `"count_bound": comparator_count_bound(lambda k: abs(neg(k)), 1.0, 0.0, 1.0, n),` |  | K | assertion | W15 |
| X5 | R | `if not np.allclose(w, w.conj().T, rtol=0.0, atol=1e-14):` → `if not np.allclose(w.imag, -w.imag.T, rtol=0.0, atol=1e-14):` |  | S | assertion | W13 |
| X6 | D | `{(x + k, j): c for` → `{(x + abs(k), j): c for` |  | K | assertion | W22 |
| X7 | D | `{(x + k, j): c for` → `{(x + k, j): c.conjugate() for` |  | S | assertion | W22 |
| X8 | F | `sp.conjugate(v[j]) * v[k]` → `sp.conjugate(v[j]) * sp.conjugate(v[k])` |  | K | assertion | W02 |

## Slate 5 — Team Opus Round 3 additions (7)

Single edits in the lines added or rewritten in Round 3: the conjugation in `tower_inner` (R3), the exact default of `count_below` and the `k_max` guards of `comparator_violations` (R4), and the domain partial sums of the negative control (R1).

| ID | File | Substitution (`old` → `new`) | Ported | Round 3 | Failing witnesses |
|---|---|---|---|---|---|
| P01 | D | `c.conjugate() * v[key]` → `c * v[key]` |  | assertion | W22 |
| P02 | R | `tol: float = 0.0` → `tol: float = 1e-12` |  | assertion | W14 |
| P03 | R | `if k_max < 0:` → `if k_max < -1:` |  | assertion | W14 |
| P04 | R | `if k_max == 0:\n        return` → `if k_max == 1:\n        return` |  | assertion | W14 |
| P05 | R | `return (0, 0) if bad(0) else (None, None)` → `return (0, None) if bad(0) else (None, None)` |  | assertion | W14 |
| P06 | R | `Fraction(1, (j + 1) ** 2)` → `Fraction(1, j + 1)` |  | assertion | W15 |
| P07 | R | `sum((j * x for j, x in enumerate(x2))` → `sum((x for j, x in enumerate(x2))` |  | assertion | W15 |
