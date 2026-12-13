# Mutation Audit — Audit 33 (`33-q02-corner-dirac-locus-and-darboux-pde`)

This catalogue tests **50 pairwise-distinct single-edit semantic faults** across all four engine modules (`bareiss_int.py`: `B01–B08`, `corner_dirac_locus.py`: `L01–L14`, `darboux_pde_cap.py`: `D01–D14`, `cap_superselection.py`: `S01–S14`). Each fault is injected into an isolated throwaway copy (`tempfile.TemporaryDirectory`, deleted on exit) only after verifying the clean 20-witness baseline passes under `-W error`, and requires a genuine test **assertion kill** (`AssertionError` / `assert` / `Failed: DID NOT RAISE`) rather than an unhandled crash or syntax error.

## Round 1 Findings & Targeted Suite Strengthenings

The initial blind replay on the first draft of the 20-witness suite yielded **41/50 assertion-killed, 7 survivors (`L01`, `L11`, `L12`, `D04`, `D10`, `D11`, `S04`), and 2 exception-only kills (`L03`, `S12`)**. Every gap was diagnosed and closed by strengthening the assertions (and adding one `sp.solve` empty-result guard in `cap_superselection.py`):

1. **`L01` (survived — Levi-Civita orientation sign flip in $B_{IJ}$):** `J -> -J` leaves $J^T J$ and $\Phi = J^T(\pi - P)$ invariant along $\pi = \lambda P(e)$. *Fix:* Added the exact `Eq. (3.4)` time-gauge orientation pin $P^c_{0i} = +2 \det(e_{\mathrm{triad}}) (e_{\mathrm{triad}}^{-1})^c_i$ (`P^c_{ij} = 0`) in `test_ultralocal_gram_determinant_global_o4_o3_invariant_factorization`.
2. **`L03` (exception-only — broken skew-symmetry in $24\times 24$ matrix $M$):** `bareiss_pfaffian_int` raised `ValueError` before an assertion ran. *Fix:* Asserted `m_mat + m_mat.T == 0` and exact block signs before invoking Bareiss in `test_null_cone_coframe_factorization_and_on_shell_rank_drop_strata`.
3. **`L11` (survived — sign flip on $-K_- d\Gamma_L$ in Sector B):** Flipping the sign of the $\Gamma_L$ row preserves $\det M_B$. *Fix:* Asserted exact oriented pairings `M_B[0, 2] == +1`, `M_B[1, 3] == -1`, and the first-class common-boost kernel (`Gamma_R` and `Gamma_L` shift equally) in `test_sector_b_12x12_corner_radiative_pfaffian_and_real_positivity`.
4. **`L12` (survived — sign flip on $-2 K_+ dJ$ in Sector B):** Unit-determinant shear leaves $\det M_B$ invariant. *Fix:* Pinned the exact $(K_+, z_0)$ entry $M_B[0, 4] = \frac{17}{64}(z_1 - z_0)$ at $n = 2, b = 1/4$ in `test_sector_b_bareiss_rank_drop_at_area_collapse_and_odd_mode_staggered_kernel`.
5. **`D04` (survived — illegal under-estimation of $\|W\|_\nu$ in `Z1_inf_inf`):** Because the test only asserted `Z1_tot < 0.40`, weakening `w_norm` to `a / (1 - q)` made `Z1_inf_inf` falsely smaller and still passed! *Fix:* Added an independent analytical lower-floor soundness assertion `cert["Z1_inf_inf"].a >= (nu / (N + 2)) * 2 * a / (1 - a*nu)^2` in `test_darboux_pde_cap_certifies_asymmetric_curved_small_shear_solution`.
6. **`D10`, `D11` (survived — dropping $\mathbb{H}^2$ fibre metric factor $E = e^{2 Z^1}$ in $P_2$ and $|\partial_r Z|_g$):** Symmetry checks and loose upper bounds did not separate curved from flat norms. *Fix:* Added strict interval disjointness assertions on the moderate-shear curved solution ($\delta = 0.30, N = 16$, where $E > 1.35$) verifying that curved $P_2$ and $|\partial_r Z|_g$ strictly exclude their flat-metric counterparts in `test_darboux_pde_cap_hypotenuse_canonical_pair_and_a47_derivative_bounds`.
7. **`S04` (survived — replacing $\mu = (n-1)/v + \kappa$ with $n/v + \kappa$ in Ageev `(B.1)`):** Neither fixed-area ($db \wedge da_S = 0$) nor fixed-fraction ($db = 0$) rims exercised the $-2 v^n \mu\, db \wedge da_S$ term. *Fix:* Added a shear-dependent moving rim $b_- = \tfrac{1}{2} + c_1/10$ at $n = 3$ and pinned the exact zero-shear lower-cap bracket $+1/10$ in `test_ageev_general_d_b2_b3_identity_and_fixed_area_rim_annihilation`.
8. **`S12` (exception-only — replacing $\sin$ with $\cos$ in $z_-$):** `sp.solve` returned an empty list and raised `IndexError` before reaching test assertions. *Fix:* Returned `sp.nan` cleanly when `sp.solve` has no solution, allowing `assert res["ode_residual"] == 0` and `assert res["bc_0"] == 0` to kill `S12` by assertion.

