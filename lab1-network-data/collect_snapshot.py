import subprocess
from datetime import datetime

import pandas as pd

ROUTERS = ["r1", "r2", "r3"]
CONTAINER_PREFIX = "clab-ospf-lab-"

# Column names for the 16 numbers on each line of /proc/net/dev
COLUMNS = [
    "rx_bytes", "rx_packets", "rx_errs", "rx_drop",
    "rx_fifo", "rx_frame", "rx_compressed", "rx_multicast",
    "tx_bytes", "tx_packets", "tx_errs", "tx_drop",
    "tx_fifo", "tx_colls", "tx_carrier", "tx_compressed",
]


def run_in_container(router, command):
    """Run a shell command inside a router container and return its output."""
    result = subprocess.run(
        ["docker", "exec", CONTAINER_PREFIX + router, "sh", "-c", command],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{router}: {result.stderr.strip()}")
    return result.stdout


def parse_proc_net_dev(text, router):
    """Turn the text of /proc/net/dev into a list of rows (one per interface)."""
    rows = []
    now = datetime.now().isoformat(timespec="seconds")
    for line in text.splitlines()[2:]:  # skip the two header lines
        name, data = line.split(":", 1)
        name = name.strip()
        if name in ("lo", "eth0"):  # skip loopback and the management port
            continue
        values = [int(v) for v in data.split()]
        row = {"time": now, "router": router, "interface": name}
        row.update(dict(zip(COLUMNS, values)))
        rows.append(row)
    return rows


def collect_snapshot():
    """Collect counters from every router and return one DataFrame."""
    all_rows = []
    for router in ROUTERS:
        text = run_in_container(router, "cat /proc/net/dev")
        all_rows.extend(parse_proc_net_dev(text, router))
    return pd.DataFrame(all_rows)


if __name__ == "__main__":
    df = collect_snapshot()
    show = ["router", "interface", "rx_packets", "rx_errs", "rx_drop",
            "tx_packets", "tx_errs", "tx_drop"]
    print(df[show].to_string(index=False))
