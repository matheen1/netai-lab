# Lab 1: Network data and anomaly detection

Python collects interface counters from 3 FRR routers (via docker exec),
saves them to CSV, and flags anomalies with Pandas.

## Run
python poll_counters.py --interval 10 --duration 300
python analyze_counters.py

## What broke and what I learned
- A whole-run z-score gave false alarms on idle links and when traffic started.
- Fix: rolling baseline plus a minimum absolute change.
- tx_drop=3 on r3:eth1 came from the link I shut down earlier.
