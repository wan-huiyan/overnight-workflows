---
name: data-provenance-verifier
description: |
  Verify that external data files in a repository are genuine (not fabricated or hallucinated
  by an AI agent). Use this skill whenever you encounter data files from external sources
  (CSV, JSON, Excel) that were committed by an automated process or a previous AI session.
  Also use when the user asks to "check data", "verify data sources", "audit data files",
  "check if this data is real", or when you notice data files without clear provenance
  documentation. Trigger proactively when inheriting a codebase with data/ directories
  containing external datasets (weather, search trends, economic indices, etc.) — these
  are the highest-risk files for AI fabrication. Also trigger when the user asks to add
  a .provenance.md file or document where data came from.
---

# Data provenance verifier

AI coding agents sometimes write plausible-looking data files instead of fetching real
data, especially when the source needs a browser, an API key or a login. The invented
data looks right (column names, value ranges, seasonal shape) and is numerically wrong,
and every number computed from it is wrong too.

## When this applies

A repository holds CSV, JSON or Excel files from outside sources (weather, search trends, economic or
public data); an agent or an automated process committed them; nothing says where they came from;
the user asks to verify or document a source; or you are picking up someone's project and find data
files.

**Real data has traceable provenance.** If you cannot trace how a file got into the repository, treat
it as unverified until you have checked it. Checking takes minutes; analysis built on invented data
wastes weeks.

## Two rules

1. **Never replace or overwrite a data file.** Not on a mismatch, not with a "real" copy,
   not after renaming the old one. Report what you found. If the person asks for a fresh
   copy, save it under a new name beside the original, and let them decide which to use.
2. **Three results only: matches, differs, cannot tell.** "Differs" means the file and the
   source disagree. It does not say why, and it is not proof of fabrication: sources get
   revised, sampled sources move between downloads, and a different query gives a
   different answer. "Cannot tell" is a normal result. Do not round it to either side.

Never turn off certificate checking to make a fetch work. A source you could not reach
over a verified connection is "cannot tell".

## Layer 1: what does the repository say about each file?

```bash
find . \( -name "*.csv" -o -name "*.json" -o -name "*.xlsx" \) -not -path "*/node_modules/*" -not -path "*/.git/*"
```

For each data file:
1. Is there a `.provenance.md` companion file?
2. Does the file have a header comment naming its source?
3. Who committed it? Check commit messages for "Claude", "AI", "automated" or
   "Co-Authored-By"; agent work is often committed under a person's name.
4. Is there a script that fetches it, and is the library that script needs installed?

Mark files with no provenance as unverified.

## Layer 2: compare with the source

`scripts/check_provenance.py` (in this skill's folder) does the comparison. It reads two
tables, matches rows on the key columns you name, and compares the values. Standard library
only, read-only, certificates verified.

```bash
# fetch from the source now
python3 <skill folder>/scripts/check_provenance.py data/file.csv \
  --url "https://..." --key date --value temperature --tolerance 0.5

# or compare with a copy you downloaded yourself (browser export, API client)
python3 <skill folder>/scripts/check_provenance.py data/file.csv \
  --reference /tmp/fresh.csv --key date
```

| Exit | Result | Meaning |
|---|---|---|
| 0 | matches | every checked value agrees within `--tolerance` |
| 1 | differs | at least one value disagrees; the rows are listed |
| 3 | cannot tell | failed fetch, certificate error, empty, damaged or cut-short file, missing columns or rows, blank source values, or gaps inside the `--noise` band |

`--spot-check` is for a file and a source copy that cover different rows on purpose: it compares
the rows they share (at least 10). `--json-path daily`
reads a table held inside a JSON reply. See [references/sources.md](references/sources.md) for
what to expect from particular sources: tolerances, sampled sources and what to download.

Excel files: export the sheet to CSV first. The script does not read `.xlsx`.

## Reasons to look closer (never a verdict)

These say which file to check first. None of them shows a file is fabricated.

- Patterns that are smoother than real measurements
- Round numbers where the source publishes decimals, or the other way round
- No fetching script in the codebase, or the library it would need is not installed
- Data that goes further than the source provides (for example daily values over a range
  the source only publishes weekly)

## Layer 3: write down what you found

Create `<file>.provenance.md`. If one already exists, show the person what you would add and
do not overwrite it.

```markdown
# Provenance: {filename}

- **Source:** {URL or API endpoint}
- **Download date:** {ISO date}
- **Method:** {API call / browser export / manual download / unknown}
- **Processing:** {interpolation, aggregation, filtering}
- **Verification:** {date checked, command run, result: matches / differs / cannot tell, rows checked}
```

## Report

```
=== Data provenance check ===

MATCHES       data/weather_daily.csv      30 of 30 rows, tolerance 0.5
DIFFERS       data/search_trends.csv      12 of 52 weeks disagree with a fresh export
CANNOT TELL   data/custom_features.csv    looks computed; no source to compare with
NO PROVENANCE data/holiday_calendar.csv   source unknown

Changed: 2 new .provenance.md files. No data file was changed.
Needs your decision: data/search_trends.csv
```
