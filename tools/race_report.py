#!/usr/bin/env python3
"""Report measured race-oracle gain from local telemetry or simulated data (T-037)."""
import argparse, json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tools.race_oracle import gain_from_simulated, load, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", help="JSON file with simulated rows or a race_oracle state file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.input:
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
        rep = gain_from_simulated(data) if isinstance(data, list) else report(data)
    else:
        rep = report(load())
    if args.json:
        print(json.dumps(rep, indent=2, sort_keys=True))
        return
    if not rep:
        print("no race telemetry")
        return
    for k, v in rep.items():
        print("%s n=%s single=%s%% race=%s%% gain=%spp single_lat=%ss race_lat=%ss lat_gain=%ss" % (
            k, v["n"], v["single_accept_pct"], v["race_accept_pct"], v["accept_gain_pct"],
            v["single_latency_s"], v["race_latency_s"], v["latency_gain_s"]))


if __name__ == "__main__":
    main()
