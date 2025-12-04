import rasterio
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import cartopy.io.shapereader as shpreader
from rasterio import features
from matplotlib.ticker import FormatStrFormatter

# File paths
base_path = r"C:\Users\User\PycharmProjects\VCI\.venv\Scripts"
file_configs = {
    "HAB (Chl-a > 10 mg/m³)": {
        "path": fr"{base_path}\HAB_MODIS_2010.tif",
        "vmin": 0,
        "vmax": 1
    },
    "NDCI Proxy": {
        "path": fr"{base_path}\NDCI_Proxy_MODIS_2010.tif",
        "vmin": -0.475819,
        "vmax": 0.1
    },
    "NDTI": {
        "path": fr"{base_path}\NDTI_MODIS_2010.tif",
        "vmin": -0.297182,
        "vmax": 0.1
    }
}

# Load background image
admin_background_path = fr"{base_path}\NE1_50M_SR_W.tif"
with rasterio.open(admin_background_path) as admin_src:
    admin_img = admin_src.read(1)
    admin_bounds = admin_src.bounds
    admin_extent = [admin_bounds.left, admin_bounds.right, admin_bounds.bottom, admin_bounds.top]
    admin_img = np.ma.masked_where(admin_img == admin_src.nodata, admin_img)

# Load land boundaries from Cartopy
shapefile = shpreader.natural_earth(resolution='110m', category='cultural', name='admin_0_countries')
land_gdf = gpd.read_file(shapefile).to_crs("EPSG:4326")

# Set up the plot
fig, axs = plt.subplots(1, 3, figsize=(20, 9), subplot_kw={'projection': ccrs.PlateCarree()})
projection = ccrs.PlateCarree()

# Loop through each raster layer
for idx, (title, config) in enumerate(file_configs.items()):
    with rasterio.open(config["path"]) as src:
        data = src.read(1)
        bounds = src.bounds
        extent = [bounds.left, bounds.right, bounds.bottom, bounds.top]

        # Build land mask for this raster
        land_mask = features.rasterize(
            [(geom, 1) for geom in land_gdf.geometry],
            out_shape=src.shape,
            transform=src.transform,
            fill=0,
            dtype=rasterio.uint8
        ).astype(bool)

        # Apply both nodata and land mask
        data = np.ma.masked_where((data == src.nodata) | land_mask, data)

        # Plotting
        ax = axs[idx]
        ax.set_extent(extent, crs=projection)
        ax.set_title(title, fontsize=13, pad=10)

        # Admin background layer
        ax.imshow(admin_img, extent=admin_extent, cmap='Greys_r', origin='upper', transform=projection, alpha=0.5)

        # Main data layer
        im = ax.imshow(data, extent=extent, cmap='viridis', origin='upper', transform=projection,
                       vmin=config["vmin"], vmax=config["vmax"])

        # Cartopy features
        ax.add_feature(cfeature.BORDERS, edgecolor='black', linewidth=0.6)
        ax.add_feature(cfeature.COASTLINE, edgecolor='black', linewidth=0.5)

        # Gridlines
        gl = ax.gridlines(draw_labels=True, linewidth=0.3, color='gray', linestyle='--')
        gl.xlabel_style = {'size': 9}
        gl.ylabel_style = {'size': 9}
        gl.xlabels_top = False
        gl.ylabels_right = False

        # Axis labels
        ax.set_xlabel("Longitude", fontsize=10, labelpad=8)
        ax.set_ylabel("Latitude", fontsize=10, labelpad=8)

        # Horizontal colorbar
        cbar = fig.colorbar(im, ax=ax, orientation='horizontal', pad=0.08, shrink=0.9)
        cbar.set_label('Index Value', fontsize=9)
        cbar.ax.xaxis.set_major_formatter(FormatStrFormatter('%.1f'))

# Adjust layout spacing
fig.subplots_adjust(wspace=0.2, hspace=0.2, left=0.05, right=0.98, top=0.92, bottom=0.15)
plt.show()
