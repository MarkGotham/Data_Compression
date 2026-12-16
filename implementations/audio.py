# coding: utf-8
# Implementations for Data Compression exercises.
# Source: https://github.com/MarkGotham/Data_Compression/tree/main


import math
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
THIS_DIR = Path(__file__).parent
PATH_TO_BARK = THIS_DIR / "data" / "bark.csv"


# ------------------------------------------------------------------------

# Bark data

bark_data = pd.read_csv(
        PATH_TO_BARK,
        header=0,
        # names=y_labels
    )


def plot_bark(
    df: pd.DataFrame = bark_data,
    x_label: str = "Bark",
    y_label: str = "Frequency, Hz",
    write_not_show: bool = False,
    write_path: Path = THIS_DIR / "plots" / "bark_data.pdf",
) -> None:
    """
    Plot "Bark" data:
    an approximation of critical bandwidth after Zwicker 1961
    from a CSV file hosted locally in the form
    "Bark", "Lower", "Mid", "Upper", "Bandwidth".
    :return: None (plot)
    """

    fig, ax = plt.subplots()

    ax.errorbar(
        df["Bark"],
        df["Mid"],
        yerr=[
            df["Mid"] - df["Lower"],
            df["Upper"] - df["Mid"]
        ],
        fmt='o'
        ,
        label="Data"
    )

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    if write_not_show:
        plt.savefig(write_path)
    else:
        plt.show()


# ------------------------------------------------------------------------

# Bark models

def schroeder(f):
    """See note and credit at plot_bark_models"""
    return 7 * math.asinh(f / 650)


def terhardt(f):
    """See note and credit at plot_bark_models"""
    return 13.3 * math.atan(0.75 * f / 1000)


def zwicker(f):
    """See note and credit at plot_bark_models"""
    return 13 * math.atan(0.76 * f / 1000) + 3.5 * math.atan(f / 7500)


def traunmuller(f):
    """See note and credit at plot_bark_models"""
    return 26.81 / (1 + 1960. / f) - 0.53


def plot_bark_models(
        min_fq: int = 20,
        max_fq: int = 20000,
        x_label: str = "Bark",
        y_label: str = "Frequency, Hz",
        write_not_show: bool = False,
        write_path: Path = THIS_DIR / "plots" / "bark_models.pdf",
) -> None:
    """
    Plot 4x models of the
    frequency-Bark relationship
    after (and with thanks to) Alexander Lerch:
    https://github.com/alexanderlerch/pyACA/blob/master/pyACA/ToolFreq2Bark.py
    """
    fig, ax = plt.subplots()
    freqs = np.linspace(min_fq, max_fq, 100)

    bark_dict = {
        "Schroeder": [schroeder(f) for f in freqs],
        "Terhardt": [terhardt(f) for f in freqs],
        "Traunmuller": [traunmuller(f) for f in freqs],
        "Zwicker": [zwicker(f) for f in freqs],
    }

    for k in bark_dict.keys():
        ax.plot(
            bark_dict[k],
            freqs,
            label=k)

    ax.legend(loc='upper left')
    plt.tight_layout()

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    if write_not_show:
        plt.savefig(write_path)
    else:
        plt.show()


# ------------------------------------------------------------------------

def hearing_threshold(
        f,
        components_to_use=None
) -> float:
    """
    Return the model of absolute hearing threshold according to
    Fletcher H., "Auditory Patterns", Rev. Mod. Phys., January 1940, pp. 47-65.
    This is made in three parts to encourage exploration of the components.
    """
    if components_to_use is None:
        components_to_use = [0, 1, 2]
    components = [0, 0, 0]
    if 0 in components_to_use:
        components[0] = 3.64 * ((f / 1000) ** -0.8)
    if 1 in components_to_use:
        components[1] = -6.5 * (np.e ** (-0.6 * (f / 1000 - 3.3) ** 2))
    if 2 in components_to_use:
        components[2] = (10 ** -3) * ((f / 1000) ** 4)
    return sum(components)


# ------------------------------------------------------------------------

def spreading_function(dz: float) -> float:
    """
    BCERF (Berliner Zentrum für Hörforschung / Berlin Center for Research on Hearing)
    function for spread-of-masking function.

    :param dz: Bark-scale distance from the masker (can be negative).
    :return: spreading in dB.
    """
    x = dz + 0.474
    return 15.81 + 7.5 * x - 17.5 * math.sqrt(1 + x ** 2)


def masking_threshold(
        f_target: float,
        f_masker: float,
        level_masker: float,
        masker_type: str = "tone",
) -> float:
    """
    Return the BCERF masking threshold (dB) at f_target due to a single masker.

    :param f_target: frequency of the target (maskee) in Hz.
    :param f_masker: frequency of the masker in Hz.
    :param level_masker: level of the masker in dB SPL.
    :param masker_type: "tone" or "noise".
    :return: masking threshold at f_target in dB.
    """
    z_target = terhardt(f_target)
    z_masker = terhardt(f_masker)
    sf = spreading_function(z_target - z_masker)

    if masker_type == "tone":
        return level_masker - 6.025 - 0.275 * z_masker + sf
    elif masker_type == "noise":
        return level_masker - 2.025 - 0.175 * z_masker + sf
    else:
        raise ValueError(f"masker_type must be 'tone' or 'noise', got {masker_type!r}")


