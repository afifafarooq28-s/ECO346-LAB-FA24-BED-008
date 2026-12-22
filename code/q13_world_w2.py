# ECO346 Lab Q13 (W2: Robinson vs Equal Earth) - FA24-BED-008
# Based on my Assignment 3 code. In Colab first run: !pip install geopandas
import io, os, requests
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm
from matplotlib.patches import Patch

base = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
wb = base + "external/wb_remittances_raw/"
os.makedirs("figures", exist_ok=True)
source = "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS)"

# focus country: N = 8, k = ((8 - 1) mod 217) + 1 = 8
countries = pd.read_csv(base + "countries.csv")
focus = countries.iloc[((8 - 1) % 217)]
focus_code = focus["iso3"]
print("Focus country:", focus["country"], focus_code)

# data (as in Assignment 3)
raw = pd.read_csv(wb + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv", skiprows=4)
meta = pd.read_csv(wb + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv")
d = raw[["Country Code", "2023"]].rename(columns={"2023": "remit"})
economies = meta[meta["Region"].notna()]["Country Code"]   # drop aggregates
d = d[d["Country Code"].isin(economies) & d["remit"].notna()]

world = gpd.read_file(io.BytesIO(requests.get(base + "geo/world_ne110.gpkg").content))
world.loc[world["ADMIN"] == "Kosovo", "ISO_A3_EH"] = "XKX"
joined = world.merge(d, left_on="ISO_A3_EH", right_on="Country Code", how="left")
m = joined[joined["ADMIN"] != "Antarctica"]
print("Map units with a 2023 value:", m["remit"].notna().sum())

projections = {"Equal Earth (EPSG:8857)": m.to_crs("EPSG:8857"),
               "Robinson (ESRI:54030)": m.to_crs("ESRI:54030")}

# continent shares of area
table = pd.DataFrame({name: g.geometry.area.groupby(g["CONTINENT"]).sum() / g.geometry.area.sum() * 100
                      for name, g in projections.items()})
print(table.round(2))

# focus country area ratio (Pakistan if the focus country has no map unit)
code = focus_code if (m["ISO_A3_EH"] == focus_code).any() else "PAK"
areas = [g[g["ISO_A3_EH"] == code].geometry.area.sum() for g in projections.values()]
print(f"{code} area, Robinson / Equal Earth: {areas[1] / areas[0]:.4f}")

# maps side by side, same palette and colour scale
norm = PowerNorm(gamma=0.5, vmin=0, vmax=m["remit"].max())
fig, axes = plt.subplots(1, 2, figsize=(18, 6))
for ax, (name, g) in zip(axes, projections.items()):
    g[g["remit"].isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=0.2)
    g[g["remit"].notna()].plot(ax=ax, column="remit", cmap="YlGnBu", norm=norm,
                               edgecolor="white", linewidth=0.2)
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="YlGnBu"), ax=ax,
                      orientation="horizontal", fraction=0.04, pad=0.03)
    cb.set_label("Personal remittances received (% of GDP)")
    ax.legend(handles=[Patch(facecolor="lightgray", label="No data")], loc="lower left", frameon=False)
    ax.set_title("Personal remittances received (% of GDP), 2023\n" + source + " | Projection: " + name)
    ax.set_axis_off()
plt.savefig("figures/q13_equal_earth_vs_robinson.svg", bbox_inches="tight")
plt.show()
