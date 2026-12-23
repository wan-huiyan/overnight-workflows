# What to expect from common sources

Tolerances below are starting points. Read the source's own documentation, and say in the
report which tolerance you used.

## Weather archives (Open-Meteo, NOAA, national weather services)

Ask for the same coordinates, date range, time zone and units the file claims.
Small differences can come from a different grid point or model run: `--tolerance 0.5` for
temperature, `--tolerance 1.0` for precipitation.

Open-Meteo returns columns as arrays under `daily`:

```bash
python3 <skill folder>/scripts/check_provenance.py data/weather.csv \
  --url "https://archive-api.open-meteo.com/v1/archive?latitude=LAT&longitude=LON&start_date=START&end_date=END&daily=temperature_2m_mean" \
  --reference-json-path daily --key time --value temperature_2m_mean --tolerance 0.5
```

The file's column names must equal the source's. If they do not, compare against a copy you
reshaped yourself and saved under a new name.

## Google Trends and other sampled sources

Google Trends is computed from a sample, so two downloads of the same query can differ by a
few points. A small gap is not evidence of anything.

1. Download the query twice from trends.google.com (by browser, automated if you have it), on different days, and note the largest gap between the two.
2. Pass that gap as `--noise`. Differences inside it are reported as "cannot tell".

```bash
python3 <skill folder>/scripts/check_provenance.py data/trends.csv \
  --reference /tmp/export.csv --key week --value interest --noise 3
```

The `3` here is only an example: measure it for your query. Two more checks that are about
format, not truth: weekly values are whole numbers, and the largest value in one export is
100. A file that breaks them was processed after download, which may be legitimate.

## Economic and official statistics (FRED, ONS, central banks)

Figures are revised. A difference on recent periods may be a revision: check the release
history before reporting it as anything more than "differs". Compare to the published number
of decimals, and check date alignment (monthly series are often dated the first of the month).

## Files with no public source

Computed, derived or private files cannot be compared. Report "cannot tell" and say what
would settle it (the script that produced the file, or the person who supplied it).
