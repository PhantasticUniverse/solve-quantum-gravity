# Mutation Audit

This catalogue contains **80 single-edit mutations** across the three Audit 29 helper modules (`C01`–`C33` in `conical_spin2_heat_kernel.py`, `H01`–`H29` in `higher_d_conical_split.py`, and `K01`–`K18` in `kerr_spin_stiffness.py`). Each entry is a `[old, new]` literal pair with a unique anchor in its helper module and a strictly distinct AST.

## Coverage Summary

- **`C01`–`C33` (`conical_spin2_heat_kernel`):** Gilkey $a_4$ Ricci/endomorphism/bundle-curvature weights (`Ric^2`, `R E`, `E^2`, `Omega^2`); 2D $S^2$ Hodge/ghost/Lichnerowicz endomorphism signs and Euler–Maclaurin/spectral coefficients; Fursaev–Miele $S^2_\beta$ dipole eigenfunction exponent, Levi-Civita sign, symmetrization sign, pole-integrability exponent, and binomial cap-mass integral coefficients; all-spins $A_1$ comparison (`spin_3/2` and `spin_2` jumps); $C_\alpha \times S^2$ conical $a_2$/$a_4$ prefactors and blunt-cone cross-term normalization; Fursaev (1994) scalar $c_2(\alpha)$ formula; 4D Schwarzschild off-shell $D_2$ Ricci/trace couplings, ghost/Hodge sign, and graviton-minus-2-ghosts combination; four-lever Sen decomposition signs (`fm_j`, `2 - beta_g`, `gam_s - 1`, `W = -c_M`).
- **`H01`–`H29` (`higher_d_conical_split`):** Tangherlini spin-connection components ($\omega^0{}_{10}, \omega^i{}_{1i}$), sectional curvatures ($k_{01}, k_t$), rough Laplacian connection term, and Hawking period $\beta_H$; general-$D$ off-shell $E_2$ diagonal/off-diagonal Ricci couplings and $F_4$ bundle-curvature sign; isolated area-Hessian diagnostic $B$ (`-2 Q_T`, $C^{-1}$ trace sign, $\nabla^2 E_2$ sign); 6D curvature contractions ($C_3, J$), on-shell-vanishing $X$ trace weight ($1/6 \to 1/4$), all 6 rows of Ageev Table 3, derivative coefficient $-317/1680$, variational factor $-8$, and $K_6^{\text{ext}} - K_6^{\text{cone}}$ sign; universal radius Jacobian $J_n$ area power, $w_D$, $c_M^{\text{cl}}$, $c_M^{\text{ADM}}$, and 6D median base `2 -> 3`.
- **`K01`–`K18` (`kerr_spin_stiffness`):** Kerr outer radius sign, Christodoulou area denominator, branch discriminant, and Hawking temperature factor; 3D spin Hessian discriminant, $\partial/\partial(\chi^2)$ exponent, `mpmath.iv` base stiffness `8 -> 4`, and parallel stiffness $(1-\chi^2)^{-3/2}$ factor; Myers–Perry spin parameter $a_i$ factor and generating-function $\alpha_D$ factor; 4D Lichnerowicz curvature sign, linearized Kerr $h^{(J)}_{t\phi}$ $\sin^2\theta$ power, and linearized Ricci de Donder sign; Sylvester determinant `8 -> 4` and soft-mode prefactor `-1/2 -> -1`; Hintz indicial polynomial damping sign, discriminant sign, and constraint-block invertibility.

## Initial Survivors Fixed Before Final Replay

The first blind replay killed 68/79 initial mutants (with 3 non-unique literal anchors disambiguated and 8 genuine test survivors):

