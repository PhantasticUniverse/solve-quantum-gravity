"""Part II.2: scale separation of the H^2 holonomy dephasing (Audit 16 macroscopic vs Mogni short-distance)."""

import math

import numpy as np
import sympy as sp

from h2_transport import (
    SineCurve,
    audit16_loop,
    dephasing_defect,
    ensemble_cells,
    ensemble_scale_separation,
    integral,
    vacuum_ensemble,
)


def test_scale_separation_inequality_symbolic_and_exact_rate():
    """Theorem II.2.  (theta')^2 = e^{2 z1} (zdot2)^2 = g(zdot, zdot) - (zdot1)^2 <= g(zdot, zdot); 1 - cos x <= x^2/2;
    Cauchy-Schwarz on each cell gives D_M = sum_k (1 - cos dtheta(I_k)) <= (1/2) sum_k (int_{I_k} w m^2) log(r_k/l_k)
    <= (delta/(2a)) int_a^b w m^2 = (2 delta / a) Xi2[a, b], which is at most the prompt form
    (delta/(2 a^2)) int_a^b w^2 g(zdot, zdot) because w g - a m^2 = (w - a) m^2 + w (zdot1)^2 >= 0.  The O(1/M) rate is
    exact: M D_M -> ((b - a)/2) int_a^b m^2 (checked to 1e-4 on the 8.93-rad loop over Audit 16's [0.45, 0.70]).  The
    prompt form is checked against an independent quadrature, and on a z1 = 0 curve it is within b/a of the Xi2 form
    (ratio 1.011 on [0.45, 0.46]): the comparison step is nearly saturated on short intervals."""
    v = sp.symbols("v", positive=True)
    z1, z2 = sp.Function("z1")(v), sp.Function("z2")(v)
    theta_p = -sp.exp(z1) * z2.diff(v)
    gzz = z1.diff(v) ** 2 + sp.exp(2 * z1) * z2.diff(v) ** 2
    assert sp.simplify(gzz - theta_p**2 - z1.diff(v) ** 2) == 0
    x = sp.symbols("x", real=True)
    gap = x**2 / 2 - (1 - sp.cos(x))
    assert gap.subs(x, 0) == 0 and sp.diff(gap, x).subs(x, 0) == 0
    assert sp.simplify(sp.diff(gap, x, 2) - (1 - sp.cos(x))) == 0  # convex, minimum 0 at x = 0
    w, a, m, zd1 = sp.symbols("w a m zd1", positive=True)
    assert sp.expand(w * (m**2 + zd1**2) - a * m**2 - ((w - a) * m**2 + w * zd1**2)) == 0
    l, r = sp.symbols("l r", positive=True)
    assert sp.simplify(sp.diff((r - l) / l - sp.log(r / l), r) - (1 / l - 1 / r)) == 0  # log(r/l) <= (r - l)/l
    c = audit16_loop(1.0)
    for lo, hi in ((0.45, 0.70), (0.1, 1.0)):
        limit = 0.5 * (hi - lo) * integral(lambda t: c.shear2(t) ** 2, lo, hi, 256)
        prev = None
        for cells in (4, 16, 64, 256, 1024):
            rr = dephasing_defect(c, lo, hi, cells)
            assert rr["defect"] <= 0.5 * rr["sum_sq"] <= rr["cs_bound"] * (1 + 1e-12)
            assert rr["cs_bound"] <= rr["bound"] <= rr["prompt_bound"]
            assert math.isclose(rr["bound"], 2 * (hi - lo) / cells / lo * rr["xi2"], rel_tol=1e-12)
            if prev is not None and cells >= 256:  # asymptotic 1/M regime: x4 cells -> /4 defect
                assert rr["defect"] < prev / 3.5
            prev = rr["defect"]
        assert math.isclose(cells * rr["defect"], limit, rel_tol=1e-4 if lo == 0.45 else 3e-3)
        assert math.isclose(rr["cs_bound"], rr["defect"], rel_tol=2e-3)  # the Cauchy-Schwarz step is asymptotically sharp
    # the prompt (eps-) form, directly, and its near-saturation when z1 == 0 (then w g = w m^2, so the only loss in
    # (delta/(2a)) int w m^2 <= (delta/(2a^2)) int w^2 g is w/a <= b/a on [a, b])
    flat = SineCurve(np.zeros(8), np.array([0.2, -0.6, 0.15, 0, 0, 0, 0, 0]))
    xg, wg = np.polynomial.legendre.leggauss(200)
    for curve, lo, hi in ((c, 0.45, 0.70), (flat, 0.45, 0.70), (flat, 0.45, 0.46), (flat, 0.2, 0.21)):
        t = lo + (hi - lo) * (xg + 1) / 2  # one global 200-node rule, independent of the module's composite panels
        w2g = float(np.sum((hi - lo) / 2 * wg * t**2 * curve.speed2(t)))
        for cells in (4, 64):
            rr = dephasing_defect(curve, lo, hi, cells)
            assert math.isclose(rr["prompt_bound"], (hi - lo) / cells * w2g / (2 * lo**2), rel_tol=1e-10)
            assert rr["bound"] <= rr["prompt_bound"]
            if curve is flat:
                assert rr["prompt_bound"] <= (hi / lo) * rr["bound"]
                if hi - lo < 0.02:
                    assert rr["prompt_bound"] / rr["bound"] < 1 + (hi - lo) / lo


