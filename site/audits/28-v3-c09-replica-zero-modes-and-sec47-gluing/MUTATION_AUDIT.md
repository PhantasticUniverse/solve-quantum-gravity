# Mutation replay

The catalogue has 129 single-edit trials in the two mathematical helpers. Each row gives a unique literal search and its replacement, numbered in order within its module. `R07` is the seventh `v3_replica_oneloop` edit and `G07` the seventh `v3_gluing_and_smatrix` edit.

- **R01–R70 (Part I).** The imported 53/45. The Christoffel and Riemann signs and the Christoffel ½. The Kretschmann contraction. Both covariant-derivative connections. The X₁ and X₂ components and the Lie-bracket sign. The ghost operator's second derivative and its box coefficient. The DeWitt trace factor −½ and the index raising. The de Donder trace factor. The Lichnerowicz curvature coefficient and box. The b-powers of √g and g_φφ, the barred covector, the volume prefactor and the exterior integrand. Gauss–Bonnet. The opening-angle sign, the zero-mode count, the (4π)² normalisation, log b → log s, the band width, the q map, s_M ∝ M², and the Δs and Jacobian terms. The completed square, the width term and the replica weight. Both Beta moments, the clock mean, the soft-edge spread, the joint law and its density. The zero-mode count, the heat-kernel weight 2 − β and the log s conversion. The b-power of J_n and the zero-mode log b. The cyclic index, the matching sign and the Rodrigues term. The nascent-delta Gaussian (both the sign and the 4πε normalisation), its exponent sign and the quadrature weight. Christodoulou's two terms, the Kerr area and the s_M branch. The 8π² of (D.78), the Hermite √2 and π^{3/2}. The ball subleading sign and volume. The finite-difference step. The clock exponent ½. Sen's shifts −1 and −3 and the ln a → ln A halving. The signs of the Ricci terms in Δ_gh and Δ_L (R69, R70, added in Round 2).
- **G01–G59 (Part II).** The bracket's corner term and quadrature weight, the w factor of (4.43), the exact piecewise bracket (corner term, slope, flat panels), the 4π's of (4.46) and the sphere weights. exp(−M), both witness matrices, the monotone family exponent, the quantized bracket's corner term and integrand, and the mpmath sign. The half-line erfc, the −δ²/4 exponent, the midpoint shift, the squared overlap and the δ/(2Δs²) tilt. The glued density's Gaussian width and tilt sign, its normalisation, the discrete tilt, the e^{−1} of (4.51), the λ in its denominator, the sign of λ and the tail bound's interval. The displacement elements (power of z, mirror sign, Gaussian, Laguerre order, factorial ratio), the ladder, the generator and the exponential sign. The Moyal phase sign and conjugation, the F₂F₁ order, the z + w shift, the four-mode in/out assignment, both polar-rule factors and the Fourier coefficient's −z. The Fock ladder factors and word order, normal ordering, the Weyl weight and the ħ^{deg/2} scaling. The Hermitian conjugate exchange, the dressing μ, the quartic degree, ħ in the evolution, the rotation, the sign and normalisation of (7.6), and the ordering difference.

Six edits survived, or were killed only by an exception, in the first full replay. They are kept in the catalogue, and the suite was strengthened instead:

- `R18`, the Lichnerowicz coefficient −2 → −1 on R_acbd h^cd, survived because a conformal mode h = φg on a Ricci-flat background sees R_acbd g^cd = R_ab = 0. The suite now checks Δ_L(£_X g) = £_{Δ_gh X} g on two non-Killing fields.
- `R50`, the Rodrigues term, survived because the kernel dimension test is insensitive to non-orthogonal "rotations". The rotation helper is now checked to be orthogonal, with trace 1 + 2 cos θ.
- `R62`, the sign of the subleading ball term, survived because that term is e^{−s}-small in every slope test. The ball average is now compared with quadrature at aR² = O(1).
- `G23`, the glued tilt sign, and `G24`, the normalisation Z → Z², survived because (4.51) holds for every positive measure. The glued law is now checked at αN = 0 against the closed-form truncated Gaussian.
- `G43`, √x → x in the polar rule, failed only through an overflow warning. The rule's zeroth and second moments are now asserted first.