## Final Replay Result

- **Clean baseline:** `20 passed in 50.05s` (0 warnings under `-W error`, 0 skipped).
- **Round 1 + Round 2 verified kills on the final tree:** **50/50 assertion-killed** (`B01–B08`: 8/8; `L01–L14`: 14/14; `D01–D14`: 14/14; `S01–S14`: 14/14; all 14 `S` mutants and all 7 strengthened `L`/`D` mutants re-verified after the final edit). Zero survivors, zero timeouts, zero exception-only kills.

## Reproducible Mutation Catalogue

```json
{
  "bareiss_int": [
    ["sign = -sign\n\n        pivot = a[k][k]", "sign = sign\n\n        pivot = a[k][k]"],
    ["num = pivot * a[i][j] - aik * a[k][j]\n                if num % prev_pivot != 0:\n                    raise ArithmeticError(\"Sylvester exact-divisibility invariant violated in Bareiss step.\")", "num = pivot * a[i][j] + aik * a[k][j]\n                if num % prev_pivot != 0:\n                    raise ArithmeticError(\"Sylvester exact-divisibility invariant violated in Bareiss step.\")"],
    ["return sign * a[n - 1][n - 1]", "return -sign * a[n - 1][n - 1]"],
    ["prev_pivot = pivot\n        rank += 1", "prev_pivot = pivot\n        rank += 2"],
    ["num = pivot * a[i][j] - aki * ak1j + ak1i * akj", "num = pivot * a[i][j] + aki * ak1j + ak1i * akj"],
    ["sign = -sign\n\n        pivot = a[k][k + 1]", "sign = sign\n\n        pivot = a[k][k + 1]"],
    ["pf = sign * prev_pivot", "pf = -sign * prev_pivot"],
    ["lcm_den = math.lcm(lcm_den, int(val.q))", "lcm_den = lcm_den * int(val.q)"]
  ],
  "corner_dirac_locus": [
    ["sp.LeviCivita(i, j, k, m) * e[k, a] * e[m, b]", "sp.LeviCivita(j, i, k, m) * e[k, a] * e[m, b]"],
    ["residual = sp.Matrix(self.pi_vars) - self.momentum", "residual = sp.Matrix(self.pi_vars) + self.momentum"],
    ["m[:12, 12:] = -d_mat.T", "m[:12, 12:] = d_mat.T"],
    ["+ (g[1, 1] * g[2, 2] - g[1, 2] * g[2, 1])", "- (g[1, 1] * g[2, 2] - g[1, 2] * g[2, 1])"],
    ["out.append(sp.expand(((-1) ** drop) * minor))", "out.append(sp.expand(((-1) ** drop) * 2 * minor))"],
    ["return sp.expand((2**26) * (i3**3) * (i1 * i2 - i3))", "return sp.expand((2**25) * (i3**3) * (i1 * i2 - i3))"],
    ["q_factor = 2 * i3 * lam**2 + (lam - 1) * (i1 * i2 - 9 * i3)", "q_factor = 2 * i3 * lam**2 + (lam - 1) * (i1 * i2 - 8 * i3)"],
    ["predicted_off = sp.factor((2**24) * (lam - 3) * (i1 * i2 - i3) * shear_prod * q_factor)", "predicted_off = sp.factor(-(2**24) * (lam - 3) * (i1 * i2 - i3) * shear_prod * q_factor)"],
    ["beta = rho_nl / sp.sqrt(2)", "beta = rho_nl"],
    ["a[j, k] += sp.integrate(v**2 * pj.diff(v) * pk, (v, v0, v1)) / 2", "a[j, k] += sp.integrate(v * pj.diff(v) * pk, (v, v0, v1)) / 2"],
    ["theta[g_l] -= k_m", "theta[g_l] += k_m"],
    ["theta[zk] -= 2 * k_p * sp.diff(shear_j, zk)", "theta[zk] += 2 * k_p * sp.diff(shear_j, zk)"],
    ["m_b[1, n_cfg] = 1\n    m_b[n_cfg, 1] = -1", "m_b[1, n_cfg] = -1\n    m_b[n_cfg, 1] = 1"],
    ["m_b[3, n_cfg + 1] = -1\n    m_b[n_cfg + 1, 3] = 1", "m_b[3, n_cfg + 1] = 0\n    m_b[n_cfg + 1, 3] = 0"]
  ],
  "darboux_pde_cap": [
    ["return (nu ** (m + n)) / iv.mpf(math.comb(m + n, m))", "return (nu ** (m + n)) / iv.mpf(math.comb(m + n, m) + 1)"],
    ["limbs[i + j] += a_limbs[i] @ b_limbs[j]", "limbs[i + j] -= a_limbs[i] @ b_limbs[j]"],
    ["neg_limbs[q_limb][diag_idx, diag_idx] += np.int64(1 << r_bits)", "neg_limbs[q_limb][diag_idx, diag_idx] -= np.int64(1 << r_bits)"],
    ["w_norm = a / ((iv.mpf(1) - q) ** 2)", "w_norm = a / (iv.mpf(1) - q)"],
    ["n1_d[mn] = n1_d.get(mn, iv.mpf(0)) + val", "n1_d[mn] = n1_d.get(mn, iv.mpf(0)) - val"],
    ["n2_d[mn] = n2_d.get(mn, iv.mpf(0)) - val", "n2_d[mn] = n2_d.get(mn, iv.mpf(0)) + val"],
    ["n5_d = {mn: iv.mpf(2) * val for mn, val in _poly_mul_iv(xbar_d[4], xbar_d[0]).items()}", "n5_d = {mn: val for mn, val in _poly_mul_iv(xbar_d[4], xbar_d[0]).items()}"],
    ["z1_inf_inf = (nu / iv.mpf(degree + 2)) * max(inf_cols, key=lambda val: val.b)", "z1_inf_inf = (nu / iv.mpf(degree + 2)) * iv.mpf(10) * max(inf_cols, key=lambda val: val.b)"],
    ["p_try = y0_iv + (z1_tot - iv.mpf(1)) * r_try + z2_try * (r_try ** 2)", "p_try = y0_iv + (z1_tot + iv.mpf(1)) * r_try + z2_try * (r_try ** 2)"],
    ["p2 = (eps ** 2) * kappa * sol[\"E\"] * (dr_z2 + dl_z2)", "p2 = (eps ** 2) * kappa * (dr_z2 + dl_z2)"],
    ["norm_dr = iv.sqrt(dr_z1 ** 2 + sol[\"E\"] * (dr_z2 ** 2))", "norm_dr = iv.sqrt(dr_z1 ** 2 + (dr_z2 ** 2))"],
    ["u_val = num_u / w_val", "u_val = num_u / (iv.mpf(2) * w_val)"],
    ["[-f_fn + q11 * v1_fn**2, -1, q11 * v1_fn, 0]", "[f_fn + q11 * v1_fn**2, -1, q11 * v1_fn, 0]"],
    ["- (f_fn / 2) * sp.diff(q11, r_s, 2)", "+ (f_fn / 2) * sp.diff(q11, r_s, 2)"]
  ],
  "cap_superselection": [
    ["return sp.diag(sp.Integer(1), sp.exp(2 * z1))", "return sp.diag(sp.Integer(1), sp.exp(-2 * z1))"],
    ["sp.diff(vec_x[0], v_sym) - e2z1 * z_v[1] * vec_x[1]", "sp.diff(vec_x[0], v_sym) + e2z1 * z_v[1] * vec_x[1]"],
    ["kappa = v_sym * zv_sq / (2 * n)", "kappa = v_sym * zv_sq / n"],
    ["mu = (n - 1) / v_sym + kappa", "mu = n / v_sym + kappa"],
    ["x_vec = {p: z_vec.diff(p) - (v_sym / n) * e_1form[p] * z_v for p in PARAMS_3}", "x_vec = {p: z_vec.diff(p) + (v_sym / n) * e_1form[p] * z_v for p in PARAMS_3}"],
    ["(b_expr ** (n + 1) / n)", "-(b_expr ** (n + 1) / n)"],
    ["log_boost = sp.log(tilt / 2) / 2 - log_lapse / 2", "log_boost = sp.log(tilt / 2) / 2 + log_lapse / 2"],
    ["return (vec_bracket(x_v, y_v), sp.expand(act_scalar(x_v, e_s) - act_scalar(y_v, c_s)))", "return (vec_bracket(x_v, y_v), sp.expand(act_scalar(x_v, e_s) + act_scalar(y_v, c_s)))"],
    ["(sp.expand(lp[0] + ed * sp.diff(boost, th)), sp.expand(lp[1] + ed * sp.diff(boost, ph)))", "(sp.expand(lp[0] - ed * sp.diff(boost, th)), sp.expand(lp[1] - ed * sp.diff(boost, ph)))"],
    ["vort_before = sp.simplify((sp.diff(pi_2, th) - sp.diff(pi_1, ph)) / e_dens)", "vort_before = sp.simplify((sp.diff(pi_2, th) + sp.diff(pi_1, ph)) / e_dens)"],
    ["kks_div_identity = sp.simplify((kks_rhs - kks_lhs) - (sp.diff(flux_vec_th, th) + sp.diff(flux_vec_ph, ph)))", "kks_div_identity = sp.simplify((kks_rhs + kks_lhs) - (sp.diff(flux_vec_th, th) + sp.diff(flux_vec_ph, ph)))"],
    ["z_minus = sp.sin(omega * (1 - u_s)) / sp.sin(omega)", "z_minus = sp.cos(omega * (1 - u_s)) / sp.sin(omega)"],
    ["eq74_defect = sp.simplify((th_eps_1 - th_eps_0) + int_m_eps)", "eq74_defect = sp.simplify((th_eps_1 - th_eps_0) - int_m_eps)"],
    ["adm_corner_after_with_bulk_shift = wedge2(eps_fn, alpha_fn) - wedge2(eps_fn, lam_fn + alpha_fn)", "adm_corner_after_with_bulk_shift = wedge2(eps_fn, alpha_fn) + wedge2(eps_fn, lam_fn + alpha_fn)"]
  ]
}
```