def test_large_holonomy_loop_and_bounded_focusing_ensemble():
    """On Audit 16's amplitude-1 loop the macroscopic rotation over [0.45, 0.70] is 8.94 rad (cos = -0.88) while the
    fine-cell defect falls as 50.8/M.  A bounded-focusing ensemble (64 loop amplitudes in [1, 1.5], Xi2[0.45, 0.70]
    <= 606) has unwrapped macroscopic rotations 8.94..28.54 rad (increasing in amplitude; cross-checked against the
    single-loop holonomy) and <cos dtheta_macro> = -0.07, within the Cauchy-Schwarz ceiling 2 sqrt(log(b/a) Xi2) (ratio
    0.87-0.93), yet every member obeys the uniform bound D_M <= (2 delta / a) max Xi2 -> 0, and the ensemble-mean defect
    scales exactly as 1/M."""
    c = audit16_loop(1.0)
    rr = dephasing_defect(c, 0.45, 0.70, 1024)
    assert math.isclose(rr["macro"], 8.9369, abs_tol=1e-3) and math.cos(rr["macro"]) < -0.88
    assert 1024 * rr["defect"] < 51 and rr["defect"] < 0.05
    amps = np.linspace(1.0, 1.5, 64)
    c1 = np.zeros((8, 64))
    c2 = np.zeros((8, 64))
    c1[:3] = np.outer([0.45, 0.25, -0.1], amps)
    c2[:3] = np.outer([0.2, -0.6, 0.15], amps)
    means = {}
    for cells in (1, 512, 4096):
        e = ensemble_scale_separation(c1, c2, 0.45, 0.70, cells)
        assert abs(e["mean_cos_macro"]) < 0.1
        xi_max = float(np.max(e["xi2"]))
        assert 600 < xi_max < 610
        uniform = 2 * (0.25 / cells) / 0.45 * xi_max
        assert np.all(e["defect"] <= e["bound"] * (1 + 1e-12)) and float(np.max(e["bound"])) <= uniform * (1 + 1e-12)
        means[cells] = float(np.mean(e["defect"]))
    e1 = ensemble_scale_separation(c1, c2, 0.45, 0.70, 1)
    assert math.isclose(float(np.max(e1["xi2"])), float(np.max(ensemble_scale_separation(c1, c2, 0.45, 0.70, 7)["xi2"])),
                        rel_tol=1e-12)  # Xi2 does not depend on the cell partition
    assert means[1] > 0.9 and math.isclose(512 * means[512], 4096 * means[4096], rel_tol=0.01)
    assert means[4096] < 0.06
    # the unwrapped macroscopic holonomies themselves (not reduced mod 2 pi): 8.94 -> 28.54 rad, increasing in amplitude
    macro = ensemble_cells(c1, c2, 0.45, 0.70, 1)[0][0]
    assert np.all(np.diff(macro) > 0)
    assert math.isclose(macro[0], 8.9369, abs_tol=1e-3) and math.isclose(macro[-1], 28.540, abs_tol=1e-3)
    for amp, val in ((1.0, macro[0]), (1.5, macro[-1])):  # independent path: cumulative holonomy of the single loop
        assert math.isclose(val, dephasing_defect(audit16_loop(amp), 0.45, 0.70, 4)["macro"], rel_tol=1e-10)
    assert np.allclose(ensemble_cells(c1, c2, 0.45, 0.70, 7)[0].sum(axis=0), macro, rtol=1e-12)
    assert math.isclose(float(np.mean(np.cos(macro))), e1["mean_cos_macro"], rel_tol=1e-12)
    assert np.allclose(e1["defect"], 1 - np.cos(macro), atol=1e-14)
    # macroscopic holonomy is only bounded by focusing: |dTheta(a, b)| <= 2 sqrt(log(b/a) Xi2[a, b]) (Cauchy-Schwarz)
    ratio = np.abs(macro) / (2 * np.sqrt(math.log(0.70 / 0.45) * e1["xi2"]))
    assert np.all(ratio < 1) and ratio.max() > 0.9


