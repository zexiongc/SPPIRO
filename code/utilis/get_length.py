def get_length(xs):
    """
    Evaluate the polynomial at x or sequence of x values.

    Parameters
    ----------
    xs : float or list/tuple of float
        Input value(s) at which to compute the length.

    Returns
    -------
    float or list of float
        The computed length(s).
    """
    # polynomial coefficients
    def _eval(x):
        return (1.327e-10*x**5
                - 7.894e-08*x**4
                + 1.314e-05*x**3
                - 0.001259*x**2
                - 0.1502*x
                + 80.92)

    # handle list-like inputs
    if isinstance(xs, (list, tuple)):
        return [_eval(x) for x in xs]
    # single numeric input
    return _eval(xs)
