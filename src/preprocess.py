import numpy as np


def normalize_intensity(volume: np.ndarray, lower_percentile: float = 1.0, upper_percentile: float = 99.0) -> np.ndarray:
    """MR hacmini 0-1 aralığına ölçekler.

    Alt/üst yüzde değerleri kullanıldığı için uç gürültü değerleri sonucu bozmaz.
    """
    volume = np.asarray(volume, dtype=np.float32)
    finite = np.isfinite(volume)
    if not finite.any():
        return np.zeros_like(volume, dtype=np.float32)

    v = volume[finite]
    lo = np.percentile(v, lower_percentile)
    hi = np.percentile(v, upper_percentile)
    if hi <= lo:
        return np.zeros_like(volume, dtype=np.float32)

    clipped = np.clip(volume, lo, hi)
    normalized = (clipped - lo) / (hi - lo)
    normalized[~np.isfinite(normalized)] = 0
    return normalized.astype(np.float32)


def crop_empty_borders(volume: np.ndarray, mask_threshold: float = 0.03):
    """Boş kenarları kırpar. Dönüş: kırpılmış hacim ve kullanılan dilimler."""
    foreground = volume > mask_threshold
    if not foreground.any():
        return volume, tuple(slice(0, s) for s in volume.shape)

    coords = np.argwhere(foreground)
    mins = coords.min(axis=0)
    maxs = coords.max(axis=0) + 1
    slices = tuple(slice(int(a), int(b)) for a, b in zip(mins, maxs))
    return volume[slices], slices
