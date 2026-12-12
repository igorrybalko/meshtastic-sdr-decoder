"""NumPy-only resampling helpers for one-dimensional IQ data."""

from __future__ import annotations

from math import gcd

import numpy as np


def _signal_dtype(dtype: np.dtype) -> np.dtype:
    """Match the useful SciPy output dtype rules for numeric signals."""
    dtype = np.dtype(dtype)
    if dtype.kind == "c":
        return np.dtype(np.complex64 if dtype.itemsize <= 8 else np.complex128)
    if dtype.kind == "f":
        return np.dtype(np.float32 if dtype.itemsize <= 4 else np.float64)
    return np.dtype(np.float64)


def resample_fourier(samples: np.ndarray, count: int) -> np.ndarray:
    """Resample a one-dimensional signal with Fourier zero-padding/truncation.

    This implements the complex-signal, ``window=None`` behavior used by
    ``scipy.signal.resample`` in the decoder, including even-length Nyquist-bin
    handling. Input and output are periodic over their respective intervals.
    """
    samples = np.asarray(samples)
    if samples.ndim != 1:
        raise ValueError("resample_fourier expects a one-dimensional signal")
    if samples.size == 0:
        raise ValueError("cannot resample an empty signal")
    if not isinstance(count, (int, np.integer)) or isinstance(count, bool):
        raise TypeError("count must be an integer")
    if count <= 0:
        raise ValueError("count must be positive")

    input_count = samples.size
    kept_count = min(int(count), input_count)
    positive_count = kept_count // 2 + 1

    spectrum = np.fft.fft(samples)
    resized_spectrum = np.zeros(int(count), dtype=spectrum.dtype)
    resized_spectrum[:positive_count] = spectrum[:positive_count]

    if positive_count < kept_count:
        resized_spectrum[positive_count - kept_count:] = (
            spectrum[positive_count - kept_count:]
        )

    if kept_count % 2 == 0 and int(count) != input_count:
        if count < input_count:
            resized_spectrum[-kept_count // 2] += spectrum[-kept_count // 2]
        else:
            resized_spectrum[kept_count // 2] *= 0.5
            resized_spectrum[count - kept_count // 2] = (
                resized_spectrum[kept_count // 2]
            )

    result = np.fft.ifft(resized_spectrum * (count / input_count))
    if samples.dtype.kind != "c":
        result = result.real
    return result.astype(_signal_dtype(samples.dtype), copy=False)


def _kaiser_lowpass(up: int, down: int, dtype: np.dtype) -> tuple[np.ndarray, int]:
    """Build SciPy-compatible default resample_poly FIR coefficients."""
    max_rate = max(up, down)
    half_length = 10 * max_rate
    offsets = np.arange(-half_length, half_length + 1, dtype=np.float64)
    cutoff = 1.0 / max_rate

    taps = cutoff * np.sinc(cutoff * offsets)
    taps *= np.kaiser(taps.size, beta=5.0)
    taps /= taps.sum()
    taps *= up

    return taps.astype(dtype, copy=False), half_length


def resample_polyphase(
    samples: np.ndarray,
    up: int,
    down: int,
    *,
    chunk_size: int = 1024,
) -> np.ndarray:
    """Resample one-dimensional data with a zero-phase Kaiser FIR filter.

    The rational ratio is reduced by its greatest common divisor. The default
    low-pass filter uses the same cutoff, length, and Kaiser beta as
    ``scipy.signal.resample_poly``. Samples beyond the input are treated as
    zero. Chunked polyphase evaluation keeps temporary arrays bounded.
    """
    samples = np.asarray(samples)
    if samples.ndim != 1:
        raise ValueError("resample_polyphase expects a one-dimensional signal")
    if samples.size == 0:
        raise ValueError("cannot resample an empty signal")
    if not isinstance(up, (int, np.integer)) or isinstance(up, bool):
        raise TypeError("up must be an integer")
    if not isinstance(down, (int, np.integer)) or isinstance(down, bool):
        raise TypeError("down must be an integer")
    if up <= 0 or down <= 0:
        raise ValueError("up and down must be positive")
    if not isinstance(chunk_size, (int, np.integer)) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")

    common = gcd(int(up), int(down))
    up = int(up) // common
    down = int(down) // common

    output_dtype = _signal_dtype(samples.dtype)
    calculation_dtype = (
        np.dtype(np.complex128)
        if output_dtype.kind == "c"
        else np.dtype(np.float64)
    )
    taps, half_length = _kaiser_lowpass(up, down, calculation_dtype)
    output_count = (samples.size * up + down - 1) // down
    output = np.empty(output_count, dtype=calculation_dtype)
    inverse_down = pow(down, -1, up) if up > 1 else 0

    tap_phases = [taps[phase::up] for phase in range(up)]
    tap_offsets = [np.arange(phase_taps.size) for phase_taps in tap_phases]

    # For output index k the centered FIR is evaluated at input-time position
    # (half_length + k * down) / up. Each residue class is one FIR polyphase.
    for phase in range(up):
        first_k = (
            ((phase - half_length) * inverse_down) % up if up > 1 else 0
        )
        if first_k >= output_count:
            continue

        phase_indices = np.arange(first_k, output_count, up, dtype=np.int64)
        phase_taps = tap_phases[phase]
        offsets = tap_offsets[phase]
        if phase_taps.size == 0:
            continue

        for start in range(0, phase_indices.size, int(chunk_size)):
            stop = min(start + int(chunk_size), phase_indices.size)
            output_indices = phase_indices[start:stop]
            sample_positions = (
                half_length + output_indices * down
            ) // up
            input_indices = sample_positions[:, None] - offsets[None, :]
            valid = (input_indices >= 0) & (input_indices < samples.size)

            values = np.zeros(input_indices.shape, dtype=calculation_dtype)
            values[valid] = samples[input_indices[valid]]
            output[output_indices] = np.sum(
                values * phase_taps[None, :], axis=1, dtype=calculation_dtype
            )

    return output.astype(output_dtype, copy=False)
