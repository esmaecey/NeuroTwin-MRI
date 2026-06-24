import json
from pathlib import Path

import numpy as np
import streamlit as st

from src.io_utils import VolumeData, load_volume_from_upload, load_volume_from_path
from src.preprocess import normalize_intensity
from src.segmentation import segment_by_percentile, segment_by_otsu_like
from src.metrics import mask_volume, center_of_mass_mm, dice_score, iou_score
from src.visualization import slice_overlay_figure, tumor_projection_figure, create_3d_isosurface


PROJECT_ROOT = Path(__file__).resolve().parent
DEMO_MRI = PROJECT_ROOT / "sample_data" / "demo_mri.npy"
DEMO_MASK = PROJECT_ROOT / "sample_data" / "demo_tumor_mask.npy"


st.set_page_config(
    page_title="Beyin MR Dijital İkiz",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Beyin MR Görüntülerinden Tümör Segmentasyonu ile Dijital İkiz")
st.caption("Tıbbi Görüntüleme Sistemleri dersi dönem projesi prototipi")

st.warning(
    "Bu uygulama eğitim/proje amaçlıdır. Klinik tanı, tedavi kararı veya gerçek hasta değerlendirmesi için kullanılamaz."
)

with st.expander("Proje amacı", expanded=False):
    st.write(
        "Bu prototipte MR hacmi yüklenir, tümör bölgesi segment edilir, tümör hacmi hesaplanır "
        "ve 3B tümör temsili oluşturularak hastaya özel dijital ikiz akışı gösterilir. "
        "Gerçek sistemde otomatik segmentasyon modülünün yerine U-Net, 3D U-Net veya MONAI tabanlı "
        "eğitilmiş bir model kullanılabilir."
    )

st.sidebar.header("1) Veri seçimi")
data_mode = st.sidebar.radio(
    "Veri kaynağı",
    ["Demo veriyi kullan", "Kendi MR dosyamı yükle"],
)

mri_data: VolumeData | None = None
true_mask_data: VolumeData | None = None

if data_mode == "Demo veriyi kullan":
    mri_data = load_volume_from_path(str(DEMO_MRI))
    true_mask_data = load_volume_from_path(str(DEMO_MASK))
    st.sidebar.success("Demo MR ve demo tümör maskesi yüklendi.")
else:
    uploaded_mri = st.sidebar.file_uploader("MR hacmi yükle (.npy, .nii, .nii.gz)", type=["npy", "nii", "gz"])
    uploaded_mask = st.sidebar.file_uploader("İsteğe bağlı gerçek tümör maskesi yükle", type=["npy", "nii", "gz"])
    if uploaded_mri is not None:
        mri_data = load_volume_from_upload(uploaded_mri)
    if uploaded_mask is not None:
        true_mask_data = load_volume_from_upload(uploaded_mask)

st.sidebar.header("2) Segmentasyon ayarları")
n_method = st.sidebar.selectbox(
    "Segmentasyon yöntemi",
    ["Percentile eşikleme", "Otsu-benzeri eşikleme", "Yüklenen gerçek maskeyi kullan"],
)
percentile = st.sidebar.slider("Percentile eşik değeri", 90.0, 99.9, 98.5, 0.1)
min_voxels = st.sidebar.slider("Minimum tümör bileşeni voxeli", 10, 1000, 40, 10)

if mri_data is None:
    st.info("Başlamak için sol menüden demo veriyi seçin veya kendi MR dosyanızı yükleyin.")
    st.stop()

volume_raw = np.asarray(mri_data.array, dtype=np.float32)
if volume_raw.ndim != 3:
    st.error(f"Bu prototip 3B hacim bekler. Yüklenen veri boyutu: {volume_raw.shape}")
    st.stop()

volume = normalize_intensity(volume_raw)
spacing = mri_data.spacing

if n_method == "Yüklenen gerçek maskeyi kullan":
    if true_mask_data is None:
        st.error("Bu seçenek için gerçek maske dosyası gerekir. Demo modunda maske otomatik gelir.")
        st.stop()
    pred_mask = np.asarray(true_mask_data.array).astype(bool)
elif n_method == "Otsu-benzeri eşikleme":
    pred_mask = segment_by_otsu_like(volume, min_voxels=min_voxels)
else:
    pred_mask = segment_by_percentile(volume, percentile=percentile, min_voxels=min_voxels)

if pred_mask.shape != volume.shape:
    st.error(f"MR hacmi ve maske boyutu uyuşmuyor. MR: {volume.shape}, Maske: {pred_mask.shape}")
    st.stop()

volume_info = mask_volume(pred_mask, spacing=spacing)
center_mm = center_of_mass_mm(pred_mask, spacing=spacing)

st.subheader("Sonuç Özeti")
col1, col2, col3, col4 = st.columns(4)
col1.metric("MR boyutu", str(tuple(volume.shape)))
col2.metric("Tümör voxel sayısı", f"{volume_info['voxel_sayisi']:,}")
col3.metric("Tümör hacmi", f"{volume_info['hacim_cm3']:.2f} cm³")
col4.metric("Voxel aralığı", " × ".join(f"{s:.2f}" for s in spacing) + " mm")

if true_mask_data is not None and np.asarray(true_mask_data.array).shape == pred_mask.shape:
    true_mask = np.asarray(true_mask_data.array).astype(bool)
    dsc = dice_score(pred_mask, true_mask)
    iou = iou_score(pred_mask, true_mask)
    st.write(f"**Dice skoru:** {dsc:.4f} | **IoU:** {iou:.4f}")

if center_mm is not None:
    st.write(
        "**Tümör merkezi yaklaşık konumu:** "
        f"Z={center_mm[0]:.1f} mm, Y={center_mm[1]:.1f} mm, X={center_mm[2]:.1f} mm"
    )
else:
    st.write("Tümör adayı bulunamadı.")

st.divider()

left, right = st.columns([1, 1])
with left:
    st.subheader("2B MR Kesiti ve Maske")
    axis_label = st.radio("Kesit ekseni", ["Z / axial", "Y / coronal", "X / sagittal"], horizontal=True)
    axis = {"Z / axial": 0, "Y / coronal": 1, "X / sagittal": 2}[axis_label]
    default_idx = volume.shape[axis] // 2
    if pred_mask.any():
        default_idx = int(np.round(np.argwhere(pred_mask)[:, axis].mean()))
    slice_index = st.slider("Kesit numarası", 0, volume.shape[axis] - 1, default_idx)
    fig2d = slice_overlay_figure(volume, pred_mask, axis=axis, index=slice_index)
    st.pyplot(fig2d, clear_figure=True)

with right:
    st.subheader("Tümör Maskesi Projeksiyonu")
    proj_fig = tumor_projection_figure(pred_mask)
    st.pyplot(proj_fig, clear_figure=True)

st.subheader("3B Dijital İkiz Görselleştirme")
st.write("Aşağıdaki 3B model, segmentasyon maskesinden oluşturulan tümör hacminin sanal temsilidir.")
fig3d = create_3d_isosurface(pred_mask, spacing=spacing)
st.plotly_chart(fig3d, use_container_width=True)

result = {
    "kaynak": mri_data.source_name,
    "mr_boyutu": tuple(int(x) for x in volume.shape),
    "spacing_mm": tuple(float(x) for x in spacing),
    "segmentasyon_yontemi": n_method,
    "tumor_voxel_sayisi": volume_info["voxel_sayisi"],
    "tumor_hacim_mm3": volume_info["hacim_mm3"],
    "tumor_hacim_cm3": volume_info["hacim_cm3"],
    "tumor_merkezi_mm": center_mm,
}

st.download_button(
    "Sonuçları JSON olarak indir",
    data=json.dumps(result, indent=2, ensure_ascii=False),
    file_name="dijital_ikiz_sonuclari.json",
    mime="application/json",
)
