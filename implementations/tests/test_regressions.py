"""Numerical checks for the worked examples."""
import unittest

import numpy as np
from scipy import fft

from implementations import audio, coding, companding, fourier, haar, jpeg, jpeg2000
from implementations import luma, matrix_basics, video, zigzag


class AudioAndCoding(unittest.TestCase):
    def test_signed_eight_bit_range(self):
        codes = [companding.mu_law_encode(x) for x in range(-8192, 8192)]
        self.assertEqual((codes[0], codes[8192], codes[-1]), (-128, 0, 127))
        self.assertTrue(np.all(np.diff(codes) >= 0))

    def test_entropy(self):
        self.assertAlmostEqual(coding.entropy([0, 0.5, 0.5]), 1)
        self.assertEqual(coding.entropy([1, 0]), 0)
        for invalid in ([-0.1, 1.1], [0.2, 0.3]):
            with self.assertRaises(ValueError):
                coding.entropy(invalid)

    def test_bits_per_frame(self):
        # 8 kbit/s for 20 ms
        self.assertEqual(audio.bits_per_frame(8, 960, 48000), 160)

    def test_flatness(self):
        tone = np.sin(2 * np.pi * 32 * np.arange(1024) / 1024)
        noise = np.random.default_rng(0).normal(size=tone.size)
        self.assertLess(audio.spectral_flatness(tone), audio.spectral_flatness(noise))
        self.assertEqual(audio.spectral_flatness(np.ones(8)), 0)
        self.assertTrue(np.isnan(audio.spectral_flatness(np.zeros(8))))


class Transforms(unittest.TestCase):
    def test_dft(self):
        x = np.array([1, -3, 0, 4, 2])
        for transform in (fourier.dft_at_once, fourier.dft_dot_product_steps):
            np.testing.assert_allclose(transform(x), np.fft.fft(x, norm="ortho"), atol=1e-12)

    def test_dct(self):
        block = np.arange(24).reshape(4, 6)
        for transpose in (False, True):
            np.testing.assert_allclose(jpeg.dct_2d(block, transpose),
                                       fft.dctn(block, norm="ortho"), atol=1e-12)

    def test_normalised_haar(self):
        for h in (haar.h_2_norm, haar.h_8_norm):
            np.testing.assert_allclose(h @ h.T, np.eye(len(h)), atol=1e-12)

    def test_reversible_wavelet(self):
        for n in (1, 2, 7, 8):
            x = np.arange(n * 3, dtype=np.int16).reshape(n, 3) - 10
            coeffs = jpeg2000.lgt_5_3(x.copy())
            np.testing.assert_array_equal(jpeg2000.i_lgt_5_3(coeffs), x)

    def test_floating_point_wavelet(self):
        x = np.arange(64, dtype=np.uint8).reshape(8, 8)
        coeffs = jpeg2000.cdf_9_7(x.copy())
        np.testing.assert_allclose(jpeg2000.i_cdf_9_7(coeffs), x, rtol=0, atol=1e-10)

    def test_zigzag(self):
        x = np.arange(1, 7).reshape(2, 3)
        for _ in range(2):
            scan = zigzag.transform(x, log_moves=False)
            np.testing.assert_array_equal(scan, [1, 2, 4, 5, 3, 6])
            np.testing.assert_array_equal(zigzag.transform(scan, shape=x.shape, log_moves=False), x)


class Pixels(unittest.TestCase):
    def test_level_shift(self):
        x = np.array([0, 127, 128, 255], dtype=np.uint8)
        np.testing.assert_array_equal(matrix_basics.array_subtraction(x, 128), [-128, -1, 0, 127])

    def test_chroma(self):
        y = luma.brightness((128, 128, 128))
        self.assertAlmostEqual(luma.c_b(128, y), 0)
        self.assertAlmostEqual(luma.c_r(128, y), 0)
        self.assertAlmostEqual(luma.c_b(1, luma.brightness((0, 0, 1))), 0.5)
        self.assertAlmostEqual(luma.c_r(1, luma.brightness((1, 0, 0))), 0.5)

    def test_reversible_colour(self):
        for rgb in ((0, 0, 0), (255, 127, 0), (127, 128, 128), (255, 255, 255)):
            y, cb, cr = jpeg2000.rct(np.array(rgb, dtype=np.uint8))
            green = y - (cb + cr) // 4 + 128
            self.assertEqual((green + cr, green, green + cb), rgb)

    def test_unsigned_distortion(self):
        black = np.zeros((2, 2), dtype=np.uint8)
        white = black + 255
        for a, b in ((black, white), (white, black)):
            self.assertEqual(video.mean_abs_diff(a, b), 255)
            self.assertEqual(video.mean_sq_diff(a, b), 255 ** 2)
        self.assertEqual(video.block_search(black, white, (0, 0), (2, 2), (0, 0), False), (0, 0))
