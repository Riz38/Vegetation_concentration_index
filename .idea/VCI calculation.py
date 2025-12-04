import os
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt

files = [
    "VCI_BGD_1975_1985.tif",
    "VCI_BGD_2014_2024.tif",
    "VCI_Diff_2014_2024_vs_1975_1985.tif"
]
titles = [
    "VCI 1975–85 (rel. to 1981–2010)",
    "VCI 2014–24 (rel. to 1981–2010)",
    "VCI Diff (2014–24 − 1975–85)"
]
cmaps = ["RdYlGn", "RdYlGn", "bwr"]
vmins = [0, 0, -100]
vmaxs = [100, 100, 100]

fig, axes = plt.subplots(1, 3, figsize=(18, 6), constrained_layout=True)

for ax, fname, title, cmap, vmin, vmax in zip(axes, files, titles, cmaps, vmins, vmaxs):
    if not os.path.exists(fname):
        ax.set_title(f"{fname}\n(not found)")
        ax.axis('off')
        continue

    with rasterio.open(fname) as src:
        # Downsample to 10% of original resolution
        scale = 0.1
        out_shape = (
            int(src.height * scale),
            int(src.width * scale)
        )
        data = src.read(
            1,
            out_shape=out_shape,
            resampling=rasterio.enums.Resampling.average
        )

        extent = [
            src.bounds.left, src.bounds.right,
            src.bounds.bottom, src.bounds.top
        ]

    img = ax.imshow(
        data,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        extent=extent,
        origin='upper'
    )
    ax.set_title(title)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    cbar = fig.colorbar(img, ax=ax, shrink=0.7)
    cbar.set_label("VCI (%)", rotation=270, labelpad=15)

plt.show()
