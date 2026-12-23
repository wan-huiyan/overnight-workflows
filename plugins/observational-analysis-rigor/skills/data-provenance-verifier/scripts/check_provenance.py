#!/usr/bin/env python3
"""Compare a data file with a fresh copy from the source it claims to come from.

Three results, each with its own exit code:

    0  matches      every checked value agrees with the source
    1  differs      at least one value disagrees with the source
    3  cannot tell  the comparison could not be completed

(2 is a command-line usage error.)

The script is read-only. It never writes, renames or deletes a file. HTTPS
certificates are always verified. Standard library only.
"""
import argparse
import csv
import http.client
import io
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation

MATCHES, DIFFERS, CANNOT_TELL = 0, 1, 3
LOOPBACK = {"127.0.0.1", "localhost", "::1"}
MAX_BYTES = 50 * 1024 * 1024


class CannotTell(Exception):
    pass


def safe_url(url):
    parts = urllib.parse.urlsplit(url)
    return parts.scheme == "https" or (parts.scheme == "http" and parts.hostname in LOOPBACK)


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not safe_url(newurl):
            raise CannotTell(f"redirected to a non-HTTPS address: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    if not safe_url(url):
        raise CannotTell("the source address must use https (http is accepted for this machine only)")
    # The default HTTPS handler verifies the certificate and the host name.
    opener = urllib.request.build_opener(SafeRedirect)
    try:
        with opener.open(url, timeout=30) as resp:
            chunked = "chunked" in (resp.headers.get("Transfer-Encoding") or "").lower()
            if resp.headers.get("Content-Length") is None and not chunked:
                raise CannotTell("the server did not say how long the reply is, so a cut-off copy would not show")
            body = resp.read(MAX_BYTES + 1)
            declared = resp.headers.get("Content-Length")
            if declared is not None and not chunked and len(body) < min(int(declared), MAX_BYTES + 1):
                raise CannotTell("the download was cut short")
    except CannotTell:
        raise
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:
        raise CannotTell(f"could not fetch the source: {exc}") from exc
    if len(body) > MAX_BYTES:
        raise CannotTell("the source is larger than 50 MB; save it and use --reference")
    return body


def read_file(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except OSError as exc:
        raise CannotTell(f"could not read {path}: {exc}") from exc


def cell(value):
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True)
    return json.dumps(value)


def no_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise CannotTell(f"the JSON repeats the key {key!r}")
        seen[key] = value
    return seen


def parse_json(text, json_path, label):
    try:
        data = json.loads(text, object_pairs_hook=no_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise CannotTell(f"{label} is not complete, valid JSON: {exc}") from exc
    if json_path:
        for part in json_path.split("."):
            if not isinstance(data, dict) or part not in data:
                raise CannotTell(f"{label} has no {json_path!r} section")
            data = data[part]
    if isinstance(data, list) and all(isinstance(r, dict) for r in data):
        rows = [{k: cell(v) for k, v in r.items()} for r in data]
    elif isinstance(data, dict) and data and all(isinstance(v, list) for v in data.values()):
        if len({len(v) for v in data.values()}) != 1:
            raise CannotTell(f"{label} has columns of different lengths")
        rows = [dict(zip(data, map(cell, values))) for values in zip(*data.values())]
    else:
        raise CannotTell(f"{label} is not a table (a list of records, or equal-length columns); try --json-path")
    columns = []
    for row in rows:
        columns += [k for k in row if k not in columns]
    return columns, rows


def parse_csv(text, label):
    while text.startswith("#"):
        text = text.partition("\n")[2]
    try:
        table = [r for r in csv.reader(io.StringIO(text, newline=""), strict=True) if r]
    except csv.Error as exc:
        raise CannotTell(f"{label} is not valid CSV: {exc}") from exc
    if not table:
        raise CannotTell(f"{label} is empty")
    header = [h.strip() for h in table[0]]
    if len(set(header)) != len(header) or "" in header:
        raise CannotTell(f"{label} has a blank or repeated column name")
    if any(len(r) != len(header) for r in table[1:]):
        raise CannotTell(f"{label} has rows of the wrong width (damaged or cut short)")
    return header, [dict(zip(header, map(str.strip, r))) for r in table[1:]]


def parse(body, json_path, label):
    try:
        text = body.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CannotTell(f"{label} is not UTF-8 text (export spreadsheets to CSV first)") from exc
    if text.lstrip()[:1] in ("{", "["):
        columns, rows = parse_json(text, json_path, label)
    else:
        columns, rows = parse_csv(text, label)
    if not rows:
        raise CannotTell(f"{label} has no data rows")
    return columns, rows


def index(rows, keys, label):
    table = {}
    for row in rows:
        key = tuple(row.get(k, "") for k in keys)
        if "" in key:
            raise CannotTell(f"{label} has a row with an empty key")
        if key in table:
            raise CannotTell(f"{label} repeats the key {', '.join(key)}; add another --key column")
        table[key] = row
    return table


def compare_cell(local, source, tolerance, noise):
    """'same', 'blank', 'unconfirmed' or 'differs'."""
    local, source = ("" if v.lower() == "nan" else v for v in (local, source))
    if local == source:
        return "same" if local else "blank"
    if not source:
        return "unconfirmed"
    if any(re.match(r"[+-]?0\d", v) for v in (local, source)):
        return "differs"  # a leading zero marks a code (a postcode, an id), not a number
    try:
        a, b = Decimal(local), Decimal(source)
        gap = abs(a - b)
    except InvalidOperation:
        return "differs"
    if not gap.is_finite():
        return "differs"
    # Rounding allowance for decimals, relative to their size. Whole numbers get none.
    whole = a == a.to_integral_value() and b == b.to_integral_value()
    slack = 0 if whole else max(abs(a), abs(b)) * Decimal("1e-12")
    if gap <= Decimal(repr(tolerance)) + slack:
        return "same"
    if noise is not None and gap <= Decimal(repr(noise)) + slack:
        return "unconfirmed"
    return "differs"


def compare(args):
    local_columns, local_rows = parse(read_file(args.data), args.json_path, args.data)
    if args.reference:
        if os.path.exists(args.data) and os.path.exists(args.reference) and os.path.samefile(args.data, args.reference):
            raise CannotTell("the file is being compared with itself")
        body, label = read_file(args.reference), args.reference
    else:
        body, label = fetch(args.url), "the source"
    ref_columns, ref_rows = parse(body, args.reference_json_path or args.json_path, label)

    values = args.value or [c for c in local_columns if c not in args.key]
    if not values:
        raise CannotTell("there are no value columns to compare")
    for columns, name in ((local_columns, args.data), (ref_columns, label)):
        missing = [c for c in args.key + values if c not in columns]
        if missing:
            raise CannotTell(f"{name} has no column {', '.join(missing)}")

    local, source = index(local_rows, args.key, args.data), index(ref_rows, args.key, label)
    checked = confirmed = 0
    absent, unconfirmed, differences = [], [], []
    for key, row in local.items():
        if key not in source:
            absent.append(key)
            continue
        checked += 1
        for column in values:
            mine, theirs = row.get(column, ""), source[key].get(column, "")
            verdict = compare_cell(mine, theirs, args.tolerance, args.noise)
            if verdict == "same":
                confirmed += 1
            elif verdict == "differs":
                differences.append((key, column, mine, theirs))
            elif verdict == "unconfirmed":
                unconfirmed.append((key, column, mine, theirs))

    notes = [f"rows checked: {checked} of {len(local)}; columns: {', '.join(values)}"]

    def show(title, items):
        if items:
            notes.append(f"{title}: {len(items)}")
            for key, column, mine, theirs in items[:10]:
                notes.append(f"  {', '.join(key)}  {column}: file {mine or '(blank)'}, source {theirs or '(blank)'}")

    show("values that differ", differences)
    show("values the source does not settle (blank there, or inside the noise band)", unconfirmed)
    if absent:
        notes.append(f"rows not in the source copy: {len(absent)}, first: {', '.join(absent[0])}")

    unlisted = [key for key in source if key not in local]
    if unlisted:
        notes.append(f"source rows not in the file: {len(unlisted)}, first: {', '.join(unlisted[0])}")

    if differences:
        return DIFFERS, notes
    if unconfirmed or not confirmed:
        return CANNOT_TELL, notes
    if (absent or unlisted) and not args.spot_check:
        notes.append("the file and the source copy do not cover the same rows; use --spot-check if that is intended")
        return CANNOT_TELL, notes
    if args.spot_check and checked < args.min_rows:
        notes.append(f"a spot check needs at least {args.min_rows} rows in common (--min-rows)")
        return CANNOT_TELL, notes
    return MATCHES, notes


def non_negative(text):
    value = float(text)
    if not (math.isfinite(value) and value >= 0):
        raise argparse.ArgumentTypeError("must be zero or a positive number")
    return value


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="the CSV or JSON file to check (never changed)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--reference", help="a copy you downloaded from the source yourself")
    src.add_argument("--url", help="https address to fetch from the source now")
    ap.add_argument("--key", action="append", required=True, help="column that identifies a row (repeatable)")
    ap.add_argument("--value", action="append", help="column to compare (default: every other column)")
    ap.add_argument("--tolerance", type=non_negative, default=0.0, help="largest gap that still counts as equal")
    ap.add_argument("--noise", type=non_negative, help="for sampled sources: larger gaps than --tolerance but no larger than this are 'cannot tell'")
    ap.add_argument("--spot-check", action="store_true", help="the file and the source copy cover different rows, on purpose; compare the ones they share")
    ap.add_argument("--min-rows", type=int, default=10, help="fewest rows in common for a spot check (default 10)")
    ap.add_argument("--json-path", help="dot path to the table inside a JSON file, e.g. daily")
    ap.add_argument("--reference-json-path", help="the same for the source, if it differs")
    args = ap.parse_args(argv)
    if args.min_rows < 1:
        ap.error("--min-rows must be at least 1")
    try:
        code, notes = compare(args)
    except CannotTell as exc:
        code, notes = CANNOT_TELL, [str(exc)]
    except KeyboardInterrupt:
        code, notes = CANNOT_TELL, ["interrupted"]
    except Exception as exc:  # a crash must never read as "differs" (exit 1)
        code, notes = CANNOT_TELL, [f"unexpected error: {type(exc).__name__}: {exc}"]
    print(f"RESULT: {({MATCHES: 'matches', DIFFERS: 'differs', CANNOT_TELL: 'cannot tell'})[code]}")
    for line in notes:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
