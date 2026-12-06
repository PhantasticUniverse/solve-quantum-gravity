# Mutation replay

The catalogue has 107 single-edit trials in the three mathematical helpers. Each row gives a unique literal search and replacement, numbered in order within its module, so `E07` is the seventh `exact_clock_jensen` edit, `T07` the seventh `two_cone_bessel` edit and `G07` the seventh `geometric_clock_and_modular` edit.

- **E01–E40 (Part I).** Entropy and relative-entropy constants, the tail weight and density normalisation, the transit time and its floor, the depth map and its inverse, the Galerkin forms (area weight, curvature mass, basis derivative, ratio normalisation), the packet derivatives and pairing, the exact-clock integrand and its three pieces, the Jensen coefficient, the curved speed, circle focusing, holonomy rate, Christoffel sign and frame angle, every counting branch (closed endpoint, zero-point floor, normal-ordering factor, odd parts, budget range, Fibonacci step) and the packet area weight.
- **T01–T35 (Part II).** Both Bessel branches (trapezoid sign, crossover, Hankel coefficients, sign pattern, phase), the zero order, the transport sign, mode phase and derivative, the Klein–Gordon norm, the bilinear form, both Bogoliubov boundary terms, the integral factor, the conjugations and both coefficient signs, the remainder offset, the test-vector normalisation, the Galerkin clock and charge, window normalisation and moments, the vertex amplitude, gamma, the radial power, the kernel prefactor, the vertex law, the cancelling solve, the test-vector block end and the gamma series.
- **G01–G32 (Part III).** The wave profile, both Jacobi integrals, the first- and second-order edge coefficients, the polarisation weights, angular averaging, the edge Newton correction, the radius correction, the cap shift, the area and clock integrands, the q-row reflection and polarisation factor, the Taylor recursion and both series centres, the clock slope, energy normalisation, cap fraction, angular weights, elapsed parameter, the matched-pair target, the TT projector, the Green-function sign, the 1/R factor, the lapse, the right-hand side, the curl inverse, the nonlocal pairing and the trace term of the spectral TT projection.

Three edits replaced or exposed weaknesses during construction. They are kept in the catalogue. `E16` originally divided the sine phase by two; that basis made the Cholesky factorisation fail rather than an assertion, so the catalogue now drops the mode number from the derivative instead. `T18` (the sign of alpha) first survived because every test used only |alpha|^2 or the bilinear canonical identity. The suite now also checks alpha against an independent pairing, as it already did for beta. `G03` (the lower limit of the second q-side Jacobi integral) first survived because `sp.quo` silently dropped the remainder of a non-divisible polynomial. The helper now uses exact rational cancellation, so a non-divisible field changes the result.

Four further edits came from Clean-Room Gemini 4 Neon's Round 1 blind mutation of PR #56, where they survived the 103-edit suite. `E40` (area weight v → v² in `packet_forms`) survived because every packet check sat at depth ≥ 4, where v ≈ 1; the suite now compares all three packet forms at depths 0.5 and 1 with a quadrature in v. `T34` (block end start^1.5 → start^1.4) survived because the test rebuilt the block itself; it now checks the support and the level of the test vector. `T35` (sign of the t²/2 series term in gamma) survived because the kernel sees gamma only through products gamma(ωr) gamma(ω'r) on the innermost radial nodes, where a sign flip of the leading term cancels at leading order; gamma is now checked against mpmath on both sides of the switch. `G32` (the trace term ½ → ¼ of the spectral TT projection) survived because the integrated identity and curl Z = P need only div P = 0; the split now also reports max |tr P| and max |div P| relative to max |P|, and the trace is what kills it.

Run this block from the repository root with its Python audit environment active. It checks a clean baseline, isolates each fault, enforces a 120-second timeout per pytest invocation, and reports a kill only on a failing test assertion. An unexpected pass, timeout, or exception-only failure aborts the replay. Temporary copies are removed on exit.

