from dataclasses import dataclass
from pathlib import Path
import tempfile
import numpy as np


@dataclass
class VolumeData:
    array: np.ndarray
    spacing: tuple
    source_name: str


def _load_nifti(path: str) -> VolumeData:
    import nibabel as nib

    img = nib.load(path)
    data = np.asarray(img.get_fdata(), dtype=np.float32)
    spacing = tuple(float(x) for x in img.header.get_zooms()[:3])
    return VolumeData(array=data, spacing=spacing, source_name=Path(path).name)


def load_numpy(path_or_file, source_name="volume.npy") -> VolumeData:
    arr = np.load(path_or_file)
    return VolumeData(array=np.asarray(arr, dtype=np.float32), spacing=(1.0, 1.0, 1.0), source_name=source_name)


def load_volume_from_path(path: str) -> VolumeData:
    path_obj = Path(path)
    name = path_obj.name.lower()
    if name.endswith(".nii") or name.endswith(".nii.gz"):
        return _load_nifti(str(path_obj))
    if name.endswith(".npy"):
        return load_numpy(str(path_obj), source_name=path_obj.name)
    raise ValueError("Desteklenmeyen dosya türü. .npy, .nii veya .nii.gz kullanın.")


def load_volume_from_upload(uploaded_file) -> VolumeData:
    name = uploaded_file.name
    lower = name.lower()
    if lower.endswith(".npy"):
        return load_numpy(uploaded_file, source_name=name)

    suffix = ".nii.gz" if lower.endswith(".nii.gz") else Path(name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        tmp_path = tmp.name
    return load_volume_from_path(tmp_path)
