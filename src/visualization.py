import numpy as np
import matplotlib.pyplot as plt


def get_slice(volume: np.ndarray, mask: np.ndarray, axis: int, index: int):
    if axis == 0:
        return volume[index, :, :], mask[index, :, :]
    if axis == 1:
        return volume[:, index, :], mask[:, index, :]
    return volume[:, :, index], mask[:, :, index]


def slice_overlay_figure(volume: np.ndarray, mask: np.ndarray, axis: int = 2, index: int | None = None):
    volume = np.asarray(volume)
    mask = np.asarray(mask).astype(bool)
    if index is None:
        index = volume.shape[axis] // 2
    index = int(np.clip(index, 0, volume.shape[axis] - 1))

    img_slice, mask_slice = get_slice(volume, mask, axis, index)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(np.rot90(img_slice), cmap="gray")
    overlay = np.ma.masked_where(~np.rot90(mask_slice), np.rot90(mask_slice))
    ax.imshow(overlay, cmap="autumn", alpha=0.55)
    ax.set_title(f"MR kesiti + tümör maskesi | eksen={axis}, kesit={index}")
    ax.axis("off")
    return fig


def tumor_projection_figure(mask: np.ndarray):
    mask = np.asarray(mask).astype(bool)
    fig, ax = plt.subplots(figsize=(6, 6))
    if mask.any():
        projection = mask.max(axis=0)
        ax.imshow(np.rot90(projection), cmap="autumn")
        ax.set_title("Tümör maskesi 2B projeksiyon")
    else:
        ax.text(0.5, 0.5, "Tümör maskesi boş", ha="center", va="center")
    ax.axis("off")
    return fig


def create_3d_isosurface(mask: np.ndarray, spacing=(1.0, 1.0, 1.0), max_points_per_axis: int = 70):
    import plotly.graph_objects as go

    mask = np.asarray(mask).astype(np.float32)
    if mask.max() <= 0:
        return go.Figure().update_layout(title="3B görünüm için maske bulunamadı")

    steps = [max(1, int(np.ceil(s / max_points_per_axis))) for s in mask.shape]
    small = mask[::steps[0], ::steps[1], ::steps[2]]

    z, y, x = np.mgrid[
        0:small.shape[0],
        0:small.shape[1],
        0:small.shape[2]
    ]
    x = x * spacing[2] * steps[2]
    y = y * spacing[1] * steps[1]
    z = z * spacing[0] * steps[0]

    fig = go.Figure(data=go.Isosurface(
        x=x.flatten(),
        y=y.flatten(),
        z=z.flatten(),
        value=small.flatten(),
        isomin=0.5,
        isomax=1.0,
        opacity=0.75,
        surface_count=1,
        caps=dict(x_show=False, y_show=False, z_show=False),
    ))
    fig.update_layout(
        title="3B tümör dijital ikizi",
        scene=dict(
            xaxis_title="X (mm)",
            yaxis_title="Y (mm)",
            zaxis_title="Z (mm)",
            aspectmode="data",
        ),
        margin=dict(l=0, r=0, t=40, b=0),
    )
    return fig