def test_audit16_vacuum_dephasing_reconciled_by_divergent_focusing():
    """Re-implementing Audit 16's L2 vacuum (seed 16, 1500 samples, kappa = s/(20 pi)) reproduces <cos dtheta> on
    [0.45, 0.70] = 0.47, 0.36, 0.23, 0.12 (M = 8..64, s = 100; rms 5.27 at M = 64) and > 0.85 at s = 1000.  The same
    samples have mean Xi2[0.45, 0.70] growing > 3.5x per doubling of M (UV focusing, Mogni Sec. 3): the macroscopic
    dephasing lives outside the bounded-focusing class.  Sample by sample D_M <= (2 delta / a) Xi2 holds, so the
    fine-cell defect falls with the cell count at fixed M but grows with M at a fixed cell count: a limit-order split
    between Audit 16's fixed-separation dephasing and Mogni's shrinking-packet non-cancellation."""
    audit16 = {8: 0.47, 16: 0.36, 32: 0.23, 64: 0.12}
    xi_means, at256 = [], []
    for modes, target in audit16.items():
        C1, C2 = vacuum_ensemble(modes, 100.0)
        for cells in (1, 16, 256, 4096):
            e = ensemble_scale_separation(C1, C2, 0.45, 0.70, cells)
            assert np.all(e["defect"] <= e["bound"] * (1 + 1e-12))
            if cells == 1:
                assert abs(e["mean_cos_macro"] - target) < 0.005
                xi_means.append(float(np.mean(e["xi2"])))
                if modes == 64:
                    assert math.isclose(e["rms_macro"], 5.27, rel_tol=0.01)
            if cells == 256:
                at256.append(float(np.mean(e["defect"])))
            if modes == 64 and cells == 4096:
                assert float(np.mean(e["defect"])) < 0.25 < at256[-1] / 10
    assert all(b > 3.5 * a for a, b in zip(xi_means, xi_means[1:]))
    assert all(b > 3.5 * a for a, b in zip(at256, at256[1:]))
    for modes in (8, 64):
        C1, C2 = vacuum_ensemble(modes, 1000.0)
        assert ensemble_scale_separation(C1, C2, 0.45, 0.70, 1)["mean_cos_macro"] > 0.85