def global_threshold(
        f_target: float,
        maskers: list[dict] | None = None,
) -> float:
    """
    Return the global (practical) threshold of hearing at f_target,
    combining the absolute threshold with all masker contributions.

    :param f_target: target frequency in Hz.
    :param maskers: list of dicts, each with keys
        {"f": Hz, "level": dB, "type": "tone"|"noise"}.
    :return: global threshold in dB.
    """
    abs_thr = hearing_threshold(f_target)
    if not maskers:
        return abs_thr
    mask_thr = max(
        masking_threshold(f_target, m["f"], m["level"], m["type"])
        for m in maskers
    )
    return max(abs_thr, mask_thr)


# ------------------------------------------------------------------------

def plot_hearing_threshold(
        freqs: np.array = np.linspace(20, 20000, 200),
        reference_lines: bool = True,
        mask: bool = True,
        mask_f: int = 1000,
        mask_level: int = 80,
        mask_type: str = "tone",
        write_not_show: bool = False,
        write_path: Path = THIS_DIR / "plots" / "hearing_threshold.pdf",
):
    """
    Plot the Fletcher absolute hearing threshold.
    Optionally overlay the BCERF masking threshold for a single masker
    and the resulting global threshold.

    :param reference_lines: if True, draw vertical lines at 20 Hz and 20 kHz.
    :param mask: if True, overlay the masking and global threshold curves.
    :param mask_f: masker centre frequency in Hz.
    :param mask_level: masker level in dB SPL.
    :param mask_type: "tone" or "noise".
    """
    fig, ax = plt.subplots()
    fletch = [hearing_threshold(f) for f in freqs]
    ax.plot(
        freqs,
        fletch,
        label="Absolute threshold (Fletcher)"
    )
    ax.set_xscale('log')
    ax.set_xlabel("Frequency ($f$) in Hz")
    ax.set_ylabel("Level (dB SPL)")

    if reference_lines:
        ax.axvline(20, linestyle='--', color='k')
        ax.axvline(20000, linestyle='--', color='k')
    else:
        ax.grid()

    if mask:
        mask_vals = [
            masking_threshold(f, mask_f, mask_level, mask_type)
            for f in freqs
        ]
        global_vals = [
            global_threshold(
                f,
                [{"f": mask_f, "level": mask_level, "type": mask_type}],
            )
            for f in freqs
        ]
        ax.plot(freqs, mask_vals, label=f"Masking threshold ({mask_type} @ {mask_f} Hz)")
        ax.plot(freqs, global_vals, label="Global threshold", linestyle='--')
        ax.legend(loc='upper right')

    plt.tight_layout()

    if write_not_show:
        plt.savefig(write_path)
    else:
        plt.show()

def audible(
        f: float,
        db: float,
        maskers: list[dict] | None = None,
) -> bool:
    """
    Simple bool estimate for whether a frequency-decibel pair will be audible.
    Optionally add one or more maskers.

    :param f: target frequency in Hz.
    :param db: target level in dB SPL.
    :param maskers: optional list of masker dicts (see `global_threshold`).

    >>> audible(500, 50)
    True

    >>> audible(500, 5)
    False

    >>> audible(1000, 40, maskers=[{"f": 1000, "level": 80, "type": "tone"}])
    False
    """
    return db > global_threshold(f, maskers)


# ------------------------------------------------------------------------

sampling_rates = [  # Hz.
    22050,  # e.g. MPEG
    44100,  # e.g. CD
    48000,  # e.g. DVD
]


bit_rates = [  # kbit/s
    8, 16, 24, 32,
]


def bits_per_frame(
        bit_rate: int = bit_rates[0],
        samples_per_frame: int = 1000,
        sampling_rate: int = sampling_rates[0],
) -> float:
    """Average bits per frame at the given rate in kbit/s.

    The example uses 1,000 samples per frame. Set this to suit your codec.
    """
    return bit_rate * 1000 * samples_per_frame / sampling_rate


def spectral_flatness(a: np.array):
    """
    Measure a signal's `flatness'.
    A sine wave typically has lower spectral flatness than white noise.

    A zero-power bin gives zero flatness if there is energy elsewhere.
    Silence has no defined ratio, so return NaN.

    >>> spectral_flatness(np.ones(8))
    0.0
    >>> assert np.isnan(spectral_flatness(np.zeros(8)))
    >>> t = np.arange(22050) / 22050
    >>> signal = np.sin(2 * np.pi * 220 * t)
    >>> noise = np.random.default_rng(0).normal(size=t.size)
    >>> assert spectral_flatness(signal) < spectral_flatness(signal + noise) < spectral_flatness(noise)

    """
    # Power Spectral Density (PSD)
    sxx = np.abs(np.fft.fft(a))**2

    if not np.any(sxx):
        return np.nan
    if np.any(sxx == 0):
        return 0.0

    # geometric mean:
    sxx_geom = np.exp(np.mean(np.log(sxx)))

    # arithmetic mean:
    sxx_arith = np.mean(sxx)

    # Compute the spectral flatness measure (SFM)
    return sxx_geom / sxx_arith


# ------------------------------------------------------------------------

if __name__ == "__main__":
    import doctest
    doctest.testmod()
