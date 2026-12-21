# Mode-S 1090 MHz 2-PPM Pulse Eye-Diagram & Soft-Decision CRC-24 Benchmark

A digital communications and error-control coding benchmark in **Python & NumPy** evaluating **2-Pulse Position Modulation (2-PPM)** demodulation and **CRC-24 (`0xFFF409`) Syndrome Error Recovery** on live `2.4 MSPS` 1090 MHz IQ captures.

## Engineering Highlights
* **2-PPM Pulse Eye-Diagram Reconstruction:** Oversamples raw IQ envelope bursts onto a `12 MHz` (`12 samples/µs`) timing grid to visualize half-symbol Manchester pulse transitions (`0.5 µs` chip boundary) across live aircraft transmissions.
* **Soft-Decision Confidence-Guided Error Recovery:** Ranks bit positions by half-symbol energy margin $|E_0 - E_1|$ and flips the lowest-confidence bit when initial syndrome check fails, recovering additional valid frames without false positives.
* **Downlink Format Classification:** Separates 56-bit `DF-11` All-Call replies from 112-bit `DF-17/18` Extended Squitter telemetry packets across **404 verified frames**.

## Pulse Eye-Diagram & CRC-24 Benchmark Dashboard
![2-PPM Eye Diagram and CRC-24 Benchmark](results/ppm_crc24_benchmark_dashboard.png)

## Repository Contents
* `scripts/ppm_crc24_benchmark.py` — Extracts live 2-PPM symbol eye traces, bit energy confidence margins, and CRC-24 syndrome recovery statistics.
* `results/crc24_demod_benchmark.json` — Quantitative demodulator yield and bit-confidence metrics.
* `results/ppm_crc24_benchmark_dashboard.png` — 4-panel eye diagram, bit margin histogram, CRC recovery gain, and downlink format chart.

---

## Author & License

- **Author:** Shahnawaz Khurram — Principal RF & DSP Engineer
- **Organization:** [Signal Research Lab](https://github.com/signalresearchlab-dotcom)
- **License:** MIT License (`Copyright (c) 2026 Shahnawaz Khurram — Signal Research Lab`)

## Consulting, Custom R&D & Collaboration

![Signal Research Lab — Consulting & Collaboration](https://raw.githubusercontent.com/signalresearchlab-dotcom/mode-s-crc24-pulse-demodulator-benchmark/main/SIGNAL_RESEARCH_LAB_SERVICES.png)
