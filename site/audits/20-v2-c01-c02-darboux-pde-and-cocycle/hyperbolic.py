"""The fibre metric (4.15c) on the conformal-metric coordinates z = (z¹, z²), v2 p. 31.

g = diag(1, e^{2z¹}) is the hyperbolic plane: with x = z², y = e^{-z¹} it is (dx² + dy²)/y².
Geodesics are computed in the hyperboloid model, so they are exact for any separation.
"""

import numpy as np


def metric(z1):
    """g_{αβ}(z) as an array of shape (..., 2, 2)."""
    e = np.exp(2 * np.asarray(z1, dtype=float))
    out = np.zeros(e.shape + (2, 2))
    out[..., 0, 0] = 1.0
    out[..., 1, 1] = e
    return out


def inner(z1, x, y):
    """g(x, y) at base point with first coordinate z1; x, y have shape (..., 2)."""
    return x[..., 0] * y[..., 0] + np.exp(2 * z1) * x[..., 1] * y[..., 1]


def lower(z1, x):
    """The covector g_{αβ} x^β."""
    return np.stack([x[..., 0], np.exp(2 * z1) * x[..., 1]], axis=-1)


def raise_index(z1, p):
    """The vector g^{αβ} p_β."""
    return np.stack([p[..., 0], np.exp(-2 * z1) * p[..., 1]], axis=-1)


def gamma(z1, x, y):
    """Γ^α_{βγ} x^β y^γ. Nonzero symbols: Γ¹₂₂ = -e^{2z¹}, Γ²₁₂ = Γ²₂₁ = 1."""
    e = np.exp(2 * z1)
    return np.stack([-e * x[..., 1] * y[..., 1], x[..., 0] * y[..., 1] + x[..., 1] * y[..., 0]], axis=-1)


def to_hyperboloid(z):
    """Embed z in the upper sheet of -X0² + X1² + X2² = -1."""
    x, y = z[..., 1], np.exp(-z[..., 0])
    s = x * x + y * y
    return np.stack([(s + 1) / (2 * y), x / y, (s - 1) / (2 * y)], axis=-1)


def from_hyperboloid(X):
    y = 1.0 / (X[..., 0] - X[..., 2])
    return np.stack([-np.log(y), X[..., 1] * y], axis=-1)


def minkowski(X, Y):
    return -X[..., 0] * Y[..., 0] + X[..., 1] * Y[..., 1] + X[..., 2] * Y[..., 2]


def distance(za, zb):
    c = -minkowski(to_hyperboloid(za), to_hyperboloid(zb))
    return np.arccosh(np.maximum(c, 1.0))


def geodesic(za, zb, t):
    """The point at fraction t along the unique geodesic from za to zb (Cartan–Hadamard)."""
    Xa, Xb = to_hyperboloid(za), to_hyperboloid(zb)
    d = np.arccosh(np.maximum(-minkowski(Xa, Xb), 1.0))
    t = np.asarray(t, dtype=float)
    small = d < 1e-8
    ds = np.where(small, 1.0, d)
    ca = np.where(small, 1.0 - t, np.sinh((1.0 - t) * ds) / np.sinh(ds))
    cb = np.where(small, t, np.sinh(t * ds) / np.sinh(ds))
    return from_hyperboloid(ca[..., None] * Xa + cb[..., None] * Xb)