- `C16` (subleading `-8 -> +8` in the dipole cap-mass binomial series) survived because the initial test checked only coarse inequality bounds (`< 0.49`, `> 0.49999`). Fixed by cross-checking `dipole_north_pole_mass_interval("1.5", "0.25")` against independent `mpmath.quad` quadrature to `< 1e-12`.
- `C26` and `C27` (off-shell Ricci/trace couplings in 4D Schwarzschild $D_2$) survived because the initial test asserted only inequality (`!=`) of $O(\varepsilon^2)$ terms. Fixed by asserting all exact rational $O(\varepsilon^2)$ coefficients (`D2_offshell = 14/3`, `D2_lichnerowicz = 38/3`, `D1_gravity_ghost = 8/5`, `D1_hodge_vector = 4/15`, and `graviton_minus_2ghosts_offshell = 22/15`, independently matching 't Hooft–Veltman's $\frac{7}{10} R_{\mu\nu}^2 + \frac{1}{60} R^2$).
- `K07` (`base_stiff` `8 -> 4` in `certify_subextremal_stiffness_intervals`) survived because comparisons were relative to the function's own `base_stiff`. Fixed by asserting `rows[0]["base_stiff"]` against an independent computation of $8\pi^2 / 100$ to `< 1e-40`.
- `K10` (`alpha_d` `8 -> 4` in `myers_perry_generating_function_check`) survived because all three internal evaluators shared `alpha_d`. Fixed by asserting an independent closed-form isotropic value $(1 + 8\pi^2/(D-3))^{-3/2}$ at $C = I_3, h = 0, t = 1$ to `< 1e-14`.
- `K16`, `K17`, and `K18` (Hintz indicial polynomial/discriminant signs and constraint-block diagonal entry) survived because the test did not assert `indicial_poly(nu_pm) == 0` or `det(P_cd)` / decoupled constraint invertibility. Fixed by verifying `poly_at_roots == (0, 0)`, decoupling the first constraint mode in `l_cd`, and asserting `constraint_block_det == (gamma_c + 1)(gamma_c + 2)`.

## Reproducible Mutation Catalogue

Run the shell block below from the repository root with the Python audit environment active. It validates a clean baseline first (fast-fail on broken baseline), isolates every mutant in a throwaway temporary directory, enforces a 120-second timeout per run, requires an explicit assertion failure (`AssertionError` / `assert`), checks pairwise-distinct ASTs, and deletes all temporary directories on exit.

