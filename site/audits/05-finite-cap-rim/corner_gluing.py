"""Torsion-free surface charge on a graph cut of a vacuum Rosen wave.

The densities below carry 16*pi*G and use orientation (t,r,x,y).
The fixed-t graph r=b(x) lies in the affine metric of (B.1), with F=V=0,
N=1 and positive transverse scales a,c. A dot along s varies the fields.
"""

import sympy as sp


t, r, x, y, s = sp.symbols("t r x y s", real=True)
coordinates = (t, r, x, y)


def wave_scales(radial):
    """A one-parameter wave with unequal optical eigenvalues near r=s=0."""
    a = (2 + 3*s)*sp.cos(radial) + (5 + 7*s)*sp.sin(radial)
    c = (3 + 2*s)*sp.cosh(radial) + (7 + 11*s)*sp.sinh(radial)
    return a, c


def transverse_tidal(a, c):
    """R_{rArB} from the Rosen metric. Its q-trace gives Ric_{rr}."""
    q = sp.diag(a**2, c**2)
    dq = q.diff(r)
    inverse_q = sp.diag(a**-2, c**-2)
    return dq*inverse_q*dq/4 - q.diff(r, 2)/2


def cut_densities(a, c, b, displacement):
    """Pull back Q and delta Q - Q_{delta chi} - i_chi theta to r=b(x)."""
    metric = sp.diag(0, 0, a**2, c**2)
    metric[0, 1] = metric[1, 0] = -1
    inverse = sp.diag(0, 0, a**-2, c**-2)
    inverse[0, 1] = inverse[1, 0] = -1
    area = a*c
    slope = b.diff(x)

    # Torsion-free Eq. (3.50c): Q = -*d(chi_flat), with 16*pi*G absorbed.
    def charge(vector):
        covector = metric*vector
        d_covector = sp.Matrix(
            4, 4, lambda i, j: covector[j].diff(coordinates[i])
            - covector[i].diff(coordinates[j])
        )
        raised = inverse*d_covector*inverse
        # Q(e_x + b_x e_r, e_y) = Q_xy + b_x Q_ry.
        return area * (-raised[0, 1] + slope*raised[0, 2])

    # Eq. (A.6): project div h^{t nu} - grad^t tr(h). For this metric
    # Gamma^t_{mu nu} = (d_r g_{mu nu})/2, since g_{r mu} is constant.
    h = metric.diff(s)
    raised_h = inverse*h*inverse
    divergence_density = sum(
        (area*raised_h[0, j]).diff(coord) for j, coord in enumerate(coordinates)
    )
    connection_term = area*sum(
        metric[i, j].diff(r)*raised_h[i, j] for i in range(4) for j in range(4)
    )/2
    trace = (inverse*h).trace()
    theta_rxy = divergence_density + connection_term + area*trace.diff(r)

    # On the graph only the transverse part chi^r - b_x chi^x contributes.
    normal_speed = displacement[1] - slope*displacement[2]
    q_chi = charge(displacement)
    delta_h = q_chi.diff(s) - charge(displacement.diff(s)) - normal_speed*theta_rxy
    return tuple(density.subs(r, b) for density in (q_chi, delta_h))
