import argparse
import time
from pathlib import Path

from collect_snapshot import collect_snapshot


def main():
    parser = argparse.ArgumentParser(description="Poll router counters into a CSV")
    parser.add_argument("--interval", type=int, default=10, help="seconds between samples")
    parser.add_argument("--duration", type=int, default=300, help="total seconds to run")
    parser.add_argument("--output", default="data/counters.csv", help="CSV file to append to")
    args = parser.parse_args()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    total_samples = args.duration // args.interval
    print(f"Collecting {total_samples} samples, one every {args.interval}s -> {out}")

    for i in range(1, total_samples + 1):
        started = time.time()
        df = collect_snapshot()
        df.to_csv(out, mode="a", header=not out.exists(), index=False)
        print(f"sample {i}/{total_samples} saved ({len(df)} rows)")

        # Sleep only for the time left in this interval, so the rhythm stays steady
        remaining = args.interval - (time.time() - started)
        if remaining > 0:
            time.sleep(remaining)

    print("Done.")


if __name__ == "__main__":
    main()
