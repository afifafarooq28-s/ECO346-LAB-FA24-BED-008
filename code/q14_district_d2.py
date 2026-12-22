# ECO346 Lab Q14 (D2: seven vs five Fisher-Jenks classes) - FA24-BED-008
# Based on my Assignment 4 code. In Colab first run: !pip install geopandas mapclassify
import io, os, requests
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify as mc
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
SRC = "PSLM 2019-20, Pakistan Bureau of Statistics"
CRS = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"
CRS_NAME = "Albers equal-area conic"
GRAY = "#bdbdbd"
os.makedirs("figures", exist_ok=True)

hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
gdf = gpd.read_file(io.BytesIO(requests.get(BASE + "geo/pak_districts_pslm2019.gpkg").content))

# focus district: N = 8, k = 8
focus_code = int(codes.dist_code.iloc[7])
focus_name = codes.pslm_name.iloc[7]

# weighted share of households receiving foreign remittances (as in Assignment 4)
ok = hh[hh.hh_inc_remit_for.notna()].copy()
ok["w_recv"] = (ok.hh_inc_remit_for > 0) * ok.hhweight
g = ok.groupby("dist_code")
dist = pd.DataFrame({"share": g.w_recv.sum() / g.hhweight.sum() * 100}).reset_index()
dist["n_hh"] = dist.dist_code.map(hh.groupby("dist_code").size())

schemes = {k: mc.FisherJenks(dist.share.values, k=k) for k in (5, 7)}
for k, s in schemes.items():
    dist[f"class{k}"] = s.yb
    f_class = int(dist.loc[dist.dist_code == focus_code, f"class{k}"].iloc[0]) + 1
    print(f"{k} classes, breaks (%): {np.round(s.bins, 3)}; counts: {s.counts}")
    print(f"  {focus_name}: share {dist.loc[dist.dist_code == focus_code, 'share'].iloc[0]:.2f}%, class {f_class}")

m = gdf.merge(dist, on="dist_code", how="left").to_crs(CRS)
surveyed = m.share.notna()

fig, axes = plt.subplots(1, 2, figsize=(13, 7))
for ax, (k, s) in zip(axes, schemes.items()):
    palette = cm.YlGnBu(np.linspace(0.15, 0.95, k))
    m[surveyed].plot(ax=ax, color=palette[m.loc[surveyed, f"class{k}"].astype(int)],
                     edgecolor="white", linewidth=0.2)
    m[~surveyed].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.2)
    for _, r in m[~surveyed].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=4.5, ha="center", style="italic")
    small = m[m.n_hh < 50].geometry.representative_point()
    ax.scatter(small.x, small.y, s=14, marker="x", color="red", linewidths=0.8, zorder=3)
    lows = [0] + list(s.bins[:-1])
    handles = [Patch(color=palette[i], label=f"{i+1}: {lo:.1f} to {hi:.1f}%")
               for i, (lo, hi) in enumerate(zip(lows, s.bins))]
    handles += [Patch(color=GRAY, label="not surveyed"),
                Line2D([], [], marker="x", color="red", linestyle="", label="fewer than 50 households")]
    ax.legend(handles=handles, title="% of households receiving\nforeign remittances",
              fontsize=6, title_fontsize=6.5, loc="upper left", frameon=False)
    ax.set_title(f"Fisher-Jenks, {k} classes\nForeign remittances, 2019-20. Source: {SRC}", fontsize=8)
    ax.text(0.99, 0.01, "Projection: " + CRS_NAME, transform=ax.transAxes, fontsize=4.5, ha="right")
    ax.axis("off")
plt.tight_layout()
plt.savefig("figures/q14_jenks_5_vs_7.svg")
plt.show()
