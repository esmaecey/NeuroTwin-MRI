import numpy as np


def voxel_volume_mm3(spacing=(1.0, 1.0, 1.0)) -> float:
    return float(np.prod(spacing))


def mask_volume(mask: np.ndarray, spacing=(1.0, 1.0, 1.0)) -> dict:
    mask = np.asarray(mask).astype(bool)
    voxels = int(mask.sum())
    mm3 = voxels * voxel_volume_mm3(spacing)
    return {
        "voxel_sayisi": voxels,
        "hacim_mm3": float(mm3),
        "hacim_cm3": float(mm3 / 1000.0),
    }


def center_of_mass_mm(mask: np.ndarray, spacing=(1.0, 1.0, 1.0)):
    mask = np.asarray(mask).astype(bool)
    if not mask.any():
        return None
    coords = np.argwhere(mask)
    center_voxel = coords.mean(axis=0)
    return tuple(float(center_voxel[i] * spacing[i]) for i in range(3))


def dice_score(pred_mask: np.ndarray, true_mask: np.ndarray) -> float:
    pred = np.asarray(pred_mask).astype(bool)
    true = np.asarray(true_mask).astype(bool)
    denom = pred.sum() + true.sum()
    if denom == 0:
        return 1.0
    return float(2.0 * np.logical_and(pred, true).sum() / denom)


def iou_score(pred_mask: np.ndarray, true_mask: np.ndarray) -> float:
    pred = np.asarray(pred_mask).astype(bool)
    true = np.asarray(true_mask).astype(bool)
    union = np.logical_or(pred, true).sum()
    if union == 0:
        return 1.0
    return float(np.logical_and(pred, true).sum() / union)
