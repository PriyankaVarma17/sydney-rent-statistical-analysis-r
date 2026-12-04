"""Build the analysis sample from NSW Fair Trading rental bond lodgement data.

Source: "NSW Rental Bonds 17 June 2013 - 30 September 2016", NSW Government open data portal
https://data.nsw.gov.au/data/dataset/4e51f1d3-4b72-48b8-96ef-8493b7aa9c37
Download the .xlsx from that page into data/raw/ first.

Keeps new tenancies that started in FY2015-16 (Jul 2015 - Jun 2016) in Greater Sydney,
for houses, flats/units and townhouses/terraces with 1-4 bedrooms, then draws a 30,000-row random sample.
Regions are approximate groupings of postcode ranges.
"""
import pandas as pd

raw = pd.read_excel("data/raw/fa13-2016-17.xlsx", usecols=range(8))
raw.columns = ["commenced", "lodged", "bond", "weekly_rent", "dwelling", "bedrooms", "postcode", "suburb"]

d = raw[(raw.commenced >= "2015-07-01") & (raw.commenced < "2016-07-01")]
d = d[d.dwelling.isin(["H", "F", "T"])].copy()
d["bedrooms"] = pd.to_numeric(d.bedrooms, errors="coerce")
d = d[d.bedrooms.between(1, 4) & d.weekly_rent.between(100, 3000)]

bands = [(2000, 2020, "City & Inner South"), (2021, 2036, "Eastern Suburbs"), (2037, 2050, "Inner West"),
         (2060, 2069, "Lower North Shore"), (2070, 2087, "Upper North Shore"), (2088, 2108, "Northern Beaches"),
         (2110, 2126, "Ryde & Hills"), (2127, 2149, "Mid West"), (2150, 2152, "Parramatta"),
         (2153, 2159, "Hills District"), (2160, 2167, "Fairfield & Holroyd"), (2168, 2179, "Liverpool"),
         (2190, 2200, "Canterbury-Bankstown"), (2203, 2223, "St George"), (2224, 2234, "Sutherland Shire"),
         (2555, 2574, "Macarthur"), (2745, 2751, "Penrith"), (2752, 2786, "Blacktown & Blue Mountains")]
def region(p):
    return next((name for lo, hi, name in bands if lo <= p <= hi), None)

d["region"] = d.postcode.astype(int).map(region)
d = d.dropna(subset=["region"])
d["dwelling"] = d.dwelling.map({"H": "House", "F": "Flat/Unit", "T": "Townhouse/Terrace"})
d["month"] = d.commenced.dt.to_period("M").astype(str)

out = d[["month", "region", "postcode", "suburb", "dwelling", "bedrooms", "weekly_rent"]].sample(30000, random_state=1)
out = out.sort_values("month").astype({"bedrooms": int, "postcode": int})
out.to_csv("data/sydney_new_bonds_fy2016_sample.csv", index=False)
print(f"{len(d):,} eligible bonds -> sample of {len(out):,}")
