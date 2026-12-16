import matplotlib
matplotlib.use("Agg")  # draw to a file, since WSL has no display
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/counters.csv", parse_dates=["time"])
df["key"] = df["router"] + ":" + df["interface"]
df = df.sort_values(["key", "time"])

# 1. Change between samples (per interface)
cols = ["rx_packets", "tx_packets", "rx_errs", "tx_errs", "rx_drop", "tx_drop"]
for c in cols:
    df[c + "_delta"] = df.groupby("key")[c].diff()

# 2. Z-score of tx packets per interval, per interface
g = df.groupby("key")["tx_packets_delta"]
df["z"] = (df["tx_packets_delta"] - g.transform("mean")) / g.transform("std")

# 3. Flag anomalies
bad_counters = df[["rx_errs_delta", "tx_errs_delta", "rx_drop_delta", "tx_drop_delta"]]
df["counter_alert"] = (bad_counters.fillna(0) > 0).any(axis=1)
df["spike"] = df["z"].abs() > 2.5

print("=== Traffic anomalies (|z| > 2.5) ===")
print(df[df["spike"]][["time", "key", "tx_packets_delta", "z"]].round(2).to_string(index=False))

print("\n=== New errors or drops during the run ===")
print(df[df["counter_alert"]][["time", "key"] + [c + "_delta" for c in cols[2:]]].to_string(index=False))

print("\n=== Interfaces with non-zero totals ===")
last = df.groupby("key").tail(1)
print(last[(last[["rx_errs", "tx_errs", "rx_drop", "tx_drop"]] > 0).any(axis=1)][["key", "rx_errs", "tx_errs", "rx_drop", "tx_drop"]].to_string(index=False))

# 4. Chart
pivot = df.pivot(index="time", columns="key", values="tx_packets_delta")
pivot.plot(figsize=(11, 5), title="Transmitted packets per 10s interval")
plt.ylabel("packets")
plt.tight_layout()
plt.savefig("data/tx_packets.png")
print("\nChart saved to data/tx_packets.png")