```json
{
  "exact_clock_jensen": [
    ["- np.log(lam) + 1 - 1 / lam", "+ np.log(lam) + 1 - 1 / lam"],
    ["- np.log(lam) + 1 - 1 / lam", "- np.log(lam) - 1 / lam"],
    ["return 1 / lam - 1 + np.log(lam)", "return 1 / lam - 1 - np.log(lam)"],
    ["((1 - v) / (1 - eps)) ** lam", "((1 - v) / (1 - eps)) ** (1 - lam)"],
    ["(1 - v) ** (lam - 1) / (1 - eps) ** lam", "(1 - v) ** (lam - 1) / (1 - eps)"],
    ["(1 - eps) / (1 - lam) - (1 - eps) ** 2 / (2 - lam)", "(1 - eps) / (1 - lam) - (1 - eps) / (2 - lam)"],
    ["return (1 - eps) / (1 - lam) -", "return (1 - eps) / (2 * (1 - lam)) -"],
    ["return np.pi * eps / transit_time(lam, eps)", "return np.pi / transit_time(lam, eps)"],
    ["return np.pi * eps / transit_time(lam, eps)", "return 2 * np.pi * eps / transit_time(lam, eps)"],
    ["return 1 - (1 - eps) * np.exp(-t)", "return 1 - (1 - eps) * np.exp(-2 * t)"],
    ["return t - (1 - eps) * (1 - np.exp(-t))", "return t - (1 - eps) * (1 + np.exp(-t))"],
    ["* (1 - np.exp(-(1 + om) * t)) / (1 + om))", "* (1 - np.exp(-(1 + om) * t)) / (2 + om))"],
    ["below = transit_of_depth(mid, eps, lam) < s", "below = transit_of_depth(mid, eps, lam) > s"],
    ["rho = v * v", "rho = v"],
    ["else v * tail_weight(v, lam, eps)", "else tail_weight(v, lam, eps)"],
    ["basis, slope = np.sin(phase), (k * np.pi / total) * np.cos(phase)", "basis, slope = np.sin(phase), (np.pi / total) * np.cos(phase)"],
    ["(basis * mass * a * a / rho * w)", "(basis * mass * a / rho * w)"],
    ["return np.sort(2 / mu[mu > 1e-12])[::2], total", "return np.sort(1 / mu[mu > 1e-12])[::2], total"],
    ["3 * x**2 * (1 - x)**2 * (1 - 2 * x)", "3 * x**2 * (1 - x)**2 * (1 + 2 * x)"],
    ["6 * x * (1 - x) * (1 - 5 * x + 5 * x * x)", "6 * x * (1 - x) * (1 - 4 * x + 5 * x * x)"],
    ["omega = np.sum(w * depth * v * v * (h_t * g - g_t * h))", "omega = np.sum(w * depth * v * v * (h_t * g + g_t * h))"],
    ["ql = np.sum(w * depth * v * np.exp((1 - lam) * t) * (h_t**2 + g_t**2)) / (1 - eps)", "ql = np.sum(w * depth * v * np.exp((1 - lam) * depth) * (h_t**2 + g_t**2)) / (1 - eps)"],
    ["rate = 0.25 * amplitude**2", "rate = 0.5 * amplitude**2"],
    ["after = np.log((1 - eps) * np.exp(-2 * depth)) + xi_end", "after = np.log((1 - eps) * np.exp(-depth)) + xi_end"],
    ["before = np.log((1 - eps) * (1 - np.exp(-depth)))", "before = np.log((1 - eps) * (1 - np.exp(-2 * depth)))"],
    ["return jensen_entropy(lam, eps) + 0.25 * amplitude**2 * ql", "return jensen_entropy(lam, eps) + 0.5 * amplitude**2 * ql"],
    ["return r_dot**2 + np.sinh(r) ** 2 * phi_dot**2", "return r_dot**2 + r**2 * phi_dot**2"],
    ["(v * v - eps * eps) / 8", "(v * v - eps * eps) / 4"],
    ["return -np.cosh(r) * phi_dot", "return -(np.cosh(r) - 1) * phi_dot"],
    ["return np.array([np.sinh(r) * np.cosh(r) * dphi * vphi,", "return np.array([-np.sinh(r) * np.cosh(r) * dphi * vphi,"],
    ["return np.arctan2(np.sinh(r) * y[1], y[0])", "return np.arctan2(y[1], y[0])"],
    ["for n in range(int(left // head) + 1))", "for n in range(int(left // head)))"],
    ["left = Fraction(budget) - sum(nus)", "left = Fraction(budget) - sum(nus) / 2"],
    ["return 0 if left < 0 else", "return 0 if left <= 0 else"],
    ["return _lattice_count([2 * Fraction(x) for x in nus], Fraction(budget))", "return _lattice_count([Fraction(x) for x in nus], Fraction(budget))"],
    ["if total < parts or (total - parts) % 2:", "if total < parts:"],
    ["return comb((total - parts) // 2 + parts - 1, parts - 1)", "return comb((total - parts) // 2 + parts, parts - 1)"],
    ["for j in range(budget_over_gap + 1))", "for j in range(budget_over_gap))"],
    ["a, b = b, a + b", "a, b = b, 2 * a + b"],
    ["q1 = np.sum(w * depth * v * (h_t**2", "q1 = np.sum(w * depth * v * v * (h_t**2"]
  ],
  "two_cone_bessel": [
    ["np.cos(order * _THETA - xs * np.sin(_THETA))", "np.cos(order * _THETA + xs * np.sin(_THETA))"],
    ["small = x <= 20", "small = x <= 2"],
    ["term *= (mu - (2 * k - 1) ** 2) / (k * 8)", "term *= (mu - (2 * k + 1) ** 2) / (k * 8)"],
    ["signs = np.array([1, 1, -1, -1] * (len(coeff) // 4))", "signs = np.array([1, -1, -1, 1] * (len(coeff) // 4))"],
    ["chi = xl - (order / 2 + 0.25) * np.pi", "chi = xl - (order / 2 - 0.25) * np.pi"],
    ["mp.besseljzero(1, n)", "mp.besseljzero(0, n)"],
    ["return lambda rho: chi(1) - chi(1 - rho)", "return lambda rho: chi(1) + chi(1 - rho)"],
    ["phase = np.exp(-1j * x)", "phase = np.exp(1j * x)"],
    ["phase * (j0 * (1 - 2j * x) - 2 * x * j1)", "phase * (j0 * (1 + 2j * x) - 2 * x * j1)"],
    ["phase * (j0 * (1 - 2j * x) - 2 * x * j1)", "phase * (j0 * (1 - 2j * x) - x * j1)"],
    ["return nu * bessel_j(0, nu) ** 2", "return bessel_j(0, nu) ** 2"],
    ["np.sum(weights * (a * db - da * b), axis=-1)", "np.sum(weights * (a * db + da * b), axis=-1)"],
    ["pair_beta = -np.outer(end.conj(), end)", "pair_beta = np.outer(end.conj(), end)"],
    ["+ 2 * (out_back * w) @ db.T", "+ (out_back * w) @ db.T"],
    ["pair_alpha = -np.outer(end, end)", "pair_alpha = -np.outer(end.conj(), end)"],
    ["out_back = back.conj()", "out_back = back"],
    ["return -1j * pair_alpha / scale, 1j * pair_beta / scale", "return -1j * pair_alpha / scale, -1j * pair_beta / scale"],
    ["return -1j * pair_alpha / scale, 1j * pair_beta / scale", "return 1j * pair_alpha / scale, 1j * pair_beta / scale"],
    ["return 2j * np.sqrt(np.outer(nu, nu)) * beta - 1", "return 2j * np.sqrt(np.outer(nu, nu)) * beta + 1"],
    ["level = np.sum(1.0 / n[inside])", "level = np.sum(1.0 / n[inside]) + 1.0 / start"],
    ["h = basis @ (8 * np.pi * (dphi * t * w) @ dphi.T) @ basis.T", "h = basis @ (4 * np.pi * (dphi * t * w) @ dphi.T) @ basis.T"],
    ["charge = end - phi @ w", "charge = end - 2 * phi @ w"],
    ["om = (phi * t * w) @ dphi.T", "om = (phi * w) @ dphi.T"],
    ["out[inside] = np.exp(-1 / (1 - z[inside] ** 2)) / mass", "out[inside] = np.exp(-1 / (1 - z[inside] ** 2))"],
    ["np.sum(w * values * r ** (-j))", "np.sum(w * values * r ** j)"],
    ["return theta[where] - r * tail[where]", "return theta[where] + r * tail[where]"],
    ["tail = np.append(np.cumsum((weights / (nodes - u))", "tail = np.append(np.cumsum((weights / nodes)"],
    ["np.exp(-1j * t) * (1 + 1j * t) - 1)", "np.exp(-1j * t) * (1 - 1j * t) - 1)"],
    ["rad = self.wr * self.r ** -3 *", "rad = self.wr * self.r ** -2 *"],
    ["return 2 * outer / np.sqrt(omega * omega2)", "return outer / np.sqrt(omega * omega2)"],
    ["return -2 * l1 * np.sqrt(omega * omega2) / (omega + omega2) ** 2", "return -2 * l1 * np.sqrt(omega * omega2) / (omega + omega2) ** 3"],
    ["tail = np.linalg.solve(rows[1:].T, -rows[0])", "tail = np.linalg.solve(rows[1:].T, rows[0])"],
    ["(0.5 * (right - left) * w).ravel()", "((right - left) * w).ravel()"],
    ["stop = int(np.floor(start ** 1.5))", "stop = int(np.floor(start ** 1.4))"],
    ["series = t * t / 2 -", "series = -t * t / 2 -"]
  ],
  "geometric_clock_and_modular": [
    ["h = sp.expand(a + b * u * (1 - u) + c * (2 * u - 1))", "h = sp.expand(a + b * u * (1 - u) + c * (2 * u + 1))"],
    ["phi1 = sp.expand(sp.integrate((u - w) * w * hw, (w, 0, u)))", "phi1 = sp.expand(sp.integrate((u - w) * hw, (w, 0, u)))"],
    ["psi2 = sp.expand(sp.integrate((u - w) * hw * psi1.subs(u, w), (w, 1, u)))", "psi2 = sp.expand(sp.integrate((u - w) * hw * psi1.subs(u, w), (w, 0, u)))"],
    ["f1 = sp.diff(u * b1, u) - 2 * u * b1 / (u - 1)", "f1 = sp.diff(u * b1, u) - u * b1 / (u - 1)"],
    ["- u**2 * (sp.diff(g2, u) - g1 * sp.diff(g1, u)))", "- u**2 * (sp.diff(g2, u) + g1 * sp.diff(g1, u)))"],
    ["for sign, share in ((1, (1 + C2) / 2), (-1, (1 - C2) / 2)):", "for sign, share in ((1, (1 + C2) / 2), (-1, (1 + C2) / 2)):"],
    ["[1, 0, sp.Rational(1, 2)][k]", "[1, 0, sp.Rational(1, 4)][k]"],
    ["-(k0pp * d1**2 / 2 + sp.diff(k1, u) * d1 + k2)", "-(k0pp * d1**2 + sp.diff(k1, u) * d1 + k2)"],
    ["g = sp.cancel(phi2 - phi1**2 / (2 * u))", "g = sp.cancel(phi2 - phi1**2 / u)"],
    ["z2 = e * d2 + e * g_t - g.subs(u, e * t)", "z2 = e * d2 + e * g_t + g.subs(u, e * t)"],
    ["area = _average_c2(2 * t * f2_edge + d1**2)", "area = _average_c2(2 * t * f2_edge)"],
    ["+ (1 - e) * t * t * g_slope)", "+ t * t * g_slope)"],
    ["sp.integrate(sp.cancel(radius / t), (t, 0, 1))", "sp.integrate(sp.cancel(radius / t**2), (t, 0, 1))"],
    ["rows.append([rows[1][0], rows[1][1], -rows[1][2]])", "rows.append([rows[1][0], rows[1][1], rows[1][2]])"],
    ["rows.append([2 * q['a'][idx]", "rows.append([q['a'][idx]"],
    ["y[k + 2] = sign * conv / ((k + 2) * (k + 1))", "y[k + 2] = sign * conv / ((k + 2) * (k + 2))"],
    ["[a - c, b + 2 * c, -b]", "[a + c, b + 2 * c, -b]"],
    ["[a + c, 2 * c - b, -b]", "[a + c, 2 * c + b, -b]"],
    ["return f, (dp * bm + bp * dm) / (2 * f)", "return f, (dp * bm + bp * dm) / f"],
    ["norm = np.sum(weight * f_edge * np.sqrt(2) * tt)", "norm = np.sum(weight * f_edge * tt)"],
    ["return f - eps * f_edge, df", "return f - eps * eps * f_edge, df"],
    ["weight = wt[:, None] / tt**2 * (np.pi / (2 * angular)) * 4", "weight = wt[:, None] / tt**2 * (np.pi / (2 * angular)) * 2"],
    ["clock = np.sum(weight * f_edge * df_cap * (u_edge - z))", "clock = np.sum(weight * f_edge * df_cap * u_edge)"],
    ["target = diamond_readings(base, eps) + np.array([shift, 0.0, 0.0])", "target = diamond_readings(base, eps) + np.array([0.0, shift, 0.0])"],
    ["(p[i, m] * p[j, n] + p[i, n] * p[j, m] - p[i, j] * p[m, n]) / 2", "(p[i, m] * p[j, n] + p[i, n] * p[j, m] - p[i, j] * p[m, n]) / 3"],
    ["inverse_laplacian = -1 / (4 * sp.pi *", "inverse_laplacian = 1 / (4 * sp.pi *"],
    ["return 4 * sp.pi * kernel / radius", "return 4 * sp.pi * kernel"],
    ["lapse = (radius**2 - sum(g * g for g in grid)) / (2 * radius)", "lapse = (radius**2 - sum(g * g for g in grid)) / radius"],
    ["rhs = -cell * np.sum(z_field**2) / radius", "rhs = -cell * np.sum(z_field**2) / (2 * radius)"],
    ["z_hat = curl(tt) / k2", "z_hat = curl(tt) / k2**2"],
    ["nonlocal_pairing = -cell * np.sum(np.abs(tt) ** 2 / k2) / n**3", "nonlocal_pairing = -cell * np.sum(np.abs(tt) ** 2 / k2**2) / n**3"],
    ["- 0.5 * np.einsum(", "- 0.25 * np.einsum("]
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

suite = Path("audits/27-j05-exact-clock-jensen-minorant-and-two-cone-bessel").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text()
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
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
    with tempfile.TemporaryDirectory(prefix="j05-mutant-") as scratch:
        path = Path(scratch)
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

with tempfile.TemporaryDirectory(prefix="j05-baseline-") as workspace:
    for source in suite.glob("*.py"):
        shutil.copyfile(source, Path(workspace) / source.name)
    baseline = pytest(workspace, ".")
    if baseline.returncode or "skipped" in baseline.stdout:
        raise RuntimeError(baseline.stdout)
    print("Baseline:", baseline.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [(module[0].upper() + f"{i:02}", module, old, new)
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

The baseline passed all 23 tests. All 40 `exact_clock_jensen`, 35 `two_cone_bessel` and 32 `geometric_clock_and_modular` mutants failed by assertion (107/107). No mutant survived, timed out, or failed only by exception. The 107 mutated programs are pairwise distinct (checked by AST).
