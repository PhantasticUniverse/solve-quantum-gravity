# Mutation Audit

Blind fault-injection audit for `audits/30-v4-sec53-qh-and-app-c4-weyl-focusing/`.

## Summary

- **Catalogue size:** 72 unique single-edit mathematical mutants across all four helper modules:
  - `Q01`–`Q10` (`iv_quad.py`, 10 mutants): 2-jet product rule, reciprocal `d1`/`d2`, power-rule `d2`, `sin`/`cos`/`exp`/`log` jet derivatives, midpoint Taylor remainder `r^3/3`, and composite quadrature weight `h`.
  - `P01`–`P24` (`v4_sec53_qh.py`, 24 mutants): unit $S^2$ Christoffel signs, trace-free tensor harmonic coefficient, Levi-Civita sign, $t_j^2$ denominator, Minkowski $\Theta_{(n)}$ sign, Gauss–Bonnet $4\pi$, `(D.40)` $1/(8\pi)$, `(D.41)` Volterra sign, `(D.42b)` constraint/RHS/boundary signs, constant-mode $\epsilon^3$ exponent, clock-decoupling Volterra sign & $t_j^2$, Tangherlini lapse $f(r)$, null normal $n^r$, non-affinity $\kappa$, horizon weight $v^{m-1} - a_0$, $T_m h$ sign, Bose $\zeta(4)$ prefactor, zero-point lower integral factor $1/2$, `(D.49)` floor scaling, and `A02` fraction $f_V$.
  - `S01`–`S18` (`shale_obstruction.py`, 18 mutants): Darboux normalization $1/\sqrt{4\pi n}$, cosine endpoint shift $-1$, symbolic and numerical non-oscillatory term $(2\epsilon - v)/(2v^2)$, sine integral sign, shear diagonal $D_0$, complex-structure orientation $J_{\mathrm{in}} = -J_{\mathrm{symp}}$, $t_j^2$, covariance $K = M^{1/2}|A|M^{1/2}$, real HS prefactor $1/4$, symplectic spacing $\nu = 2/\sigma$, Dirichlet-sine symplectic orientation $\Omega = 2\alpha_s T$, Dirichlet $D_0$, Dirichlet $T\phi$ sign, null-vector sign $u_1 = -C_2/\|C\|$, $J_{\mathrm{in}} u$ sign, $\|D_0 u\|$, and hyperbolic inversion factor $1/4$.
  - `W01`–`W20` (`v4_app_c4_weyl.py`, 20 mutants): `(C.28)` $\pi e^{-2\bar{Q}}$, `(C.29)` sharp constant factor, `(C.33)` $F_\epsilon(r)$ log sign, `(C.34)` symmetrized kernel $|k|k' - k|k'|$, $h_S'$ derivative sign, non-derivative sign, $-\lambda/2$ coefficient, separable midpoint shift $(x+y)/2$, chirp width $a = 1/(8R^2)$ and $\beta = 2(\sigma/\hbar)^2$, positive cross term, naive density ceiling, Qiu–Xiong $C_p$ square root, Gaussian eigenvalue ratio $(2-\gamma)/(2+\gamma)$, Gaussian $f$ $L^p$ exponent, beam-splitter mixing weight $1-\eta$, Quantum Sharp Young exponent $-1/p'$, chirp $D_R$ factor $4/\hbar^2$, Plancherel $L^2$ factor $1/4$, and symplectic FT phase factor $2 u v$.
