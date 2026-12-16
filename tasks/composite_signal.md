## Background

As discussed, simple sounds are periodic.
The simplest consist of a single periodic sine wave.
Sounds in nature are usually more complex.
A first step towards more realistic sounds involves
combining one frequency – the 'fundamental' – with harmonics,
other periodic signals with frequencies at integer multiples of the fundamental.

## Task

- Type: Create and analyse a composite signal.
- Task: Generalise the creation of composite signals as follows:
    - Choose a fundamental frequency, e.g. 100 Hz.
    - Create a periodic function with that frequency (sin or cos). 
    - Create further periodic functions with integer multiples of this frequency (n) and lower amplitudes, e.g.:
      - for every integer multiple (2, 3, 4, ...)
      - the amplitude is reduced (1/2, 1/3, 1/4, ... )
    - Combine them to make a pseudo-realistic composite waveform.
      - Hint: `Audio(x_1 + x_2, rate=sr)`
    - Plot the composite signal and all components (_time_ against amplitude)
    - Apply DFT to this function 
      - Bonus: Implement DFT from scratch.
    - Plot this DFT (_frequency_ against amplitude)
    - For a whole number of cycles, check the peak frequencies and amplitudes against your inputs.
      With `np.fft.rfft(x)`, divide magnitudes by `len(x)` and double those with a matching negative frequency.
      Use `np.fft.rfftfreq(len(x), d=1/sr)` for the frequencies in Hz.
- Reference implementation: `composite_signal.run()` and `composite_signal.quick_fft()` (and for the bonus DFT from scratch see the `fourier` task).
