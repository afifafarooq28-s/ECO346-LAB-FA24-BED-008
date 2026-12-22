
# ECO346 LAB - Q13 World Change W2
# FA24-BED-008

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm
from matplotlib.patches import Patch

# 1. Setup
base = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
wb = base + "external/wb_remittances_raw/"

os.makedirs("figures", exist_ok=True)

source = "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS)"

# 2. Focus country
N = 8
k = ((N - 1) % 217) + 1

countries = pd.read_csv(base + "countries.csv")
focus = countries.iloc[k - 1]
focus_code = focus["iso3"]

print("Focus country:", focus["country"], focus_code)

# 3. Read World Bank remittance data
raw = pd.read_csv(
    wb + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv",
    skiprows=4
)

meta = pd.read_csv(
    wb + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

year_cols = [c for c in raw.columns if c.isdigit()]

data = raw.melt(
    id_vars=["Country Name", "Country Code"],
    value_vars=year_cols,
    var_name="year",
    value_name="remit"
)

data["year"] = data["year"].astype(int)

data = data.merge(
    meta[["Country Code", "Region"]],
    on="Country Code",
    how="left"
)

data = data[data["Region"].notna()]

d2023 = data[
    (data["year"] == 2023) & (data["remit"].notna())
][["Country Code", "remit"]]

# 4. Read world map and fix Kosovo
world = gpd.read_file(base + "geo/world_ne110.gpkg")

world.loc[world["ADMIN"] == "Kosovo", "ISO_A3_EH"] = "XKX"

joined = world.merge(
    d2023,
    left_on="ISO_A3_EH",
    right_on="Country Code",
    how="left"
)

m = joined[joined["ADMIN"] != "Antarctica"].copy()

print("Map units:", len(m))
print("Map units with 2023 values:", m["remit"].notna().sum())

# 5. Create both projections
m_ee = m.to_crs("EPSG:8857")
m_robin = m.to_crs("ESRI:54030")

# 6. Calculate continent area shares
ee_area = m_ee.geometry.area
robin_area = m_robin.geometry.area

ee_total = ee_area.sum()
robin_total = robin_area.sum()

ee_shares = (
    ee_area.groupby(m["CONTINENT"]).sum() / ee_total * 100
)

robin_shares = (
    robin_area.groupby(m["CONTINENT"]).sum() / robin_total * 100
)

print("\nContinent area shares (%)")
print(pd.DataFrame({
    "Equal Earth": ee_shares,
    "Robinson": robin_shares
}).round(2))

print("\nAfrica Robinson share:", round(robin_shares["Africa"], 2), "%")
print("Europe Robinson share:", round(robin_shares["Europe"], 2), "%")

# 7. Calculate focus country area ratio
area_code = focus_code

if not (world["ISO_A3_EH"] == area_code).any():
    area_code = "PAK"
    print("Focus country has no map unit. Using Pakistan.")

focus_ee_area = m_ee.loc[
    m["ISO_A3_EH"] == area_code, "geometry"
].area.sum()

focus_robin_area = m_robin.loc[
    m["ISO_A3_EH"] == area_code, "geometry"
].area.sum()

area_ratio = focus_robin_area / focus_ee_area

print("\nFocus country used:", area_code)
print("Focus country Equal Earth area:", focus_ee_area)
print("Focus country Robinson area:", focus_robin_area)
print("Robinson / Equal Earth area ratio:", round(area_ratio, 2))

# 8. Same colour scale for both maps
vmax = m["remit"].max()

norm = PowerNorm(
    gamma=0.5,
    vmin=0,
    vmax=vmax
)

# 9. Draw comparison maps
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

maps = [
    (m_ee, "Equal Earth (EPSG:8857)"),
    (m_robin, "Robinson (ESRI:54030)")
]

for ax, (g, projection) in zip(axes, maps):

    g[g["remit"].isna()].plot(
        ax=ax,
        color="lightgray",
        edgecolor="white",
        linewidth=0.2
    )

    g[g["remit"].notna()].plot(
        ax=ax,
        column="remit",
        cmap="YlGnBu",
        norm=norm,
        edgecolor="white",
        linewidth=0.2
    )

    ax.set_title(projection)
    ax.legend(
        handles=[Patch(facecolor="lightgray", label="No data")],
        loc="lower left",
        frameon=False
    )
    ax.set_axis_off()

fig.suptitle(
    "Personal remittances received (% of GDP), 2023\n" + source,
    fontsize=13
)

sm = plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu")
sm.set_array([])

fig.colorbar(
    sm,
    ax=axes,
    orientation="horizontal",
    fraction=0.045,
    pad=0.04,
    label="Personal remittances received (% of GDP)"
)

plt.savefig(
    "figures/q13_robinson_vs_equal_earth.svg",
    format="svg",
    bbox_inches="tight"
)

plt.show()

print("\nSVG saved successfully.")