- **Round 1 result (isolated throwaway copies, clean baseline verified first):** 65/72 killed by assertions, **7 survivors** (`P20`, `S02`, `S07`, `S12`, `S14`, `S18`, `W18`).
- **Hardening applied after Round 1 (zero tautologies; all independent cross-checks):**
  1. `P20` (`Tm_h` sign in `tangherlini_negative_q_witness`): added direct nested 200-node Gauss–Legendre verification of `Q_angular` alongside `Q_radial` at $D = 4, k = 10$.
  2. `S02` (dropping `-1` in `psi_c` in `verify_x_reduction_and_darboux_basis`): added explicit endpoint vanishing check `modes_vanish_at_endpoints` ($e_a(0) = e_a(1) = 0$) because periodic symplectic and $H^1$ integrals alone are shift-invariant.
  3. `S07` (`J_in = J_symp` orientation flip): added explicit check `||J_symp @ J_in - I|| < 1e-12` (positivity orientation $\omega(u, J_{\mathrm{in}} u) = +\|u\|^2$, invisible to the quadratic form $J_{\mathrm{in}}^T M J_{\mathrm{in}}$).
  4. `S12` (`Omega = 2 alpha_s T_symp.T` sign flip in Dirichlet-sine helper): asserted exact signed matrix entry `Omega[0, 1] = +16 alpha_s / 3` (matching the chiral sign convention).
  5. `S14` (`Tphi` Volterra sign flip in `solve_dirichlet_h1_shale`): cross-checked `solve_dirichlet_h1_shale(j)` against `solve_harmonic_shale(j)` within 5% at $j = 2, 5$ (same continuum quadratic form).
  6. `S18` (`hs_C_min_all_j` denominator `4 -> 2`): asserted exact agreement with the independent hyperbolic formula $\sinh^2(\frac{1}{2}\ln(1 + \delta_{\min}))$ to `1e-12`.
  7. `W18` (`D_R` constant `4/h^2 -> 1/h^2`): asserted the exact $p = 1$ normalization $\|f_R^{(+)}\|_{L^1(\mu_\hbar)} = \frac{1}{2} R\sigma\sqrt{D_R} \to R\sigma/\hbar = 1000$ at $R = 1000$.
- **Round 2 final result (isolated throwaway copies, clean 21/21 baseline verified first):** **72 / 72 `KILLED_ASSERT`** (100% assertion-killed, 0 survivors, 0 exception-only kills, 0 timeouts, 160.0s across 6 workers).

## Reproducible Replay

Run from the repository root (always executes inside temporary throwaway copies and deletes them on exit; aborts if baseline fails or any mutant survives):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'EOF'
import concurrent.futures, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

suite = Path("audits/30-v4-sec53-qh-and-app-c4-weyl-focusing").resolve()
md = (suite / "MUTATION_AUDIT.md").read_text()
catalogue = json.loads(md.split("```json\n", 1)[1].split("\n```", 1)[0])

with tempfile.TemporaryDirectory() as td:
    dst = Path(td) / "suite"
    shutil.copytree(suite, dst)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(dst))
    base = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--noconftest", "-p", "no:cacheprovider", str(dst)],
        env=env, capture_output=True, text=True, timeout=120,
    )
    assert base.returncode == 0, f"Baseline failed:\n{base.stdout}\n{base.stderr}"

test_map = {
    "iv_quad": "test_v4_sec53_qh.py",
    "v4_sec53_qh": "test_v4_sec53_qh.py",
    "shale_obstruction": "test_shale_obstruction.py",
    "v4_app_c4_weyl": "test_v4_app_c4_weyl.py",
}
assert_re = re.compile(r"(AssertionError|^\s*E\s+assert\b)", re.MULTILINE)

def check_one(item):
    mod, idx, old, new = item
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "suite"
        shutil.copytree(suite, dst)
        fp = dst / f"{mod}.py"
        txt = fp.read_text()
        assert txt.count(old) == 1, f"{mod}#{idx} target not unique"
        fp.write_text(txt.replace(old, new, 1))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(dst))
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=short", "--noconftest",
             "-p", "no:cacheprovider", str(dst / test_map[mod])],
            env=env, capture_output=True, text=True, timeout=90,
        )
        out = proc.stdout + "\n" + proc.stderr
        if proc.returncode == 0:
            return (mod, idx, "SURVIVED")
        return (mod, idx, "KILLED_ASSERT" if assert_re.search(out) else "KILLED_EXC")