```json
{
  "conical_spin2_heat_kernel": [
    ["scalar_geom = (5 * rsc**2 - 2 * p2 + 2 * c2) * dim_bundle", "scalar_geom = (5 * rsc**2 + 2 * p2 + 2 * c2) * dim_bundle"],
    ["+ 60 * rsc * e_mat.trace()", "+ 30 * rsc * e_mat.trace()"],
    ["+ 180 * (e_mat * e_mat).trace()", "+ 90 * (e_mat * e_mat).trace()"],
    ["+ 30 * omega_sq.trace()", "+ 15 * omega_sq.trace()"],
    ["# Hodge 1-form (-nabla^2 + Ric): E = -Ric\n    e1_hodge = sp.diag(*[-p for p in ric])", "# Hodge 1-form (-nabla^2 + Ric): E = -Ric\n    e1_hodge = sp.diag(*ric)"],
    ["# Gravity de Donder ghost (-nabla^2 - Ric): E = +Ric\n    e1_ghost = sp.diag(*ric)", "# Gravity de Donder ghost (-nabla^2 - Ric): E = +Ric\n    e1_ghost = sp.diag(*[-p for p in ric])"],
    ["out[a, c] = sp.simplify(r_part - (ric[a] + ric[c]) * h[a, c])\n        return out\n\n    e2_lich = _matrix_in_basis(lich_endomorphism, basis2)", "out[a, c] = sp.simplify(r_part + (ric[a] + ric[c]) * h[a, c])\n        return out\n\n    e2_lich = _matrix_in_basis(lich_endomorphism, basis2)"],
    ["sp.Rational(7, 480) * s_var**2 / b**4", "sp.Rational(7, 240) * s_var**2 / b**4"],
    ["sp1h = (2 * sp0[0], sp.simplify(2 * sp0[1] - 4 * sp.pi * 2), 2 * sp0[2])", "sp1h = (2 * sp0[0], sp.simplify(2 * sp0[1] - 4 * sp.pi * 1), 2 * sp0[2])"],
    ["sp.simplify(3 * sp0[1] - 4 * sp.pi * (2 + 6))", "sp.simplify(3 * sp0[1] - 4 * sp.pi * (2 + 4))"],
    ["sp.simplify(3 * sp0[2] + 4 * sp.pi * 6 * (2 / b**2))", "sp.simplify(3 * sp0[2] + 4 * sp.pi * 6 * (1 / b**2))"],
    ["phi = sp.cos(th) ** gamma * sp.exp(sp.I * gamma * tau)", "phi = sp.cos(th) ** (gamma + 1) * sp.exp(sp.I * gamma * tau)"],
    ["eps_tensor = sp.Matrix([[0, sp.cos(th)], [-sp.cos(th), 0]])", "eps_tensor = sp.Matrix([[0, sp.cos(th)], [sp.cos(th), 0]])"],
    ["h_tensor = sp.simplify(nab_v + nab_v.T)", "h_tensor = sp.simplify(nab_v - nab_v.T)"],
    ["pole_exponent = 2 * gamma - 3", "pole_exponent = 2 * gamma - 2"],
    ["t1 = -8 * (s ** (p + 2 * n + 2)) / (p + 2 * n + 2)", "t1 = +8 * (s ** (p + 2 * n + 2)) / (p + 2 * n + 2)"],
    ["p = 2 * g - 2", "p = 2 * g - 1"],
    ["\"spin_3/2\": (-sp.Rational(n_32, 12), -sp.Rational(n_32, 2) * a1_0 + 2 * beta * n_half),", "\"spin_3/2\": (-sp.Rational(n_32, 12), -sp.Rational(n_32, 2) * a1_0 + beta * n_half),"],
    ["\"spin_2\": (sp.Rational(n_2, 6) - (dim + 2), n_2 * a1_0 + 2 * (dim + 2) * (beta - 2 * sp.pi) + 8 * sp.pi),", "\"spin_2\": (sp.Rational(n_2, 6) - (dim + 2), n_2 * a1_0 + 2 * (dim + 2) * (beta - 2 * sp.pi) + 4 * sp.pi),"],
    ["a1_c_0 = sp.pi * (1 - alpha**2) / (3 * alpha)", "a1_c_0 = sp.pi * (1 - alpha**2) / (6 * alpha)"],
    ["a1_c_1h = 2 * a1_c_0 + 2 * (beta - 2 * sp.pi)", "a1_c_1h = 2 * a1_c_0 + 4 * (beta - 2 * sp.pi)"],
    ["a1_c_2_sing = 3 * a1_c_0 + 8 * (beta - 2 * sp.pi) + 8 * sp.pi", "a1_c_2_sing = 3 * a1_c_0 + 8 * (beta - 2 * sp.pi) + 4 * sp.pi"],
    ["return sp.simplify(coeff_k1k2 / 2)", "return sp.simplify(coeff_k1k2 / 4)"],
    ["bc2 = bc1 * (1 / alpha**2 + 11) / 15", "bc2 = bc1 * (1 / alpha**2 + 9) / 15"],
    ["a2_surf = sp.simplify((-sp.Rational(1, 3) * bc1 + sp.Rational(1, 2) * bc2) * int_r_ijij)", "a2_surf = sp.simplify((-sp.Rational(1, 3) * bc1 - sp.Rational(1, 2) * bc2) * int_r_ijij)"],
    ["val += (ric[a] + ric[c] - rsc) * gamma[a, c]", "val += (ric[a] + ric[c] + rsc) * gamma[a, c]"],
    ["val += -ric[a] * tr_g + (rsc * tr_g - 2 * tr_pg) / (dim - 2)", "val += -ric[a] * tr_g + (rsc * tr_g + 2 * tr_pg) / (dim - 2)"],
    ["e2_lich = _matrix_in_basis(e2_lich_op, basis4)\n    e1_ghost = sp.diag(*ric)", "e2_lich = _matrix_in_basis(e2_lich_op, basis4)\n    e1_ghost = sp.diag(*[-p for p in ric])"],
    ["comb_off_gh = sp.simplify(a4_2_off - 2 * a4_1_gh)", "comb_off_gh = sp.simplify(a4_2_off - a4_1_gh)"],
    ["k4_eff = k4_b - fm_j + dk4", "k4_eff = k4_b + fm_j + dk4"],
    ["ghost_log_s = sp.Rational(n_ghost_zero_modes, 2) * (2 - beta_g)", "ghost_log_s = sp.Rational(n_ghost_zero_modes, 2) * (1 - beta_g)"],
    ["spin_log_s = -sp.Rational(n_degenerate_spin_dirs, 2) * (gam_s - 1)", "spin_log_s = +sp.Rational(n_degenerate_spin_dirs, 2) * (gam_s - 1)"],
    ["w_eff_action_log = -c_m", "w_eff_action_log = c_m"]
  ],
  "higher_d_conical_split": [
    ["omega[0][1][0] = sp.diff(f, r) / (2 * sf)", "omega[0][1][0] = -sp.diff(f, r) / (2 * sf)"],
    ["omega[i][1][i] = sf / r", "omega[i][1][i] = 2 * sf / r"],
    ["k01 = sp.simplify(-sp.diff(f, r, 2) / 2)", "k01 = sp.simplify(sp.diff(f, r, 2) / 2)"],
    ["kt = sp.simplify(-sp.diff(f, r) / (2 * r))", "kt = sp.simplify(sp.diff(f, r) / (2 * r))"],
    ["t1 = -sum(omega[s_idx][e][e] * dr_map.get((s_idx, 0, 1, 0, 1), sp.Integer(0)) for s_idx in range(dim))", "t1 = +sum(omega[s_idx][e][e] * dr_map.get((s_idx, 0, 1, 0, 1), sp.Integer(0)) for s_idx in range(dim))"],
    ["beta_h = sp.simplify(4 * sp.pi / sp.diff(f, r).subs(r, b))", "beta_h = sp.simplify(2 * sp.pi / sp.diff(f, r).subs(r, b))"],
    ["+ (rsc - 2 * ric[c]) / (dim - 2)", "+ (rsc + 2 * ric[c]) / (dim - 2)"],
    ["e2[dim + idx, dim + idx] = sp.expand(-2 * k_fn(a, c) + ric[a] + ric[c] - rsc)", "e2[dim + idx, dim + idx] = sp.expand(-2 * k_fn(a, c) + ric[a] + ric[c] + rsc)"],
    ["f4_val = sp.simplify(sp.Rational(n_eff, 180) * c2 + sp.Rational(1, 2) * str_e2 + sp.Rational(1, 12) * str_om2)", "f4_val = sp.simplify(sp.Rational(n_eff, 180) * c2 + sp.Rational(1, 2) * str_e2 - sp.Rational(1, 12) * str_om2)"],
    ["tau = pt * (pt * gamma).trace() - 2 * (pt * gamma * pt)", "tau = pt * (pt * gamma).trace() - (pt * gamma * pt)"],
    ["return tau - sp.eye(dim) * tau.trace() / m", "return tau + sp.eye(dim) * tau.trace() / m"],
    ["t2 = sp.simplify(-sp.Rational(m**2 - 1, 6) * tr_be.subs(ks, 1))", "t2 = sp.simplify(+sp.Rational(m**2 - 1, 6) * tr_be.subs(ks, 1))"],
    ["c3 = sp.expand(8 * sum(k_fn(a, c) ** 3 for a, c in pairs))", "c3 = sp.expand(4 * sum(k_fn(a, c) ** 3 for a, c in pairs))"],
    ["j_inv = sp.expand(6 * sum(k_fn(a, b) * k_fn(b, c) * k_fn(c, a) for a, b, c in triples))", "j_inv = sp.expand(12 * sum(k_fn(a, b) * k_fn(b, c) * k_fn(c, a) for a, b, c in triples))"],
    ["x_inv = sp.expand(sum((ric[a] - rsc / 6) * t_sq_diag[a] for a in range(dim)))", "x_inv = sp.expand(sum((ric[a] - rsc / 4) * t_sq_diag[a] for a in range(dim)))"],
    ["- sp.Rational(16, 3) * p_tt", "+ sp.Rational(16, 3) * p_tt"],
    ["row2 = -sp.Rational(12, 360) * sp.expand(tr_om3_2 - 2 * tr_om3_1)", "row2 = +sp.Rational(12, 360) * sp.expand(tr_om3_2 - 2 * tr_om3_1)"],
    ["row3_sum += (12 * k_fn(a, b_idx) - 4 * ric[a] + 5 * rsc) * str_om2", "row3_sum += (12 * k_fn(a, b_idx) + 4 * ric[a] + 5 * rsc) * str_om2"],
    ["row4 = sp.Rational(60, 360) * sp.expand((e2**3).trace() - 2 * (e1**3).trace())", "row4 = sp.Rational(30, 360) * sp.expand((e2**3).trace() - 2 * (e1**3).trace())"],
    ["row5 = sp.Rational(30, 360) * sp.expand((e2 * om2_sq_sum).trace() - 2 * (e1 * om1_sq_sum).trace())", "row5 = sp.Rational(15, 360) * sp.expand((e2 * om2_sq_sum).trace() - 2 * (e1 * om1_sq_sum).trace())"],
    ["+ 2 * c2 * (e2.trace() - 2 * e1.trace())", "+ 4 * c2 * (e2.trace() - 2 * e1.trace())"],
    ["f6_deriv_coeff = sp.Rational(-3 * n_eff, 5040) + sp.Rational((-4) * (-6) - 30 * 3, 360)", "f6_deriv_coeff = sp.Rational(-3 * n_eff, 5040) + sp.Rational((-4) * (-6) + 30 * 3, 360)"],
    ["d01_grad_t_sq = -8 * lap_at_b_unit", "d01_grad_t_sq = +8 * lap_at_b_unit"],
    ["geom_shift_6 = sp.simplify(k6_ext - k6_cone)", "geom_shift_6 = sp.simplify(k6_cone - k6_ext)"],
    ["jn = sp.sqrt(n_rep * cv * (b / lp) ** dim_sym / s**2)", "jn = sp.sqrt(n_rep * cv * (b / lp) ** dim_sym / s)"],
    ["w_d = k_phys / m - sp.Rational(1, 2)", "w_d = k_phys / m + sp.Rational(1, 2)"],
    ["c_m_cl = c_d - 1 + sp.Rational(1, m)", "c_m_cl = c_d - 1 - sp.Rational(1, m)"],
    ["c_m_adm = c_m_cl + geom_shift_log_b / m", "c_m_adm = c_m_cl - geom_shift_log_b / m"],
    ["median_iv = mp.iv.exp(-mp.iv.log(mp.iv.mpf(\"2\")) / c_iv)", "median_iv = mp.iv.exp(-mp.iv.log(mp.iv.mpf(\"3\")) / c_iv)"]
  ],
  "kerr_spin_stiffness": [
    ["r_plus = G * M + sp.sqrt(G**2 * M**2 - (J / M) ** 2)", "r_plus = G * M + sp.sqrt(G**2 * M**2 + (J / M) ** 2)"],
    ["m2_christ = A_sym / (16 * sp.pi * G**2) + 4 * sp.pi * J**2 / A_sym", "m2_christ = A_sym / (8 * sp.pi * G**2) + 4 * sp.pi * J**2 / A_sym"],
    ["s_branch = (sM + sp.sqrt(sM**2 - 16 * sp.pi**2 * j**2)) / 2", "s_branch = (sM + sp.sqrt(sM**2 - 8 * sp.pi**2 * j**2)) / 2"],
    ["temp_h = hb * sp.sqrt(1 - chi**2) / (4 * sp.pi * G * M * (1 + sp.sqrt(1 - chi**2)))", "temp_h = hb * sp.sqrt(1 - chi**2) / (2 * sp.pi * G * M * (1 + sp.sqrt(1 - chi**2)))"],
    ["delta_s = sM - (sM / 2) * (1 + sp.sqrt(1 - 16 * sp.pi**2 * j_sq / sM**2))", "delta_s = sM - (sM / 2) * (1 + sp.sqrt(1 - 8 * sp.pi**2 * j_sq / sM**2))"],
    ["lam_par_u = 8 * sp.pi**2 / (sM * (1 - u) ** sp.Rational(3, 2))", "lam_par_u = 8 * sp.pi**2 / (sM * (1 - u) ** sp.Rational(1, 2))"],
    ["base_stiff = 8 * (mp.iv.pi**2) / sm", "base_stiff = 4 * (mp.iv.pi**2) / sm"],
    ["lam_par = base_stiff / (omc2 * sq)", "lam_par = base_stiff / sq"],
    ["a_params = [eps * m * ji / (2 * mass) for ji in j_syms]", "a_params = [eps * m * ji / mass for ji in j_syms]"],
    ["alpha_d = 8.0 * (np.pi**2) * t_val / (dim - 3)", "alpha_d = 4.0 * (np.pi**2) * t_val / (dim - 3)"],
    ["lich[a, d] = sp.simplify(-box - 2 * rterm)", "lich[a, d] = sp.simplify(-box + 2 * rterm)"],
    ["h_j[0, 3] = -b * sp.sin(th) ** 2 / r", "h_j[0, 3] = -b * sp.sin(th) / r"],
    ["lich[a, d] + nab_g[a, d] + nab_g[d, a]", "lich[a, d] - nab_g[a, d] - nab_g[d, a]"],
    ["det(h_bar + 8.0 * (np.pi**2) * (b_mat.T @ b_mat))", "det(h_bar + 4.0 * (np.pi**2) * (b_mat.T @ b_mat))"],
    ["log_r = -sp.Rational(1, 2) * sp.log(det_expr)", "log_r = -sp.log(det_expr)"],
    ["indicial_poly = sp.expand(nu * (nu - 1) + (2 + gam_c) * nu - (ell * (ell + 1) + gam_c * kappa0))", "indicial_poly = sp.expand(nu * (nu - 1) + (2 - gam_c) * nu - (ell * (ell + 1) + gam_c * kappa0))"],
    ["disc = sp.simplify((1 + gam_c) ** 2 + 4 * ell * (ell + 1) + 4 * gam_c * kappa0)", "disc = sp.simplify((1 - gam_c) ** 2 + 4 * ell * (ell + 1) + 4 * gam_c * kappa0)"],
    ["[0, 0, 0, 0, gam_c + 1, 0],", "[0, 0, 0, 0, 0, 0],"]
  ]
}
```

