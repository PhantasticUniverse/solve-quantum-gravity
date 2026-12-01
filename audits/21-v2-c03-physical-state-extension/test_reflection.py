import numpy as np

from reflection import corner_weights, line_amplitudes, reflected_transitions


def _hermitian_shear():
    return np.array([[2, 1+2j, -0.3j], [1-2j, -1, 0.7+1.2j], [0.3j, 0.7-1.2j, 0.2]])


def test_purified_transition_vectors_and_finite_band_reflection_ratio():
    s = np.array([1., 2., 4.])
    center, width = 2.3, 1.4
    f = np.exp(-(s-center)**2/(2*width**2))
    w = corner_weights(s, center, width)
    np.testing.assert_allclose(w**2, np.exp(-s)*f, rtol=3e-15)
    shear = _hermitian_shear()
    nu, left, right = reflected_transitions(s, w, shear)
    cut = np.diag(w).ravel()
    ident = np.eye(len(w))
    direct_right = np.kron(shear, ident) @ cut
    direct_left = -np.kron(ident, shear.T) @ cut
    np.testing.assert_allclose(left.ravel(), direct_left, atol=1e-14)
    np.testing.assert_allclose(right.ravel(), direct_right, atol=1e-14)
    for j,i in ((0,2),(2,0),(1,1)):
        gap = s[j]-s[i]
        assert abs(2*np.pi*nu[j,i]-gap) < 1e-14
        ratio = -np.exp(-gap/2)*np.sqrt(f[j]/f[i])
        assert abs(left[j,i]/right[j,i]-ratio) < 2e-14
        # Off-center transitions acquire a linear term in the Gaussian band ratio.
        band = np.exp(-(s[i]-center)*gap/(2*width**2)-gap**2/(4*width**2))
        assert abs(band-np.sqrt(f[j]/f[i])) < 3e-15
    for eta in (-1.4,0,2.1):
        cross, same = line_amplitudes(eta, nu, left, right)
        boost = np.diag(np.exp(1j*eta*s/(2*np.pi)))
        boosted = np.kron(boost@shear@boost.conj().T,ident) @ cut
        assert abs(cross - np.vdot(direct_left, boosted)) < 2e-14
        assert abs(same - np.vdot(direct_right, boosted)) < 2e-14
        assert abs(cross.imag) < 1e-14 and abs(cross)**2 <= np.vdot(left,left).real*np.vdot(right,right).real+1e-14
        if eta > 0:
            assert same.imag > 0
    # A complex superposition of two permitted left preparations tests
    # sesquilinearity beyond the necessarily real equal-reflection pairing.
    a = 0.4 + 0.7j
    shifted_left = reflected_transitions(s, w, shear+ident)[1]
    second_bra = -np.kron(ident, (shear+ident).T) @ cut
    cross, _ = line_amplitudes(eta, nu, left + a*shifted_left, right)
    expected = np.vdot(direct_left, boosted) + a.conjugate()*np.vdot(second_bra, boosted)
    assert abs(expected.imag) > 0.01 and abs(cross-expected) < 2e-14
    # A shift in diagonal shear changes the zero-frequency line but cancels in G(eta)-G(0).
    shifted = reflected_transitions(s,w,shear+3*ident)
    curve = [line_amplitudes(t,nu,left,right)[0] for t in (0,1)]
    other = [line_amplitudes(t,*shifted)[0] for t in (0,1)]
    assert abs(other[0]-curve[0]) > 1
    assert abs((other[1]-other[0])-(curve[1]-curve[0])) < 2e-14


def test_signed_detailed_balance_lines_and_finite_band_exception():
    # Integer area differences make a discrete Fourier coefficient exact up to roundoff.
    s = np.array([1., 2., 4.])
    shear = _hermitian_shear()
    angles = np.arange(16)*2*np.pi/16
    w = corner_weights(s, 0, None)
    nu,left,right = reflected_transitions(s,w,shear)
    reflected, commutator = [], []
    for angle in angles:
        reflected.append(line_amplitudes(2*np.pi*angle,nu,left,right)[0].real)
        boost = np.diag(np.exp(1j*s*angle))
        boosted = boost @ shear @ boost.conj().T
        commutator.append(np.trace(np.diag(w**2) @ (shear@boosted-boosted@shear)))
    for gap in (-3,-2,-1,1,2,3):
        phase = np.exp(-1j*gap*angles)
        g, c = np.dot(reflected,phase)/len(angles), np.dot(commutator,phase)/len(angles)
        assert g.real < -0.005 and abs(g.imag)+abs(c.imag)<2e-14
        assert abs(2*np.sinh(gap/2)*g+c) < 2e-14
    assert abs(sum(commutator)/len(angles)) < 1e-14
    # f_b exactly offsets e^{-s} between s=1 and s=3. The commutator vanishes at every
    # rapidity, but the unnormalized cross-correlation has a nonzero nonstatic line.
    levels = np.array([1.,3.])
    weights = corner_weights(levels,3.,1.)
    np.testing.assert_allclose(weights, [np.exp(-1.5)]*2, rtol=2e-15)
    transition = np.array([[0,1+2j],[1-2j,0]])
    table = reflected_transitions(levels,weights,transition)
    amplitudes = [line_amplitudes(2*np.pi*t,*table)[0].real for t in angles]
    assert abs(np.dot(amplitudes,np.exp(-2j*angles))/len(angles) + 5*np.exp(-3.)) < 3e-15
    angle = 0.31
    b = np.diag(np.exp(1j*levels*angle))
    moved = b@transition@b.conj().T
    assert np.linalg.norm(transition@moved-moved@transition) > 1
    assert abs(np.trace(np.diag(weights**2)@(transition@moved-moved@transition))) < 1e-15


def test_summable_new_channel_can_coexist_with_running_low_transition():
    """Fixed boost-only cut, fixed bare source, cutoff-dependent low-interaction rotation."""
    from shells import shell_weight

    eta = 2*np.pi**2
    coupling = np.pi/(4*np.log(2))
    levels = np.array([1.,2.])
    low_weights = corner_weights(levels,0,None)
    bare = np.diag([1.,-1.])
    high_shear = np.array([[0,1],[1,0]])

    def response(table):
        return (line_amplitudes(eta,*table)[0]-line_amplitudes(0,*table)[0]).real

    previous = None
    for m in range(1,7):
        n = 2**m
        dressing = np.eye(2)
        for k in range(2,n+1):
            angle = coupling*np.log(k/(k-1))
            rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
            dressing = rotation @ dressing
        low = dressing.T @ bare @ dressing
        assert np.allclose(low@low, np.eye(2), atol=1e-14, rtol=0)
        dynamic = response(reflected_transitions(levels,low_weights,low))
        assert abs(dynamic-4*np.exp(-1.5)*(m%2)) < 1e-14
        high = 0.
        for k in range(1,n+1):
            band = np.array([2.,3.])+2*np.log(k)
            w = corner_weights(band,0,None)
            high += response(reflected_transitions(band,w,high_shear))
        assert abs(high - 4*np.exp(-2.5)*sum(1/k**2 for k in range(1,n+1))) < 1e-14
        if previous is not None:
            old_high, old_total = previous
            assert abs(high-old_high - 4*np.exp(-2.5)*float(shell_weight(n//2,0))) < 1e-14
            assert abs(dynamic+high-old_total) > 0.8
        previous = high, dynamic+high
