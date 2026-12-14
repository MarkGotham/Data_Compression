# coding: utf-8
# Implementations for Data Compression exercises.
# Source: https://github.com/MarkGotham/Data_Compression/tree/main


import numpy as np
from typing import Union


# -------------------------------------------------------------------------------------------------

# RCT, ICT

def dc_shift(
        rgb: Union[list, tuple],
        shift: int = 128
) -> list:
    """
    Return the three colour components
    of a pixel (after DC shifting from, e.g., rgb)

    :param rgb: the three colour component tuple (e.g., RGB).
    :param shift: subtract 2^(k-1) for unsigned k-bit samples (128 for 8 bits).
    """
    return [int(x) - shift for x in rgb]


def rct(rgb: Union[list, tuple]) -> tuple:
    """
    Implements the RCT (reversible component transform).

    >>> rct((127, 128, 128))
    (-1, 0, -1)

    :param rgb: an RGB tuple.
    :return:
    """
    i_0, i_1, i_2 = dc_shift(rgb)

    y_0 = (i_0 + 2 * i_1 + i_2) // 4
    y_1 = i_2 - i_1
    y_2 = i_0 - i_1
    return y_0, y_1, y_2


def ict(rgb: Union[list, tuple]) -> tuple:
    """
    Implements the ICT (irreversible component transform)
    :param rgb: an RGB tuple.
    :return:
    """
    i_0, i_1, i_2 = dc_shift(rgb)
    y_0 = (0.299 * i_0) + (0.587 * i_1) + (0.114 * i_2)
    y_1 = (-0.16875 * i_0) - (0.33126 * i_1) + (0.5 * i_2)
    y_2 = (0.5 * i_0) - (0.41869 * i_1) - (0.08131 * i_2)
    return y_0, y_1, y_2


# ------------------------------------------------------------------------

# Wavelet filter coefficients used by JPEG 2000 for CDF 9/7.

constants_dict = {
    "alpha": -1.586134342,
    "beta": -0.052980118,
    "gamma": 0.882911075,
    "delta": 0.443506852,
    "K": 1.230174105
}


# ------------------------------------------------------------------------

def cdf_9_7(
        a: np.array,
        m_n: Union[tuple, None] = None,
        alpha: float = constants_dict["alpha"],
        beta: float = constants_dict["beta"],
        gamma: float = constants_dict["gamma"],
        delta: float = constants_dict["delta"],
        K: float = constants_dict["K"]
) -> np.array:
    """
    Cohen-Daubechies-Feauveau (CDF) 9/7 wavelet transform.

    :param a: a 2D, even-sized square numpy array. Transform performed on all columns.
    :param m_n: A tuple with the m and n dimensions. Optional (otherwise use .shape).
    :param alpha: a coefficient.
    :param beta: a coefficient.
    :param gamma: a coefficient.
    :param delta: a coefficient.
    :param K: a scaling coefficient.

    :returns: a new float array, one row per input column. Lowpass on the left, highpass on the right.

    >>> a = np.array(range(64)).reshape(8, 8)
    >>> coeffs = cdf_9_7(a)
    >>> np.allclose(i_cdf_9_7(coeffs), a)
    True
    """

    if m_n:
        m, n = m_n
    else:
        m, n = a.shape

    a = np.array(a, dtype=float, copy=True)
    for col in range(n):

        # Step 1
        for row in range(1, m - 1, 2):
            a[row][col] += alpha * (a[row - 1][col] + a[row + 1][col])
        a[m - 1][col] += 2 * alpha * a[m - 2][col]

        # Step 2
        for row in range(2, m, 2):
            a[row][col] += beta * (a[row - 1][col] + a[row + 1][col])
        a[0][col] += 2 * beta * a[1][col]

        # Step 3
        for row in range(1, m - 1, 2):
            a[row][col] += gamma * (a[row - 1][col] + a[row + 1][col])
        a[m - 1][col] += 2 * gamma * a[m - 2][col]

        # Step 4
        for row in range(2, m, 2):
            a[row][col] += delta * (a[row - 1][col] + a[row + 1][col])
        a[0][col] += 2 * delta * a[1][col]

    # Steps 5-6: scale, group lowpass before highpass, and transpose.
    return np.hstack((a[::2].T / K, a[1::2].T * K))


def i_cdf_9_7(
        a: np.array,
        m_n: Union[tuple, None] = None,
        alpha: float = - constants_dict["alpha"],
        beta: float = - constants_dict["beta"],
        gamma: float = - constants_dict["gamma"],
        delta: float = - constants_dict["delta"],
        K: float = constants_dict["K"]
) -> np.array:
    """
    Inverse CDF 9/7 function.
    See notes at `cdf_9_7()` and note the inverse coefficient values (e.g., `- alpha`).
    """

    if m_n:
        m, n = m_n
    else:
        n, m = a.shape

    # Undo the transpose and scaling, interleaving even and odd samples.
    samples = np.empty((m, n), dtype=float)
    samples[::2] = a[:, :m // 2].T * K
    samples[1::2] = a[:, m // 2:].T / K
    a = samples

    for col in range(n):

        for row in range(2, m, 2):
            a[row][col] += delta * (a[row - 1][col] + a[row + 1][col])
        a[0][col] += 2 * delta * a[1][col]

        for row in range(1, m - 1, 2):
            a[row][col] += gamma * (a[row - 1][col] + a[row + 1][col])
        a[m - 1][col] += 2 * gamma * a[m - 2][col]

        for row in range(2, m, 2):
            a[row][col] += beta * (a[row - 1][col] + a[row + 1][col])
        a[0][col] += 2 * beta * a[1][col]

        for row in range(1, m - 1, 2):
            a[row][col] += alpha * (a[row - 1][col] + a[row + 1][col])
        a[m - 1][col] += 2 * alpha * a[m - 2][col]

    return a


# ------------------------------------------------------------------------

if __name__ == "__main__":
    import doctest
    doctest.testmod()
