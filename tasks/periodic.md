## Background

In some data, there's a clear pattern.
For example a 'sine' wave goes up and down in a regular way.
This kind of patterning can be seen in sound files, images, and much more besides.
Regular patterns can help us compress data,
effectively by storing the pattern rather than every data point.


## Task

- Type: Explore
- Task: Create a sine wave (periodic) and noise profile, then
    - Plot it as data.
    - Create corresponding audio
    - Display it as a colour profile (mapped to 2D for convenience)


## Also on this repository

Here, we create (synthesise) the data from scratch: from parameters to sound signal.
Data compression sometimes means going in the other direction:
taking existing periodic data and 
working out the approximate sources.
For more on that, see
[`fourier`](https://github.com/MarkGotham/Data_Compression/blob/main/fourier.ipynb)
and
[`fourier_roundtrip`](https://github.com/MarkGotham/Data_Compression/blob/main/fourier_roundtrip.ipynb).
