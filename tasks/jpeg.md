## Background

The JPEG compression routine includes the following steps:
1. split images of any size into 8x8 blocks
(padding the edges as necessary to make them multiples of 8),
2. subtract 128 from each value,
(centring the 0–255 range on 0),
3. apply DCT to each block (see 'DCT' below),
4. 'quantise' using the 'uniform midtread quantisation' (see 'Quantisation' below)
5. encode the result without further loss:
the DC coefficient (position (0, 0)) is the difference from the previous block's DC value,
and the AC coefficients in [zigzag](https://github.com/MarkGotham/Data_Compression/blob/main/zigzag.ipynb) order,
run-length coded,
with both then Huffman coded.

Colour JPEG often starts by converting RGB to luma and chroma channels
(see [`luma`](https://github.com/MarkGotham/Data_Compression/blob/main/luma.ipynb)
and [`colour_space`](https://github.com/MarkGotham/Data_Compression/blob/main/colour_space.ipynb))
and usually subsamples the chroma.
Here we work on a single channel.

The DCT changes how we represent the block. **Quantisation (step 4)**
loses precision and often creates many zeros. The zigzag scan changes
only the order. Run-length and Huffman coding can then save bits
without further loss. Chroma subsampling, if used, also loses detail.


### DCT

The discrete cosine transform (DCT) is a close relative of the discrete Fourier transform (DFT) that uses only cosines,
and so works with real numbers throughout.
So, we're still in the business of expressing a complex signal in terms of periodic components,
here a sum of cosine functions.

It behaves like a DFT of the block mirrored about its edges,
so there is no artificial jump where the block ends.
As a result, for smooth image content,
most of the energy lands in a few low-frequency coefficients (top left)
and the rest are close to 0, which is what quantisation exploits.

For a 2-D block, apply the 1-D DCT along the rows and then along the columns.
(Step 2 changes only the DC coefficient, by -1024 for an 8x8 block, so it is easy to leave out when experimenting.)


### Quantisation

In this context, 'Quantisation' involves taking each value in an 8x8 matrix and:
- dividing by the corresponding value in the reference matrix, such as the one given as **Q** below.
- rounding to the nearest integer using 'midtread' mapping (`floor(x + 0.5)`, see `matrix_basics.midtread`).

$$
{\bf Q} = \begin{pmatrix}
16 & 11 & 10 & 16 & 24 & 40 & 51 & 61\\
12 & 12 & 14 & 19 & 26 & 58 & 60 & 55\\
14 & 13 & 16 & 24 & 40 & 57 & 69 & 56\\
14 & 17 & 22 & 29 & 51 & 87 & 80 & 62\\
18 & 22 & 37 & 56 & 68 & 109 & 103 & 77\\
24 & 35 & 55 & 64 & 81 & 104 & 113 & 92\\
49 & 64 & 78 & 87 & 103 & 121 & 120 & 101\\
72 & 92 & 95 & 98 & 112 & 100 & 103 & 99
\end{pmatrix}
$$

This is the standard JPEG luminance table ("quality 50")
at the midpoint of JPEG's scale 1–100.
This is a kind of reference point:
higher "qualities" divide by smaller numbers (less compression);
lower "qualities" divide by larger numbers (more compression).

Chroma channels have their own,
and the quality setting scales the table up or down.
Note how the values grow towards the bottom right:
high-frequency coefficients are quantised most coarsely.

To reconstruct, multiply by the table entries. This cannot undo the rounding.


## Task

- Type: Implement
- Task: Implement the quantisation and reconstruction processes described in steps 3–4 above (and 1-2 if you like).
- Reference implementation:
  - Sample values are given in `jpeg.continuous_tone_pattern`, (or use your own)
  - For DCT: local implementation at `jpeg.dct` and/or remote in [scipy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.fftpack.dct.html)
    - Bonus: create from scratch.
  - for quantisation and reconstruction: `matrix_basics.quantize()` including arguments for:
    - `reconstruct` (bool)
    - the quantisation table to use (with **Q** above as default: `matrix_basics.quantization_table`)
  - The whole roundtrip: `jpeg.roundtrip()`, which uses `matrix_basics.max_diff_val_and_location()`.


## Also on this repository

- [`zigzag`](https://github.com/MarkGotham/Data_Compression/blob/main/zigzag.ipynb) covers the ordering used for step 5.
- The [`fourier_roundtrip` notebook](https://github.com/MarkGotham/Data_Compression/blob/main/fourier_roundtrip.ipynb)
runs a similar roundtrip, with the following differences:
  - no consideration of quantisation,
  - standard Fourier (not DCT),
  - no recourse to local implementations on the repo (useful in case of set up issues).

