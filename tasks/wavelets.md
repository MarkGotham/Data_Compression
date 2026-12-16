## Background

- The term 'wavelet' refers to a brief, wave-like oscillation of amplitude ($y$) against time ($x$).
    - The amplitude begins at $0$, pulses away one or more times, and returns to end at $0$.
- There are many 'families' of wavelets (broadly on the specific number and shape of the constituent pulses).
- A wavelet transform separates a coarse approximation from local detail.
Keeping both allows reconstruction.
Quantising the details can create many zeros,
which a suitable encoder can compress and store efficiently.


## Task

- Type:
    Exploration
- Task:
    Explore
    the 'pywavelets' wavelet library
    using either or both of
    - the [Wavelet browser](https://wavelets.pybytes.com/)
    - a local copy of the library (`pip install PyWavelets` or `conda install pywavelets` and `import pywt`)
- Bonus:
  - Implement (re-create) one or more wavelets from scratch.
  - Demonstrate the properties of a given wavelet (e.g., the integral over the whole wavelet is 0).


## Also on this repository

This exercise is exploratory.
Optionally, you can also demonstrate the two properties above.

For other, related exercises, click below for:
  - [the mathematics of the Haar wavelets](https://github.com/MarkGotham/Data_Compression/blob/main/haar.ipynb)
  - [some aspects of the application of Wavelets to JPEG-2000](https://github.com/MarkGotham/Data_Compression/blob/main/jpeg2000.ipynb)
