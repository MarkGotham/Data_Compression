## Background

A sine wave concentrates its power near one frequency.
White noise spreads its power across the frequency range.

## Spectral Flatness

How evenly is that power spread? Equal positive powers give a flatness of 1.
A finite sample of white noise usually gives less than 1, and a sine wave
typically gives a much lower value. How much we can compress the signal
also depends on the encoder.

Take the squared magnitude of the full FFT, `x = np.abs(np.fft.fft(a))**2`.
Divide the geometric mean of these $N$ powers by their arithmetic mean.

More formally, flatness is given by
$$
\text{SFM} = \frac{\exp\left(\frac{1}{N}\sum_{n=0}^{N-1}\ln x(n)\right)}{\frac{1}{N}\sum_{n=0}^{N-1}x(n)}
$$


Check for zeros before taking logarithms. If some but not all powers are zero,
flatness is 0. For silence the ratio is undefined, so we return `np.nan`.

## Task

- Type: Implement
- Task: Implement the spectral flatness.
- Bonus: Use your function to compare a periodic signal, a noisy signal and the combination of the two.
  - E.g., try a 220 Hz sine wave and white noise (created using random values).
  - For sample times $t_n=n/f_s$, use $x_n=\sin(2\pi\cdot220\,t_n)$.
- Reference implementation:
  - `audio.spectral_flatness()`