## Replay Command

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

suite = Path("audits/33-q02-corner-dirac-locus-and-darboux-pde").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text(encoding="utf-8")
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
prefix = {"bareiss_int": "B", "corner_dirac_locus": "L", "darboux_pde_cap": "D", "cap_superselection": "S"}
targets = {
    "bareiss_int": "test_corner_dirac_locus.py",
    "corner_dirac_locus": "test_corner_dirac_locus.py",
    "darboux_pde_cap": "test_darboux_pde_cap.py",
    "cap_superselection": "test_cap_superselection.py",
}
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
           OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
for k in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(k, None)
cmd = [sys.executable, "-I", "-B", "-m", "pytest", "-q", "--tb=short",
       "--noconftest", "-p", "no:cacheprovider", "-W", "error"]

def run_pt(wd, tgt):
    return subprocess.run(cmd + [tgt], cwd=wd, env=env, timeout=120,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

with tempfile.TemporaryDirectory(prefix="a33-base-") as wd:
    for s in suite.glob("*.py"):
        shutil.copyfile(s, Path(wd) / s.name)
    base = run_pt(wd, ".")
    if base.returncode or "skipped" in base.stdout:
        raise RuntimeError(base.stdout)
    print("Baseline:", base.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [(prefix[m] + f"{i:02}", m, o, n) for m, edits in catalogue.items() for i, (o, n) in enumerate(edits, 1)]

def replay(case):
    label, mod, old, new = case
    with tempfile.TemporaryDirectory(prefix=f"a33-{label}-") as wd:
        p = Path(wd)
        for s in suite.glob("*.py"):
            shutil.copyfile(s, p / s.name)
        hp = p / f"{mod}.py"
        orig = hp.read_text(encoding="utf-8")
        assert orig.count(old) == 1, label
        mut = orig.replace(old, new, 1)
        syn = ast.dump(ast.parse(mut))
        assert syn != ast.dump(ast.parse(orig)), label
        hp.write_text(mut, encoding="utf-8")
        res = run_pt(p, targets[mod])
        if res.returncode != 1 or not re.search(r"^E\s+(?:assert\b|AssertionError\b|Failed:\s+DID NOT RAISE\b)", res.stdout, re.M):
            raise RuntimeError(f"{label} failed to assertion-kill:\n{res.stdout}")
        return label, mod, syn

seen = set()
with ThreadPoolExecutor(max_workers=2) as pool:
    for label, mod, syn in pool.map(replay, cases):
        assert (mod, syn) not in seen, label
        seen.add((mod, syn))
        print(label, "assertion-killed", flush=True)
print(f"{len(seen)}/{len(cases)} assertion-killed")
PY
```
