## Background

Here we'll take an array into the frequency domain and back.
Keep all the coefficients. How close do you get to the original?

A roundtrip checks reconstruction. To see whether we've saved any space,
we also need to compare sizes. Try `.nbytes` on both arrays.
This measures the data in memory, before any file encoding.

## Task

- Type: Implement roundtrip
- Task:
  - Import or create some synthetic data, like an 8x8 array with a continuous tone pattern.
  - Import the Fourier transform functions with `import scipy.fft as fft`.
    - (Bonus: code it from scratch)
  - Run `fft.fft2`, then `fft.ifft2` on the full result. Round only for display.
  - Compare with the original using `np.allclose` and report the maximum absolute error.
- Reference implementation in the notebook: `test_roundtrip()`


## Also on this repository

The [`jpeg` notebook](https://github.com/MarkGotham/Data_Compression/blob/main/jpeg.ipynb)
runs a similar roundtrip, with the following differences:
- the additional consideration of quantisation,
- the use of DCT,
- additional abstraction (local implementations on the repo).