The Round 1 review (Neon) found two more survivors, now catalogued as `R69` and `R70`. Both flip a Ricci-term sign: −R_abX^b → +R_abX^b in the ghost operator, and +R_ach^c_b + R_bch^c_a → − in Δ_L. Every metric in the suite was Ricci-flat, so neither sign was visible. The suite now checks Schwarzschild–de Sitter, where Ric = Λg: Δ_L g = 0 kills `R70`, and Δ_gh ∂_φ = 0 kills `R69`. Both survived the 26-test suite (15/15 passed in `test_v3_replica_oneloop.py`) before the check was added.

Run this block from the repository root with its Python audit environment active. It checks a clean baseline, isolates each fault, enforces a 120-second timeout per pytest invocation, and reports a kill only on a failing test assertion. An unexpected pass, timeout, or exception-only failure aborts the replay. Temporary copies are removed on exit.

```json
{
  "v3_replica_oneloop": [
    ["A4_GRAVITON_GHOST = sp.Rational(53, 45)", "A4_GRAVITON_GHOST = sp.Rational(53, 90)"],
    ["(sp.diff(g[d, b], x[c]) + sp.diff(g[d, c], x[b])", "(sp.diff(g[d, b], x[c]) - sp.diff(g[d, c], x[b])"],
    ["- sp.diff(g[b, c], x[d])) for d in range(dim)) / 2)", "- sp.diff(g[b, c], x[d])) for d in range(dim)) / 4)"],
    ["sp.diff(gam[a][d][b], x[c]) - sp.diff(gam[a][c][b], x[d])", "sp.diff(gam[a][d][b], x[c]) + sp.diff(gam[a][c][b], x[d])"],
    ["gam[a][c][e] * gam[e][d][b] - gam[a][d][e] * gam[e][c][b]", "gam[a][c][e] * gam[e][d][b] + gam[a][d][e] * gam[e][c][b]"],
    ["up = ginv[a, a] * ginv[b, b] * ginv[c, c] * ginv[d, d]", "up = ginv[a, a] * ginv[b, b] * ginv[c, c]"],
    ["total += low[a, b, c, d] ** 2 * up", "total += low[a, b, c, d] * up"],
    ["- sum(gam[c][a][b] * X[c] for c in range(dim))", "+ sum(gam[c][a][b] * X[c] for c in range(dim))"],
    ["gam[e][c][a] * T[e, b] + gam[e][c][b] * T[a, e]", "gam[e][c][a] * T[e, b] - gam[e][c][b] * T[a, e]"],
    ["X1 = [0, 0, -sp.sin(ph), -sp.cot(th) * sp.cos(ph)]", "X1 = [0, 0, -sp.sin(ph), sp.cot(th) * sp.cos(ph)]"],
    ["X2 = [0, 0, sp.cos(ph), -sp.cot(th) * sp.sin(ph)]", "X2 = [0, 0, sp.cos(ph), -sp.tan(th) * sp.sin(ph)]"],
    ["X[b] * sp.diff(Y[a], x[b]) - Y[b] * sp.diff(X[a], x[b])", "X[b] * sp.diff(Y[a], x[b]) + Y[b] * sp.diff(X[a], x[b])"],
    ["second = cov_tensor2(x, gam, nab)", "second = cov_tensor2(x, gam, nab.T)"],
    ["ghost = [sp.simplify(-box[b] - sum(", "ghost = [sp.simplify(-2 * box[b] - sum("],
    ["dewitt = sp.simplify(hh - trace**2 / 2)", "dewitt = sp.simplify(hh - trace**2 / 4)"],
    ["hup = ginv * h * ginv", "hup = ginv * h"],
    ["- sp.diff(trace, x[b]) / 2) for b in range(dim)]", "- sp.diff(trace, x[b]) / 4) for b in range(dim)]"],
    ["lich[a, b] = simplify_trig(-box - 2 * rterm + mixed)", "lich[a, b] = simplify_trig(-box - rterm + mixed)"],
    ["box = sum(ginv[c, d] * nnh[d, c, a, b]", "box = sum(ginv[c, d] * nnh[d, c, a, b] / 2"],
    ["sqrtg = b**4 * rb**2 * sp.sin(th)", "sqrtg = b**3 * rb**2 * sp.sin(th)"],
    ["gphph = b**2 * rb**2 * sp.sin(th) ** 2", "gphph = b * rb**2 * sp.sin(th) ** 2"],
    ["xi_low = rb**2 * sp.sin(th) ** 2", "xi_low = rb * sp.sin(th) ** 2"],
    ["vol = 2 * sp.pi * sp.integrate(sqrtg, *lims)", "vol = sp.pi * sp.integrate(sqrtg, *lims)"],
    ["sp.integrate(r**2 * sp.sin(th) * r**2 * sp.sin(th) ** 2,", "sp.integrate(r**2 * sp.sin(th) * r * sp.sin(th) ** 2,"],
    ["2 / b**2 * b**2 * sp.sin(th)", "1 / b**2 * b**2 * sp.sin(th)"],
    ["i_diff = 8 * sp.pi * (1 - n_rep) * gb", "i_diff = 8 * sp.pi * (n_rep - 1) * gb"],
    ["(4 * sp.pi) ** 2 + n_rep - 1", "(4 * sp.pi) ** 2 + 2 * n_rep - 2"],
    ["curvature_only = A4_GRAVITON_GHOST * i_diff / (4 * sp.pi) ** 2", "curvature_only = A4_GRAVITON_GHOST * i_diff / (4 * sp.pi)"],
    ["log_w = per_log_b / 2", "log_w = per_log_b"],
    ["(y, a1, a2)) * s_star", "(y, a1, a2))"],
    ["sp.Eq(q / (2 * (1 - q)), c_d)", "sp.Eq(q / (1 - q), c_d)"],
    ["s_m = 4 * sp.pi * G * M**2\n", "s_m = 4 * sp.pi * G * M**3\n"],
    ["c_m = c_d + log_exponent(1 / s_star, s_star) + jac", "c_m = c_d + jac"],
    ["sn = sb - (n - 1) * sig**2 / n", "sn = sb + (n - 1) * sig**2 / n"],
    ["sp.sqrt(2 * sp.pi * sig**2 / n_rep)", "sp.sqrt(2 * sp.pi * sig**2 * n_rep)"],
    ["ratio = sp.exp(-(n_rep - 1) * s)", "ratio = sp.exp((n_rep - 1) * s)"],
    ["m1 = c / (c + 1)", "m1 = (c + 1) / (c + 2)"],
    ["m2 = c / (c + 2)", "m2 = c / (c + 3)"],
    ["return 2 * c / (2 * c + 1)", "return c / (c + 1)"],
    ["return mp.sqrt(mom(2) * mom(0) / mom(1) ** 2 - 1)", "return mp.sqrt(mom(2) / mom(1) ** 2 - 1)"],
    ["return min(x * x, a) ** c", "return min(x, a) ** c"],
    ["lambda y: c * y ** (c - 1)", "lambda y: y ** (c - 1)"],
    ["count = shared - n_rep * per_copy", "count = shared - per_copy"],
    ["log_ratio = (2 - beta) * count", "log_ratio = (1 - beta) * count"],
    ["return sp.Rational(1, 2) * sp.simplify(-sp.diff(log_ratio, n_rep))", "return sp.simplify(-sp.diff(log_ratio, n_rep))"],
    ["jn = sp.sqrt(n_rep * cv * b**4 / (lp**4 * s**2))", "jn = sp.sqrt(n_rep * cv * b**3 / (lp**4 * s**2))"],
    ["expr = (n_rep - 1) * sp.log(b / lp)", "expr = (n_rep - 1) * sp.log(b**2 / lp)"],
    ["j = (i + 1) % n", "j = min(i + 1, n - 1)"],
    ["3 * j:3 * j + 3] += np.eye(3)", "3 * j:3 * j + 3] -= np.eye(3)"],
    ["(1 - np.cos(angle)) * k @ k", "(1 + np.cos(angle)) * k @ k"],
    ["alpha = sign * a * J**2 + 1 / (4 * eps)", "alpha = -sign * a * J**2 + 1 / (4 * eps)"],
    ["return J / mp.sqrt(4 * mp.pi * eps)", "return J / mp.sqrt(2 * mp.pi * eps)"],
    ["mp.exp(-gamma * c**2 / (4 * eps * alpha))", "mp.exp(gamma * c**2 / (4 * eps * alpha))"],
    ["f = lambda z: mp.exp(-sign * a * z**2)", "f = lambda z: mp.exp(sign * a * z**2)"],
    ["christodoulou = A / (16 * sp.pi * G**2)", "christodoulou = A / (8 * sp.pi * G**2)"],
    ["+ 4 * sp.pi * J**2 / A", "+ 4 * sp.pi * J**2 / (2 * A)"],
    ["kerr_area = 8 * sp.pi * G**2", "kerr_area = 4 * sp.pi * G**2"],
    ["sp.sqrt(sm**2 - 16 * sp.pi**2 * j**2)", "sp.sqrt(sm**2 - 8 * sp.pi**2 * j**2)"],
    ["np.eye(3) + 8 * np.pi**2 * np.asarray(C)", "np.eye(3) + 4 * np.pi**2 * np.asarray(C)"],
    ["jv = np.sqrt(2) * grid @ L.T", "jv = grid @ L.T"],
    ["axis=1) / s)) / np.pi**1.5", "axis=1) / s)) / np.pi"],
    ["mp.erf(mp.sqrt(a) * R) - 2 * mp.pi * R / a", "mp.erf(mp.sqrt(a) * R) + 2 * mp.pi * R / a"],
    ["return inner / (4 * mp.pi * R**3 / 3)", "return inner / (4 * mp.pi * R**2 / 3)"],
    ["mp.log(f(s * mp.e ** (-h)))) / (2 * h)", "mp.log(f(s * mp.e ** (-h)))) / h"],
    ["return ell * sp.sqrt(s / s_star)", "return ell * s / s_star"],
    ["'fixed_J_vector': (sp.Rational(212, 45), -1)", "'fixed_J_vector': (sp.Rational(212, 45), -2)"],
    ["'singlet': (sp.Rational(212, 45), -3)", "'singlet': (sp.Rational(212, 45), -2)"],
    ["return (local + shift) / 2", "return local + shift / 2"],
    ["- sum(ric[b, c] * Xup[c] for c in range(dim))", "+ sum(ric[b, c] * Xup[c] for c in range(dim))"],
    ["- 2 * rterm + mixed)", "- 2 * rterm - mixed)"]
  ],
  "v3_gluing_and_smatrix": [
    ["np.sum(w * np.exp(-xi(ws))) - np.exp(-xi(1.0))", "np.sum(w * np.exp(-xi(ws))) + np.exp(-xi(1.0))"],
    ["return v * np.exp(-xi(v)) + 0.5 * (1 - v)", "return v * np.exp(-xi(v)) + (1 - v)"],
    ["np.sum(w * ws * (-dxi(ws))", "np.sum(w * (-dxi(ws))"],
    ["total = v * np.exp(-values[0]) - np.exp(-values[-1])", "total = np.exp(-values[0]) - np.exp(-values[-1])"],
    ["(np.exp(-x0) - np.exp(-x1)) / slope", "(np.exp(-x0) - np.exp(-x1)) * slope"],
    ["total += (w1 - w0) * np.exp(-x0) if slope", "total += (w1 - w0) if slope"],
    ["first = np.sum(weights * rho) / (4 * np.pi)", "first = np.sum(weights * rho) / (2 * np.pi)"],
    ["return first, np.sqrt(area / (4 * np.pi))", "return first, np.sqrt(area / (2 * np.pi))"],
    ["np.full(2 * n, np.pi / n)", "np.full(2 * n, 2 * np.pi / n)"],
    ["return (V * np.exp(-w)) @ V.T", "return (V * np.exp(w)) @ V.T"],
    ["WITNESS_A = np.array([[4.0, 0.0], [0.0, 0.0]])", "WITNESS_A = np.array([[4.0, 0.0], [0.0, 1.0]])"],
    ["WITNESS_D = 3.0 * np.outer([3.0, 1.0], [3.0, 1.0])", "WITNESS_D = 3.0 * np.outer([1.0, 1.0], [1.0, 1.0])"],
    ["((w - v) / (1 - v)) ** power * D", "((w - v) / (1 - v)) ** (1 / power) * D"],
    ["total = v * expm_neg(family(v)) - expm_neg(family(1.0))", "total = v * expm_neg(family(v)) + expm_neg(family(1.0))"],
    ["total = total + wi * expm_neg(family(xi))", "total = total + wi * expm_neg(family(v))"],
    ["return mp.expm(-mp.matrix(M.tolist()))", "return mp.expm(mp.matrix(M.tolist()))"],
    ["mp.erfc(-mp.mpf(m) / (sd * mp.sqrt(2)))", "mp.erfc(mp.mpf(m) / (sd * mp.sqrt(2)))"],
    ["log_overlap2 = (-delta**2 / (4 * var)", "log_overlap2 = (-delta**2 / (8 * var)"],
    ["half_line_gaussian(sb + delta / 2, var))", "half_line_gaussian(sb + delta, var))"],
    ["return -mp.expm1(log_overlap2)", "return -mp.expm1(2 * log_overlap2)"],
    ["mp.exp(delta * s / (2 * ds**2)) * chi(s)", "mp.exp(delta * s / ds**2) * chi(s)"],
    ["- (s - sb) ** 2 / ds**2 + lam * s - logpeak)", "- (s - sb) ** 2 / (2 * ds**2) + lam * s - logpeak)"],
    ["/ ds**2 + lam * s - logpeak)", "/ ds**2 - lam * s - logpeak)"],
    ["mp.quad(dens, [0, min(s0, pts[1]), s0]) / Z", "mp.quad(dens, [0, min(s0, pts[1]), s0]) / Z**2"],
    ["q = p * np.exp(lam * s)", "q = p * np.exp(2 * lam * s)"],
    ["return mean, np.exp(lam * s0 - 1) / (lam * below)", "return mean, np.exp(lam * s0 - 2) / (lam * below)"],
    ["return mean, mp.exp(lam * s0 - 1) / (lam * prob), lam, prob", "return mean, mp.exp(lam * s0 - 1) / prob, lam, prob"],
    ["lam = 2 * mp.mpf(delta) / mp.mpf(ds) ** 2", "lam = -2 * mp.mpf(delta) / mp.mpf(ds) ** 2"],
    ["mp.quad(g, [0, s0]) / mp.quad(g, [s1,", "mp.quad(g, [0, s0 / 2]) / mp.quad(g, [s1,"],
    ["* z ** (m - n) * mp.exp(-x / 2)", "* mp.conj(z) ** (m - n) * mp.exp(-x / 2)"],
    ["* (-mp.conj(z)) ** (n - m)", "* (mp.conj(z)) ** (n - m)"],
    ["mp.exp(-x / 2) * mp.laguerre(n, m - n, x)", "mp.exp(-x) * mp.laguerre(n, m - n, x)"],
    ["mp.laguerre(n, m - n, x)", "mp.laguerre(m, m - n, x)"],
    ["return mp.sqrt(mp.factorial(n) / mp.factorial(m))", "return mp.sqrt(mp.factorial(m) / mp.factorial(n))"],
    ["return np.diag(np.sqrt(np.arange(1, K)), 1)", "return np.diag(np.sqrt(np.arange(1, K)), -1)"],
    ["G = z * a.T - np.conj(z) * a", "G = np.conj(z) * a.T - z * a"],
    ["return (V * np.exp(-1j * w)) @ V.conj().T", "return (V * np.exp(1j * w)) @ V.conj().T"],
    ["return np.exp(1j * np.imag(", "return np.exp(-1j * np.imag("],
    ["np.conj(np.atleast_1d(w))", "np.atleast_1d(w)"],
    ["moyal_phase(z, w) * F2 @ F1)", "moyal_phase(z, w) * F1 @ F2)"],
    ["return [(z + w, moyal_phase", "return [(z - w, moyal_phase"],
    ["return disp_elem(0, 1, z[0]) * disp_elem(0, 1, z[1])", "return disp_elem(1, 0, z[0]) * disp_elem(0, 1, z[1])"],
    ["z = (np.sqrt(x)[:, None]", "z = (x[:, None]"],
    ["weights = (0.5 * w[:, None]", "weights = (w[:, None]"],
    ["return disp_elem(n, m, -z) / mp.pi", "return disp_elem(n, m, z) / mp.pi"],
    ["new, factor = k + 1, np.sqrt(k + 1)", "new, factor = k + 1, np.sqrt(k)"],
    ["new, factor = k - 1, np.sqrt(k)", "new, factor = k - 1, np.sqrt(k + 1)"],
    ["for mode, dag in reversed(word):", "for mode, dag in word:"],
    ["[(mode, True)] * m + [(mode, False)] * n", "[(mode, False)] * n + [(mode, True)] * m"],
    ["return [(1.0 / comb(m + n, m),", "return [(1.0 / comb(m + n, m) / 2,"],
    ["return hbar ** (deg / 2) * M", "return hbar ** deg * M"],
    ["exch = [[(0, 1), (0, 1), (1, 0), (1, 0)], [(1, 0), (1, 0), (0, 1), (0, 1)]]", "exch = [[(0, 1), (0, 1), (1, 0), (1, 0)]]"],
    ["H += g * mu * monomial_matrix(", "H += g * monomial_matrix("],
    ["q[j] = (2, 2)", "q[j] = (1, 1)"],
    ["np.exp(-1j * w * time / hbar)", "np.exp(-1j * w * time)"],
    ["ROTATION = (2, 3, 1, 0)", "ROTATION = (1, 0, 3, 2)"],
    ["0.5 * (plus @ S @ plus - minus @ S @ minus)", "0.5 * (plus @ S @ plus + minus @ S @ minus)"],
    ["(k12 - k34) / np.sqrt(2)", "(k12 - k34) / 2"],
    ["- dressed_exchange_hamiltonian(1.0, 1.0, 0.0, 'normal', hbar, basis))", "- dressed_exchange_hamiltonian(1.0, 1.0, 0.0, 'weyl', hbar, basis))"]
  ]
}
```

