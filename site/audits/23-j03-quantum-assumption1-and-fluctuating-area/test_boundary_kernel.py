import numpy as np
import sympy as sp

from boundary_kernel import cell_pair_extremum, cut_kernel, field_profiles, shear_profiles


def test_cut_rank_gram_identity_and_signed_twist_completion():
    # In transported variables, d/dw has kernel sgn/2 + C.
    # The skew quarter-turn boundary condition fixes a nonzero C.
    j = sp.Matrix([[0, 1], [-1, 0]])
    identity = sp.eye(2)
    c = -(identity - j).inv() * (identity + j) / 2
    assert c == -j / 2
    assert identity / 2 + c == j * (-identity / 2 + c)
    u = sp.Matrix([[1, 3], [-2, 5], [4, 1], [0, -2]])
    weights = sp.diag(1, 3, 4, 9)
    bracket = sp.Matrix(cut_kernel(np.array(u, dtype=object), -sp.S.Half))
    assert bracket == u * c * u.T
    g = u.T * weights * u
    t = sp.symbols("t")
    assert sp.expand((bracket * weights).charpoly(t).as_expr()
                     - t**2 * (t**2 + g.det()/4)) == 0
    assert bracket.rank() == 2
    assert sp.Matrix(cut_kernel(np.array(u), 0)).rank() == 0
    flat = sp.Matrix([[2, -6], [-1, 3], [3, -9]])
    assert sp.Matrix(cut_kernel(np.array(flat), 7)).rank() == 0


def test_projected_field_and_weighted_shear_from_mixed_derivative():
    # Independent mixed derivative of sin(theta(t)-theta(w))/(wt).
    w, t = sp.symbols("w t", positive=True)
    theta = lambda r: r**2 - sp.log(r)/3
    kernel = sp.sin(theta(t) - theta(w)) / (w*t)
    shear = sp.sqrt(w*t) * sp.diff(kernel, w, t)
    radii = np.linspace(0.26, 0.91, 11)
    angle = radii**2 - np.log(radii)/3
    m = 2*radii - 1/(3*radii)
    weight = -1.7
    fields = field_profiles(radii, angle)
    shears = shear_profiles(radii, angle, m)
    for profiles, exact in [(fields, kernel), (shears, shear)]:
        expected = sp.lambdify((w, t), exact, "numpy")(radii[:, None], radii)
        np.testing.assert_allclose(cut_kernel(profiles, weight), weight*expected,
                                   rtol=3e-14, atol=3e-14)
    # Anchor both components as well (the bracket is invariant under rotations).
    np.testing.assert_allclose(fields[0], [np.cos(angle[0]), np.sin(angle[0])]/radii[0])
    derivative = sp.lambdify(w, [sp.sqrt(w)*sp.diff(f/w, w)
                                 for f in [sp.cos(theta(w)), sp.sin(theta(w))]], "numpy")
    np.testing.assert_allclose(shears, np.array(derivative(radii)).T, atol=3e-15)
    # Rank can drop upon differentiating the transported profiles:
    # cos(theta)=w makes the first field column identically 1 and its shear 0.
    phase = np.arccos(radii)
    fields = field_profiles(radii, phase)
    shears = shear_profiles(radii, phase, -1/np.sqrt(1-radii**2))
    assert np.linalg.matrix_rank(cut_kernel(fields, 1), tol=1e-13) == 2
    assert np.linalg.norm(cut_kernel(shears, 1), ord=2) < 5e-14


def test_cell_extrema_attained_by_orthogonal_nonadmissible_packets():
    # In each cell take the singular vectors of the *dense* weighted kernel.
    rng = np.random.default_rng(2303)
    signed = -sp.Rational(7, 5)
    radii = np.sort(rng.uniform(.23, .94, 37))
    columns = field_profiles(radii, 1.7*radii)
    weights = rng.uniform(.01, .09, len(radii))
    total = 0.0
    for indices in np.array_split(np.arange(len(radii)), 5):
        cols = columns[indices]
        wt = weights[indices]
        modes = np.sqrt(wt)[:, None] * cols
        dense = float(signed)*np.sqrt(np.outer(wt, wt))*np.sin(
            1.7*(radii[indices][None, :] - radii[indices][:, None])
        ) / np.outer(radii[indices], radii[indices])
        u, sv, vh = np.linalg.svd(dense)
        a, b = u[:, 0], vh[0]
        assert abs(a @ b) < 2e-14
        assert min(np.linalg.norm(a @ modes), np.linalg.norm(b @ modes)) > 0.01
        extremum = cell_pair_extremum(cols, wt, float(signed))
        assert abs(a @ dense @ b - extremum) < 4e-15
        assert abs(sv[1] - extremum) < 4e-15
        total += extremum
    assert total < cell_pair_extremum(columns, weights, float(signed))
    # Reuse the same boundary-localized pair. Its per-pair value stays fixed.
    first = np.array_split(np.arange(len(radii)), 5)[0]
    local = cell_pair_extremum(columns[first], weights[first], float(signed))
    assert 100*local > total


def test_shrinking_field_and_shear_cells_have_distinct_sharp_rates():
    a, b, speed = 0.27, 0.83, 1.3
    x, weights = np.polynomial.legendre.leggauss(10)
    ncell = 512
    h = (b-a)/ncell
    field_sum = smooth_shear_sum = rough_shear_sum = 0.0
    for start in a + h*np.arange(ncell):
        w = start + h*(1+x)/2
        wt = h*weights/2
        phase = speed*np.log(w)
        field_sum += cell_pair_extremum(field_profiles(w, phase), wt, 1)
        smooth_shear_sum += cell_pair_extremum(shear_profiles(w, phase, speed/w), wt, 1)
        # One positive/negative half period in EACH cell, bounded focusing.
        first_half = start + h*(1+x)/4
        second_half = start + h/2 + h*(1+x)/4
        radii = np.concatenate((first_half, second_half))
        phases = speed*np.concatenate((first_half-start, start+h-second_half))
        m = np.concatenate((speed*np.ones_like(x), -speed*np.ones_like(x)))
        rough_shear_sum += cell_pair_extremum(shear_profiles(radii, phases, m),
                                               np.tile(wt/2, 2), 1)
    # For a smooth row U, sqrt(det G)/h^2 -> |det(U,U')|/sqrt(12).
    field_limit = speed*(a**-2-b**-2)/(2*np.sqrt(12))
    shear_limit = speed*(1+speed**2)*(a**-3-b**-3)/(3*np.sqrt(12))
    assert abs(field_sum/h/field_limit-1) < 3e-5
    assert abs(smooth_shear_sum/h/shear_limit-1) < 4e-5
    assert abs(rough_shear_sum/(speed*(1/a-1/b))-1) < 5e-5
