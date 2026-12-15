## Background

Beyond the basics, there are some strange properties of auditory perception that are highly relevant to audio data compression.
We can't cover every way of tricking the brain with sound,
but one aspect of this topic we certainly must address is **auditory masking**.
When a person wears a mask, their face cannot be seen.
Auditory masking is an analogy to that for the case of sound: one sound ‘covers’ another so that it cannot be heard.

As with most topics in human perception (auditory or otherwise) we are dealing with a relative rather than absolute effect:
various factors affect whether one sound will mask another completely, partially, or not at all.
Therefore, continuing with the visual analogy, perhaps we should talk not only of 
full masks (whole face) but also 
partial masks (part of the face) and indeed 
veils (full coverage, but partly see-through).

Masking occurs because we have limited resolution in what we can perceive.
This topic of auditory masking extends the discussion of critical bands in
[`bark`](https://github.com/MarkGotham/Data_Compression/blob/main/bark.ipynb).
Put another way,
The Bark scale quantifies the basilar membrane's finite frequency resolution,
and masking explores one effect of that.

Are we still talking about data compression here?
Yes!
When a sound is masked, it is not audible and can be removed in a lossy compression algorithm.


## Frequency Masking

Frequency masking is usually discussed in terms of a 
**target signal** (primarily periodic) that we want to hear,
and a **band of noise** (non-periodic) that may or may not mask the target.
Think of having a conversation in a noisy environment, next to running water, or among many other conversations.

Whether and to what extent the noise will mask the target signal varies as a function of the relative:
1. amplitude. The louder the noise, the more likely it will mask the signal.
2. frequency. Here, we need to know the value (or range for noise) of each in terms of:
   - how close they are to one another. Masking is more likely for closer – especially overlapping – frequencies. 
   - which is higher/lower. Because of asymmetry in the auditory threshold function, the signal is more likely to be masked when it is higher than the noise.

Two main functions will help make sense of this phenomenon.

### Absolute hearing threshold

Fletcher ("Auditory Patterns", Rev. Mod. Phys., 1940)
offered perhaps the first model of absolute hearing threshold.
This model uses three component functions of frequency ($f$), summed together:

$$
3.64 * ((f / 1000)^{-0.8})
+
-6.5 * (e^{(-0.6 * (f / 1000 - 3.3)^{2})})
+
(10^{-3}) * ((f / 1000)^{4})
$$

### BCERF model / "Spreading" function

Frequency Masking combines the absolute limits function (above) with a function for the mask.
The **BCERF** function (named for the *Berliner Zentrum für Hörforschung*, TU Berlin)
provides this as part of the psychoacoustic model underpinning the **MP3** format.
It computes a masking threshold per critical band (in Bark) from each masker via a spreading function,
then takes the max with the absolute threshold:

$$T_{\text{global}}(z) = \max\!\Big(T_{\text{abs}}(z),\;\max_{i}\big[\,L_i + c_{\text{type}} - \alpha\, z_i + SF(z - z_i)\,\big]\Big)$$

where $SF(\Delta z) = 15.81 + 7.5(\Delta z + 0.474) - 17.5\sqrt{1+(\Delta z+0.474)^2}$, and $(c_{\text{type}}, \alpha) = (-6.025,\; 0.275)$ for tones, $(-2.025,\; 0.175)$ for noise.

**Ref:** Brandenburg, K. (1999). *Bit-Efficient Encoding Techniques for Audio Signals*. PhD thesis, TU Karlsruhe.


## Temporal Masking

Human hearing has a granularity not only in terms of frequency but also temporal sound perception.
We can discriminate between sound events if they are sufficiently far apart:
c.25 milliseconds before, or c.100–200 milliseconds after.
Within that span, the ear averages the energy during that short time window.
Microphones do not work in that way.
As such, this too is a clear area of possible perception-inspired compression,
but we do not currently implement or test that here.


## Task

- Type: Implement
- Task 1: Absolute threshold of hearing (Fletcher)
    - Implement Fletcher's equation for the absolute threshold in quiet.
    - Inputs: a frequency (Hz).
    - Return: the threshold in dB.
  - Reference implementation: 
    - Use `audio.hearing_threshold(f)` to calculate the value.
    - Check the curve with `audio.plot_hearing_threshold(mask=False)`.

- Task 2: Frequency masking (BCERF model)
    - Implement the BCERF spreading-function model for simultaneous masking.
    - Inputs: a target (frequency, level) and one or more maskers
      (each: frequency, level, type ∈ {tone, noise}).
    - Return: bool — whether the target is audible (i.e. its level
      exceeds the global masking threshold at its frequency).
    - Reference implementation: `audio.audible`.   

## Also on this repository

This topic of auditory masking extends the discussion of critical bands in
[`bark`](https://github.com/MarkGotham/Data_Compression/blob/main/bark.ipynb)
and [`explore_noise`](https://github.com/MarkGotham/Data_Compression/blob/main/explore_noise.ipynb)
provides a space for experimenting with sound and noise signals.
