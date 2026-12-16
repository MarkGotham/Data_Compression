# coding: utf-8
# Implementations for Data Compression exercises.
# Source: https://github.com/MarkGotham/Data_Compression/tree/main


import numpy as np


def get_m_n(a: np.ndarray) -> tuple:
    """
    Get the m (rows) and n (columns) dimensions of a 1- or 2-D array.
    A 1-D array is treated as a single column, so has shape (m, 1).

    >>> a = np.ones((3, 5))
    >>> get_m_n(a)
    (3, 5)

    >>> get_m_n(np.array([1, 2, 3, 4, 5, 6]))
    (6, 1)
    """

    s = a.shape
    m = s[0]
    if len(s) == 1:
        n = 1
    elif len(s) == 2:
        n = s[1]
    else:
        raise ValueError("Shape length must be 1- or 2-d")

    return m, n


def pad_2x2(a: np.ndarray) -> np.ndarray:
    """
    Pad a 2-D array to double the length and width (4x total)
    with zeros to the right and below.

    Note the double [[]]: the input must be 2-D.

    >>> pad_2x2(np.array([[1, 0]]))
    array([[1, 0, 0, 0],
           [0, 0, 0, 0]])

    >>> pad_2x2(np.array([[1], [0]]))
    array([[1, 0],
           [0, 0],
           [0, 0],
           [0, 0]])

    >>> pad_2x2(np.array([[1, 0], [0, 1]]))
    array([[1, 0, 0, 0],
           [0, 1, 0, 0],
           [0, 0, 0, 0],
           [0, 0, 0, 0]])

    >>> pad_2x2(np.array([1, 0]))
    Traceback (most recent call last):
    ...
    ValueError: Expected a 2-D array (for 1-D data, use e.g. a.reshape(1, -1))

    :param a: Input array
    :return: expanded array
    """
    if a.ndim != 2:
        raise ValueError("Expected a 2-D array (for 1-D data, use e.g. a.reshape(1, -1))")
    m, n = get_m_n(a)  # rows, columns (not Cartesian x, y)
    return np.pad(
        a,
        [(0, m), (0, n)],  # add below and right
        mode='constant',
        constant_values=0
    )