jobs = [(m, i, o, n) for m, edits in catalogue.items() for i, (o, n) in enumerate(edits, 1)]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    res = list(ex.map(check_one, jobs))
bad = [r for r in res if r[2] != "KILLED_ASSERT"]
print(f"Total: {len(res)}, KILLED_ASSERT: {len(res) - len(bad)}, non-assert/survivor: {len(bad)}")
assert not bad, f"Unexpected outcomes: {bad}"
EOF
```

## Exact 72-Mutant Catalogue

```json
{
  "iv_quad": [
    ["d2 = self.d2 * other.v + iv.mpf(2) * self.d1 * other.d1 + self.v * other.d2", "d2 = self.d2 * other.v + self.d1 * other.d1 + self.v * other.d2"],
    ["inv_d1 = -other.d1 * (inv_v * inv_v)", "inv_d1 = other.d1 * (inv_v * inv_v)"],
    ["inv_d2 = (iv.mpf(2) * other.d1 * other.d1 - other.v * other.d2)", "inv_d2 = (other.d1 * other.d1 - other.v * other.d2)"],
    ["d2 = iv.mpf(n) * (iv.mpf(n - 1) * v_nm2 * self.d1 * self.d1 + v_nm1 * self.d2)", "d2 = iv.mpf(n) * (iv.mpf(n) * v_nm2 * self.d1 * self.d1 + v_nm1 * self.d2)"],
    ["return IVJet(s, c * x.d1, c * x.d2 - s * x.d1 * x.d1)", "return IVJet(s, c * x.d1, c * x.d2 + s * x.d1 * x.d1)"],
    ["return IVJet(c, -s * x.d1, -s * x.d2 - c * x.d1 * x.d1)", "return IVJet(c, s * x.d1, -s * x.d2 - c * x.d1 * x.d1)"],
    ["return IVJet(e, e * x.d1, e * (x.d2 + x.d1 * x.d1))", "return IVJet(e, e * x.d1, e * (x.d2 - x.d1 * x.d1))"],
    ["return IVJet(iv.log(x.v), x.d1 * inv, x.d2 * inv - (x.d1 * inv) ** 2)", "return IVJet(iv.log(x.v), x.d1 * inv, x.d2 * inv + (x.d1 * inv) ** 2)"],
    ["r3_over_3 = (r * r * r) / iv.mpf(3)", "r3_over_3 = iv.mpf(0)"],
    ["total += h * f_mid + r3_over_3 * f_d2", "total += h * f_mid * iv.mpf(2) + r3_over_3 * f_d2"]
  ],
  "v4_sec53_qh": [
    ["gam[0][1][1] = -sp.sin(th) * sp.cos(th)", "gam[0][1][1] = sp.sin(th) * sp.cos(th)"],
    ["gam[1][0][1] = sp.cos(th) / sp.sin(th)", "gam[1][0][1] = -sp.cos(th) / sp.sin(th)"],
    ["E = sp.Matrix(2, 2, lambda a, b: sp.simplify(hessY[a, b] + (lam / 2) * gamma_mat[a, b] * Y))", "E = sp.Matrix(2, 2, lambda a, b: sp.simplify(hessY[a, b] + lam * gamma_mat[a, b] * Y))"],
    ["eps_mixed = sp.Matrix([[0, 1 / s], [-s, 0]])", "eps_mixed = sp.Matrix([[0, 1 / s], [s, 0]])"],
    ["expected = sp.Rational((j - 1) * (j + 2), 2)", "expected = sp.Rational((j - 1) * (j + 2), 4)"],
    ["Theta_bg = -1 / (b**2 * v)", "Theta_bg = 1 / (b**2 * v)"],
    ["gb_integral = sp.simplify(4 * sp.pi * R_bg * dA_factor)", "gb_integral = sp.simplify(2 * sp.pi * R_bg * dA_factor)"],
    ["q_integrand_from_d40 = sp.simplify(sp.diff(d38_pert_integrand, lam, 2).subs(lam, 0) / (8 * sp.pi))", "q_integrand_from_d40 = sp.simplify(sp.diff(d38_pert_integrand, lam, 2).subs(lam, 0) / (4 * sp.pi))"],
    ["varpi_d41 = -tj * h / 2 + (tj / v**2) * sp.Integral(w_var * h.subs(v, w_var), (w_var, eps, v))", "varpi_d41 = -tj * h / 2 - (tj / v**2) * sp.Integral(w_var * h.subs(v, w_var), (w_var, eps, v))"],
    ["v2_varpi = eps_val**2 * varpi_eps - (tj / 2) * sp.integrate(v**2 * sp.diff(h, v), (v, eps_val, v))", "v2_varpi = eps_val**2 * varpi_eps + (tj / 2) * sp.integrate(v**2 * sp.diff(h, v), (v, eps_val, v))"],
    ["rhs = sp.simplify((2 / tj) * sp.integrate(v2_varpi * sp.diff(g, v), (v, eps_val, 1)))", "rhs = sp.simplify((1 / tj) * sp.integrate(v2_varpi * sp.diff(g, v), (v, eps_val, 1)))"],
    ["-(2 / tj) * (v2_varpi.subs(v, 1) * g.subs(v, 1) - v2_varpi.subs(v, eps_val) * g.subs(v, eps_val))", "(2 / tj) * (v2_varpi.subs(v, 1) * g.subs(v, 1) - v2_varpi.subs(v, eps_val) * g.subs(v, eps_val))"],
    ["expected_omega_raw\": -(1 - eps_val**3) / 3", "expected_omega_raw\": -(1 - eps_val**2) / 3"],
    ["w_val = -h_val / iv.mpf(2) + int_wh / (vv * vv)", "w_val = -h_val / iv.mpf(2) - int_wh / (vv * vv)"],
    ["tj2 = iv.mpf((j - 1) * (j + 2)) / iv.mpf(2)", "tj2 = iv.mpf((j - 1) * (j + 2)) / iv.mpf(4)"],
    ["f_r = 1 - (b / r) ** (m - 1)", "f_r = 1 + (b / r) ** (m - 1)"],
    ["n_vec = sp.Matrix([-1 / R, -f_r / (2 * R)])", "n_vec = sp.Matrix([-1 / R, f_r / (2 * R)])"],
    ["kappa = v * hp**2 / (4 * m)", "kappa = v * hp**2 / (2 * m)"],
    ["weight = vv * (vv ** (m - 1) - a0_iv)", "weight = vv * (vv ** (m - 1) + a0_iv)"],
    ["Tm_h = h_val - (integral_wm1_h * iv.mpf(m)) / (vv**m)", "Tm_h = h_val + (integral_wm1_h * iv.mpf(m)) / (vv**m)"],
    ["coeff_bose = sp.simplify(6 * sp.zeta(4))", "coeff_bose = sp.simplify(3 * sp.zeta(4))"],
    ["zpe_lower_int = sp.integrate((nu / C_const) ** sp.Rational(1, 3) / (2 * s), (nu, 0, M_cut))", "zpe_lower_int = sp.integrate((nu / C_const) ** sp.Rational(1, 3) / s, (nu, 0, M_cut))"],
    ["d49_rhs_lower = iv.mpf(1) / (s_iv * iv.exp(s_iv) * exp_max)", "d49_rhs_lower = iv.mpf(100) / (s_iv * iv.exp(s_iv) * exp_max)"],
    ["f_V = z1_reg / z1_tot", "f_V = z1_nonreg / z1_tot"]
  ],
  "shale_obstruction": [
    ["scale = 1 / sp.sqrt(4 * sp.pi * n)", "scale = 1 / sp.sqrt(2 * sp.pi * n)"],
    ["psi_c = sp.sqrt(2) * (sp.cos(2 * sp.pi * n * u) - 1)", "psi_c = sp.sqrt(2) * sp.cos(2 * sp.pi * n * u)"],
    ["(2 * eps - v) / (2 * v**2)", "(eps - v) / (2 * v**2)"],
    ["(2.0 * eps - v) / (2.0 * v**2)", "(eps - v) / (2.0 * v**2)"],
    ["-s / (2.0 * v) + (L / (2.0 * math.pi * n * v**2)) * (1.0 - c)", "-s / (2.0 * v) - (L / (2.0 * math.pi * n * v**2)) * (1.0 - c)"],
    ["d_val = math.pi * n / (8.0 * L * alpha_s)", "d_val = math.pi * n / (4.0 * L * alpha_s)"],
    ["    J_in = -J_symp\n    return D0, W, J_symp, J_in", "    J_in = J_symp\n    return D0, W, J_symp, J_in"],
    ["    tj2 = 0.5 * (j - 1) * (j + 2)\n    M = D0 + tj2 * W", "    tj2 = 0.25 * (j - 1) * (j + 2)\n    M = D0 + tj2 * W"],
    ["K = M_half @ absA @ M_half", "K = M_mhalf @ absA @ M_mhalf"],
    ["hs_sq_R = 0.25 * float(np.sum(k_eigs + 1.0 / k_eigs - 2.0))", "hs_sq_R = 0.5 * float(np.sum(k_eigs + 1.0 / k_eigs - 2.0))"],
    ["nu = 2.0 / sigmas_paired", "nu = 1.0 / sigmas_paired"],
    ["Omega = 2.0 * alpha_s * T_symp", "Omega = 2.0 * alpha_s * T_symp.T"],
    ["D0 = np.diag(((n_idx * math.pi) / L) ** 2 / 8.0)", "D0 = np.diag(((n_idx * math.pi) / L) ** 2 / 4.0)"],
    ["Tphi[k - 1] = -phi_v / (2.0 * v) + int_phi / (v**2)", "Tphi[k - 1] = -phi_v / (2.0 * v) - int_phi / (v**2)"],
    ["u1 = -C2 / norm_C", "u1 = C2 / norm_C"],
    ["return Te1_jet(t) * u2 - Te2_jet(t) * u1", "return Te1_jet(t) * u2 + Te2_jet(t) * u1"],
    ["norm_D0u = pi_iv / (iv.mpf(8) * L)", "norm_D0u = pi_iv / (iv.mpf(2) * L)"],
    ["hs_C_min_all_j = (d_lo * d_lo) / (iv.mpf(4) * (iv.mpf(1) + d_lo))", "hs_C_min_all_j = (d_lo * d_lo) / (iv.mpf(2) * (iv.mpf(1) + d_lo))"]
  ],
  "v4_app_c4_weyl": [
    ["c28_expected = sp.pi * sp.exp(-2 * qbar_real)", "c28_expected = 2 * sp.pi * sp.exp(-2 * qbar_real)"],
    ["c29_sharp_const = sp.simplify(2 * sp.sqrt(2 / D) * sp.sqrt(c29_sum))", "c29_sharp_const = sp.simplify(sp.sqrt(2 / D) * sp.sqrt(c29_sum))"],
    ["F_expected = sp.simplify((-r - (1 - r) * sp.log(1 - r) - r * sp.log(eps)).subs(r, r_sub))", "F_expected = sp.simplify((-r + (1 - r) * sp.log(1 - r) - r * sp.log(eps)).subs(r, r_sub))"],
    ["sym_kernel = sp.Abs(k) * kp - k * sp.Abs(kp)", "sym_kernel = sp.Abs(k) * kp + k * sp.Abs(kp)"],
    ["h_Sp = -up + v * upp", "h_Sp = up + v * upp"],
    ["term_nonderiv = -F_eps * (h_S / v)", "term_nonderiv = F_eps * (h_S / v)"],
    ["leading_iv = -(lam_iv / iv.mpf(2)) * I_target_iv", "leading_iv = -lam_iv * I_target_iv"],
    ["E_y = alpha * (x + y) / 2 - sigma**2 * (x - y) ** 2 / (2 * hbar**2) - y**2 / 2", "E_y = alpha * y - sigma**2 * (x - y) ** 2 / (2 * hbar**2) - y**2 / 2"],
    ["a = iv.mpf(1) / (iv.mpf(8) * R_iv * R_iv)", "a = iv.mpf(1) / (iv.mpf(4) * R_iv * R_iv)"],
    ["beta = iv.mpf(2) * (s_iv / h_iv) ** 2", "beta = (s_iv / h_iv) ** 2"],
    ["cross_term = iv.mpf(2) * iv.sqrt(A1_sq * A2_sq) * iv.sqrt(pi_iv / (g1 + g2))", "cross_term = iv.mpf(0)"],
    ["naive_ceiling = s_iv / (iv.mpf(2) * iv.sqrt(pi_iv) * h_iv)", "naive_ceiling = s_iv / (iv.sqrt(pi_iv) * h_iv)"],
    ["return iv.sqrt((p_iv ** (iv.mpf(1) / p_iv)) / (q_iv ** (iv.mpf(1) / q_iv)))", "return (p_iv ** (iv.mpf(1) / p_iv)) / (q_iv ** (iv.mpf(1) / q_iv))"],
    ["r_abs = abs((iv.mpf(2) - g_iv) / (iv.mpf(2) + g_iv))", "r_abs = abs((iv.mpf(1) - g_iv) / (iv.mpf(1) + g_iv))"],
    ["f_lp_norm = (p_iv ** (-iv.mpf(1) / p_iv)) * (g_iv ** (-iv.mpf(1) / q_iv))", "f_lp_norm = (p_iv ** (-iv.mpf(1) / q_iv)) * (g_iv ** (-iv.mpf(1) / q_iv))"],
    ["n_out = eta_iv * n1 + (iv.mpf(1) - eta_iv) * n2", "n_out = eta_iv * n1 + eta_iv * n2"],
    ["(eta_iv ** (-iv.mpf(1) / pp))", "(eta_iv ** (-iv.mpf(1) / p_iv))"],
    ["D_R = iv.mpf(1) / (R_iv * R_iv * s_iv * s_iv) + iv.mpf(4) / (h_iv * h_iv)", "D_R = iv.mpf(1) / (R_iv * R_iv * s_iv * s_iv) + iv.mpf(1) / (h_iv * h_iv)"],
    ["full_L2_sq = (R_iv * s_iv / (iv.mpf(4) * h_iv))", "full_L2_sq = (R_iv * s_iv / (iv.mpf(2) * h_iv))"],
    ["* mp.cos(2 * um * vm / (hm**3 * D_R))", "* mp.cos(um * vm / (hm**3 * D_R))"]
  ]
}
```
