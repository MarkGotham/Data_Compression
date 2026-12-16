## Background

Much image data is encoded with the 'RGB colour model'
which stores a value for the relative presence of the three colours 
red, green and blue (hence RGB) in a light source.

Compression formats like JPEG use 'transform coding'
part of which involves
a 'colour space transformation',
converting images from RGB into a different colour space called $Y'C_BC_R$.

This has three components:
- The $Y'$ component is the **luma**, representing the 'brightness' of a pixel.
This is calculated by a weighted sum of the RGB.
- $C_B$, & $C_R$ represent the 'chrominance'
split into blue ($C_B$) and red ($C_R$) components.

If $R$, $G$, and $B$, are the red, green and blue signals,
each with a value between 0 and 1, then the components of our new colour space are defined by

$$
\begin{align*}
    Y' &= K_R R + K_G G + K_B B,\\
    C_B &= \frac {1}{2} \frac {B-Y'}{1-K_B},\\
    C_R &=\frac {1}{2} \frac {R-Y'}{1-K_R},
\end{align*}
$$
where $K_R$, $K_G$, and $K_B$ are constants that satisfy $K_R + K_G +K_B = 1$.
The reference functions here default to $(0.2126, 0.7152, 0.0722)$
(BT.709 weights).
Alternatives include the BT.601 weights commonly used for JPEG:
$$
\begin{align*}
    K_R &= 0.299,\\
    K_G &= 0.587,\\
    K_B &=0.114.
\end{align*}
$$

With RGB in 0–1, luma is in 0–1 and chroma in −0.5 to 0.5.
With 8-bit RGB, the same formulae give values 255 times as large.
Here we keep chroma signed, so grey gives zero on both channels.

## Task

- Type: Implementation
- Task: Implement $Y'$, $C_B$, \& $C_R$ using the constants given as default arguments.
- Bonus:
  - Experiment with alternative weightings, using the same weights for luma and chrominance.
  - Import a real image (e.g., from `skimage`), take a 16x16 array and apply this transform.
  Return both luma values (a 16x16 array)
  and two 8×8 blocks of chrominance samples (sampling every other row and column).
- Reference implementation:
    `luma.brightness`,
    `luma.c_b`,
    `luma.c_r`,
    `luma.mb_to_luma_cb_cr`