```sh
python - <<'PY'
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

suite = Path("audits/28-v3-c09-replica-zero-modes-and-sec47-gluing").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text()
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
prefix = {"v3_replica_oneloop": "R", "v3_gluing_and_smatrix": "G"}
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
           OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
for key in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(key, None)
command = [sys.executable, "-I", "-B", "-m", "pytest", "-q", "--tb=short",
           "--noconftest", "-p", "no:cacheprovider", "-W", "error"]

def pytest(path, target):
    return subprocess.run(command + [target], cwd=path, env=env, timeout=120,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

def replay(case):
    label, module, old, new = case
    with tempfile.TemporaryDirectory(prefix="a28-mutant-") as workdir:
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
        result = pytest(path, "test_" + module + ".py")
        # Require an actual test assertion. Collection failures, numerical
        # exceptions alone, crashes, timeouts and unexpected passes are errors.
        if result.returncode != 1 or not re.search(r"^E\s+(?:assert\b|AssertionError\b)", result.stdout, re.M):
            raise RuntimeError(f"{label} failed to produce an assertion kill\n{result.stdout}")
        return label, module, syntax

with tempfile.TemporaryDirectory(prefix="a28-baseline-") as workspace:
    for source in suite.glob("*.py"):
        shutil.copyfile(source, Path(workspace) / source.name)
    baseline = pytest(workspace, ".")
    if baseline.returncode or "skipped" in baseline.stdout:
        raise RuntimeError(baseline.stdout)
    print("Baseline:", baseline.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [(prefix[module] + f"{i:02}", module, old, new)
         for module, edits in catalogue.items() for i, (old, new) in enumerate(edits, 1)]
seen = set()
with ThreadPoolExecutor(max_workers=3) as pool:
    for label, module, syntax in pool.map(replay, cases):
        assert (module, syntax) not in seen, label
        seen.add((module, syntax))
        print(label, "assertion-killed", flush=True)
print(f"{len(seen)}/{len(cases)} assertion-killed")
PY
```

The baseline passed all 27 tests. All 70 `v3_replica_oneloop` mutants and all 59 `v3_gluing_and_smatrix` mutants failed by assertion (129/129). No mutant survived, timed out, or failed only by exception. The 129 mutated programs are pairwise distinct (checked by AST).