```sh
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

suite = Path("audits/29-q04-conical-spin2-heat-kernel-and-6d-split").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text()
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
prefix = {
    "conical_spin2_heat_kernel": "C",
    "higher_d_conical_split": "H",
    "kerr_spin_stiffness": "K",
}
env = dict(
    os.environ,
    PYTHONDONTWRITEBYTECODE="1",
    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    VECLIB_MAXIMUM_THREADS="1",
)
for key in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(key, None)
command = [
    sys.executable, "-I", "-B", "-m", "pytest", "-q", "--tb=short",
    "--noconftest", "-p", "no:cacheprovider", "-W", "error",
]

def run_pytest(path, target):
    return subprocess.run(
        command + [target], cwd=path, env=env, timeout=120,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )

def replay(case):
    label, module, old, new = case
    with tempfile.TemporaryDirectory(prefix="a29-mutant-") as workdir:
        path = Path(workdir)
        for source in suite.glob("*.py"):
            shutil.copyfile(source, path / source.name)
        helper = path / (module + ".py")
        original = helper.read_text()
        if original.count(old) != 1:
            raise ValueError(f"{label} needs one unique anchor")
        mutated = original.replace(old, new, 1)
        syntax = ast.dump(ast.parse(mutated))
        if syntax == ast.dump(ast.parse(original)):
            raise ValueError(f"{label} changed only formatting")
        helper.write_text(mutated)
        result = run_pytest(path, "test_" + module + ".py")
        if result.returncode != 1 or not re.search(r"^E\s+(?:assert\b|AssertionError\b)", result.stdout, re.M):
            raise RuntimeError(f"{label} failed to produce an assertion kill\n{result.stdout}")
        return label, module, syntax

with tempfile.TemporaryDirectory(prefix="a29-baseline-") as workspace:
    for source in suite.glob("*.py"):
        shutil.copyfile(source, Path(workspace) / source.name)
    baseline = run_pytest(workspace, ".")
    if baseline.returncode or "skipped" in baseline.stdout:
        raise RuntimeError(baseline.stdout)
    print("Baseline:", baseline.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [
    (prefix[module] + f"{i:02d}", module, old, new)
    for module, edits in catalogue.items()
    for i, (old, new) in enumerate(edits, 1)
]
seen = set()
with ThreadPoolExecutor(max_workers=4) as pool:
    for label, module, syntax in pool.map(replay, cases):
        assert (module, syntax) not in seen, label
        seen.add((module, syntax))
        print(label, "assertion-killed", flush=True)
print(f"{len(seen)}/{len(cases)} assertion-killed")
PY
```

## Verified Replay Result

The clean baseline passed all 22 tests (`22 passed`). All 33 `conical_spin2_heat_kernel`, 29 `higher_d_conical_split`, and 18 `kerr_spin_stiffness` single-edit mutants failed by test assertion (**80/80 assertion-killed**; zero survivors, zero exception-only kills, zero timeouts; all 80 mutated ASTs pairwise distinct).