def back_to_half(a: np.ndarray) -> np.ndarray:
    """
    Reduce a 2-D array to half the length and width (1/4 total),
    taking the top and left most block
    (complements `pad_2x2`).
    For odd dimensions, the result is rounded down.

    >>> a = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]])
    >>> back_to_half(a)
    array([[1, 0],
           [0, 1]])

    Test the complementarity of
    `pad_2x2` and `back_to_half`
    with a roundtrip assertion.

    >>> a = np.array([[1, 0], [0, 1]])
    >>> p = pad_2x2(a)
    >>> p
    array([[1, 0, 0, 0],
           [0, 1, 0, 0],
           [0, 0, 0, 0],
           [0, 0, 0, 0]])
    >>> halved = back_to_half(p)
    >>> halved
    array([[1, 0],
           [0, 1]])

    >>> np.array_equal(halved, a)
    True

    :param a: Input (larger) array
    :return: smaller array
    """
    if a.ndim != 2:
        raise ValueError("Expected a 2-D array")
    m, n = get_m_n(a)
    return a[0:m // 2, 0:n // 2]


def array_subtraction(
    a: np.ndarray = np.array([[1, 2], [3, 4]]),
    n: int = 2
) -> np.ndarray:
    """
    >>> array_subtraction()
    array([[-1,  0],
           [ 1,  2]])
    """
    if np.issubdtype(a.dtype, np.unsignedinteger):
        a = a.astype(np.int64)  # allow negative differences for unsigned pixels
    return a - n


def dot_from_scratch(
        a: np.ndarray,
        b: np.ndarray
) -> float:
    """
    Simple demonstration of the dot product from scratch on two vectors (1-D arrays):
    the sum of the element-wise products.
    For 2-D arrays, see `matmul_from_scratch`.

    >>> a = np.array([1, 2, 3, 4])
    >>> b = np.array([5, -6, 7, -8])

    >>> s = dot_from_scratch(a, b)
    >>> int(s)
    -18

    >>> np.allclose(s, np.dot(a, b))
    True

    >>> np.allclose(s, np.matmul(a, b))
    True

    >>> np.allclose(s, a @ b)
    True

    """
    if len(a) != len(b):
        raise ValueError("a and b must have the same length")
    return sum(a[i] * b[i] for i in range(len(a)))


def matmul_from_scratch(
        a: np.ndarray,
        b: np.ndarray
) -> np.ndarray:
    """
    Matrix multiplication from scratch:
    an (m, k) array times
    a (k, n) array gives an
    (m, n) array
    in which entry (i, j) is the dot product of row i of `a` with column j of `b`.

    >>> a = np.array([[1, 2, 3], [4, 5, 6]])
    >>> b = np.array([[7, 8], [9, 10], [11, 12]])
    >>> matmul_from_scratch(a, b).tolist()
    [[58, 64], [139, 154]]

    >>> np.array_equal(matmul_from_scratch(a, b), a @ b)
    True
    """
    a = np.asarray(a)
    b = np.asarray(b)
    if a.ndim != 2 or b.ndim != 2:
        raise ValueError("Both inputs must be 2-D")
    m, k = a.shape
    k_b, n = b.shape
    if k != k_b:
        raise ValueError(f"Shapes {a.shape} and {b.shape} are not aligned")
    out = np.zeros((m, n), dtype=np.result_type(a, b))
    for i in range(m):
        for j in range(n):
            out[i, j] = dot_from_scratch(a[i, :], b[:, j])
    return out


theta = np.array(
    [
        [39.88, 6.56, -2.24, 1.22, -0.37, -1.08, 0.79, 1.13],
        [-102.43, 4.56, 2.26, 1.12, 0.35, -0.63, -1.05, -0.48],
        [37.77, 1.31, 1.77, 0.25, -1.50, -2.21, -0.10, 0.23],
        [-5.67, 2.24, -1.32, -0.81, 1.41, 0.22, -0.13, 0.17],
        [-3.37, -0.74, -1.75, 0.77, -0.62, -2.65, -1.30, 0.76],
        [5.98, -0.13, -0.45, -0.77, 1.99, -0.26, 1.46, 0.00],
        [3.97, 5.52, 2.39, -0.55, -0.051, -0.84, -0.52, -0.13],
        [-3.43, 0.51, -1.07, 0.87, 0.96, 0.09, 0.33, 0.01]
    ]
)


# The standard JPEG luminance quantization table (Annex K; roughly quality 50).
# Compare
# https://github.com/python-pillow/Pillow/blob/6956d0b2853f5c7ec5f6ec4c60725c5a7ee73aeb/src/PIL/JpegPresets.py#L88
quantization_table = np.array(
    [
        [16, 11, 10, 16, 24, 40, 51, 61],
        [12, 12, 14, 19, 26, 58, 60, 55],
        [14, 13, 16, 24, 40, 57, 69, 56],
        [14, 17, 22, 29, 51, 87, 80, 62],
        [18, 22, 37, 56, 68, 109, 103, 77],
        [24, 35, 55, 64, 81, 104, 113, 92],
        [49, 64, 78, 87, 103, 121, 120, 101],
        [72, 92, 95, 98, 112, 100, 103, 99]
    ]
)


L = np.array(
    [
        [2, 1, 0, 0, 0, 0, 0, 0],
        [-9, 0, 0, 0, 0, 0, 0, 0],
        [3, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ]
)


theta_hat = np.array(
    [
        [32, 11, 0, 0, 0, 0, 0, 0],
        [-108, 0, 0, 0, 0, 0, 0, 0],
        [42, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ]
)


def quantize(
        a: np.ndarray,
        q: np.ndarray = quantization_table,
        reconstruct: bool = False,
        use_midtread: bool = True,
) -> np.ndarray:
    """
    Quantize an array (a) using another of the same shape (q).
    Returns a new array: the input is not modified.

    Quantization divides by `q` and then rounds (to the nearest integer using `midtread`).
    Reconstruction multiplies by `q` and does _not_ round
    (the values of the quantized array are integers already, so the product is too).

    The example `theta` is quantized to `L` (here with -102.43 / 12 = -8.54 -> -9),
    and `L` is reconstructed to `theta_hat`.

    >>> this_L = quantize(theta, quantization_table)
    >>> np.array_equal(this_L, L)
    True

    >>> float(this_L[1, 0])
    -9.0

    >>> float(theta[1, 0])  # the input is unchanged
    -102.43

    >>> this_theta_hat = quantize(this_L, quantization_table, reconstruct=True)
    >>> np.array_equal(this_theta_hat, theta_hat)
    True

    >>> float(this_theta_hat[1, 0])
    -108.0

    :param a: input np.array.
    :param q: the quantization_table
    :param reconstruct: If `False` (default), perform quantization (divide, then round);
        if `True` reverse the process (multiply).
    :param use_midtread: if `True` (default), round the result of quantization with `midtread()`.
        Set to `False` to see the un-rounded values. No effect when reconstructing.
    :return: a new array.
    """
    a = np.asarray(a, dtype=float)
    q = np.asarray(q)

    if a.shape != q.shape:
        raise ValueError(f"Shapes of a {a.shape} and q {q.shape} must match")

    if reconstruct:
        return a * q

    x = a / q
    return midtread(x) if use_midtread else x


def midtread(x):
    """
    Midtread rounding provides the _nearest_ integer (with halves going up):
    add 0.5 and then take the floor.
    Works for single values and arrays alike (returns floats).

    >>> float(midtread(0.6))
    1.0

    This is _not_ the same as `int(x + 0.5)`, which truncates towards zero
    and so gets negative numbers wrong:

    >>> float(midtread(-8.536))
    -9.0

    >>> int(-8.536 + 0.5)
    -8

    Check against array input around the halfway points:

    >>> midtread(np.array([-1.5, -0.4, 0.4, 0.5, 1.5])).tolist()
    [-1.0, 0.0, 0.0, 1.0, 2.0]

    Compare also numpy's `round`, which sends halves to the nearest _even_ number ...

    >>> np.round(np.array([0.5, 1.5, 2.5])).tolist()
    [0.0, 2.0, 2.0]

    ... and `floor()` and `int()`, which don't round at all.

    >>> int(0.6)
    0

    >>> float(np.floor(0.6))
    0.0
    """

    return np.floor(np.asarray(x, dtype=float) + 0.5)


def max_diff_val_and_location(
        a: np.ndarray,
        b: np.ndarray,
        decimals: int = 2,
) -> tuple:
    """
    Returns the value and position of the largest divergence between
    equivalent entries of the two input arrays (a and b).
    The value is rounded to `decimals` places.
    Raises an error if the two input arrays (a and b) are not of the same shape.
    If the arrays are identical, the location is `None`.

    Inputs are converted to float first, so (for example) `uint8` image arrays
    don't wrap around when subtracting.

    >>> test_1 = np.array([[0, 1], [2, 3]])
    >>> test_2 = np.array([[0, 1], [2, 4]])
    >>> max_diff_val_and_location(test_1, test_2)
    (1.0, (1, 1))

    >>> max_diff_val_and_location(test_1, test_1)
    (0.0, None)
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"Shapes must match: {a.shape} vs {b.shape}")

    diff = np.abs(a - b)
    max_diff = float(diff.max())
    if max_diff == 0:
        return 0.0, None

    location = tuple(int(i) for i in np.unravel_index(diff.argmax(), diff.shape))
    return round(max_diff, decimals), location


# ------------------------------------------------------------------------

if __name__ == "__main__":
    import doctest
    doctest.testmod()
