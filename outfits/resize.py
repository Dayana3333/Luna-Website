import os
import zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter  # pyright: ignore[reportMissingImports]

# 1. Check exact pixel width and height of raccoon.png (with fallback)
ref_candidates = ["raccoon.png", "input_file_0.png"]
ref_path = next((p for p in ref_candidates if os.path.exists(p)), None)
if ref_path is None:
    raise FileNotFoundError("Could not find raccoon.png or a reference image.")

with Image.open(ref_path) as ref_img:
    target_w, target_h = ref_img.size
print(f"Reference '{ref_path}' dimensions: {target_w}x{target_h} px")


def remove_white_bg_floodfill(
    rgb_arr: np.ndarray,
    near_white_thresh: int = 244,
    feather_thresh: int = 225,
    sigma: float = 0.7,
) -> np.ndarray:
    """
    Flood-fill from all four borders through edge-connected near-white pixels
    so interior white details (eyes, fur, paw pads, bowl stripes) stay intact,
    then apply light anti-aliased edge smoothing along the outer boundary.
    """
    h, w, _ = rgb_arr.shape

    is_near_white = (
        (rgb_arr[:, :, 0] >= near_white_thresh)
        & (rgb_arr[:, :, 1] >= near_white_thresh)
        & (rgb_arr[:, :, 2] >= near_white_thresh)
    )

    seeds = np.zeros((h, w), dtype=bool)
    seeds[0, :] = is_near_white[0, :]
    seeds[-1, :] = is_near_white[-1, :]
    seeds[:, 0] = is_near_white[:, 0]
    seeds[:, -1] = is_near_white[:, -1]

    conn8 = np.ones((3, 3), dtype=int)
    bg_mask = ndimage.binary_propagation(seeds, mask=is_near_white, structure=conn8)

    # Catch anti-aliased edge pixels touching the flooded background
    dilated_bg = ndimage.binary_dilation(bg_mask, structure=conn8)
    min_channel = rgb_arr.min(axis=2)
    edge_band = dilated_bg & (~bg_mask) & (min_channel >= feather_thresh)

    alpha = np.where(bg_mask, 0.0, 255.0)
    denom = max(1.0, float(255 - feather_thresh))
    alpha[edge_band] = np.clip(
        ((255.0 - min_channel[edge_band].astype(float)) / denom) * 255.0,
        0.0,
        255.0,
    )

    if sigma > 0:
        smoothed = ndimage.gaussian_filter(alpha, sigma=sigma)
        near_bg = ndimage.binary_dilation(bg_mask, iterations=2) & (~bg_mask)
        bg_edge = bg_mask & (~ndimage.binary_erosion(bg_mask, iterations=1))
        blend_zone = near_bg | bg_edge
        alpha[blend_zone] = smoothed[blend_zone]

    rgba = np.dstack([rgb_arr, np.clip(np.round(alpha), 0, 255).astype(np.uint8)])
    return rgba


def fit_and_center_canvas(rgba_img: Image.Image, out_w: int, out_h: int) -> Image.Image:
    """
    Preserve aspect ratio and center the character cleanly on an (out_w, out_h)
    transparent canvas.
    """
    src_w, src_h = rgba_img.size
    scale = min(out_w / src_w, out_h / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))

    resized = rgba_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    offset_x = (out_w - new_w) // 2
    offset_y = (out_h - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y), resized)
    return canvas


# Map uploaded outfit files to clean game asset names
outfit_map = {
    "input_file_1.png": "raccoon-sitting-techwear.png",
    "input_file_2.png": "raccoon-ramen-bowl-techwear.png",
    "input_file_4.png": "raccoon-boba-ramen-techwear.png",
    "input_file_6.png": "raccoon-pizza-techwear.png",
    "input_file_8.png": "raccoon-eating-ramen-techwear.png",
    "input_file_10.png": "raccoon-hearts-techwear.png",
    "input_file_12.png": "raccoon-sleep-pumpkin-techwear.png",
    "input_file_13.png": "raccoon-sleep-gadget-techwear.png",
}

out_dir = Path("processed_outfits")
out_dir.mkdir(exist_ok=True)
generated_files = []

for src_name, dst_name in outfit_map.items():
    if not os.path.exists(src_name):
        continue
    rgb = np.array(Image.open(src_name).convert("RGB"))
    cutout = Image.fromarray(remove_white_bg_floodfill(rgb), mode="RGBA")
    final_img = fit_and_center_canvas(cutout, target_w, target_h)
    out_path = out_dir / dst_name
    final_img.save(out_path, format="PNG")
    generated_files.append(out_path)

zip_path = Path("luna-outfits.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fpath in generated_files:
        zf.write(fpath, arcname=fpath.name)

print(f"Bundled {len(generated_files)} transparent PNGs into {zip_path}")