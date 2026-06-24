import numpy as np

try:
    from scipy import ndimage as ndi
except Exception:  # pragma: no cover
    ndi = None


def keep_largest_component(mask: np.ndarray) -> np.ndarray:
    """İkili maskede en büyük bağlı bileşeni tutar."""
    mask = np.asarray(mask).astype(bool)
    if not mask.any() or ndi is None:
        return mask

    labels, count = ndi.label(mask)
    if count == 0:
        return mask

    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    largest_label = sizes.argmax()
    return labels == largest_label


def clean_mask(mask: np.ndarray, min_voxels: int = 40, closing_iterations: int = 1) -> np.ndarray:
    """Küçük gürültüleri temizler ve maskeyi yumuşatır."""
    mask = np.asarray(mask).astype(bool)
    if ndi is None:
        return mask

    labels, count = ndi.label(mask)
    if count > 0:
        sizes = np.bincount(labels.ravel())
        remove = sizes < min_voxels
        remove[0] = False
        mask[remove[labels]] = False

    if closing_iterations > 0:
        mask = ndi.binary_closing(mask, iterations=closing_iterations)
        mask = ndi.binary_fill_holes(mask)

    return mask.astype(bool)


def segment_by_percentile(volume: np.ndarray, percentile: float = 98.5, min_voxels: int = 40) -> np.ndarray:
    """Parlak lezyon varsayımıyla basit tümör aday segmentasyonu yapar.

    volume = np.asarray(volume, dtype=np.float32)
    foreground = volume > 0.05
    if not foreground.any():
        return np.zeros_like(volume, dtype=bool)

    threshold = np.percentile(volume[foreground], percentile)
    mask = (volume >= threshold) & foreground
    mask = clean_mask(mask, min_voxels=min_voxels, closing_iterations=1)
    mask = keep_largest_component(mask)
    return mask.astype(bool)


def segment_by_otsu_like(volume: np.ndarray, min_voxels: int = 40) -> np.ndarray:
    """Harici paket gerektirmeyen Otsu-benzeri eşikleme."""
    volume = np.asarray(volume, dtype=np.float32)
    values = volume[volume > 0.05]
    if values.size == 0:
        return np.zeros_like(volume, dtype=bool)

    hist, bin_edges = np.histogram(values, bins=128)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    weight1 = np.cumsum(hist)
    weight2 = np.cumsum(hist[::-1])[::-1]

    mean1 = np.cumsum(hist * bin_centers) / np.maximum(weight1, 1)
    mean2 = (np.cumsum((hist * bin_centers)[::-1]) / np.maximum(weight2[::-1], 1))[::-1]

    variance12 = weight1[:-1] * weight2[1:] * (mean1[:-1] - mean2[1:]) ** 2
    if variance12.size == 0:
        return np.zeros_like(volume, dtype=bool)

    threshold = bin_centers[:-1][np.argmax(variance12)]
    # Tümör demo verisinde parlak olduğundan eşik üstü alınır.
    mask = (volume >= threshold) & (volume > 0.05)
    mask = clean_mask(mask, min_voxels=min_voxels, closing_iterations=1)
    mask = keep_largest_component(mask)
    return mask.astype(bool)
