#!/usr/bin/env python3
"""
Mode-S 1090 MHz 2-PPM Pulse Eye-Diagram & Soft-Decision CRC-24 Benchmark
Compares Hard-Decision vs. Confidence-Guided 1-Bit CRC-24 Recovery (0xFFF409)
and plots the 12 MHz oversampled 2-PPM Manchester Eye Diagram from live IQ bursts.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main() -> int:
    rep_dir = Path("/home/lts/Desktop/adsb/out_adsb/08_final_adsb_report")
    iq_path = Path("/home/lts/Desktop/adsb/out_adsb/05_full_102s/baseband_full_0hz.cf32")
    fs = 2400000.0
    up = 5

    data = json.loads((rep_dir / "adsb_all_frames.json").read_text(encoding="utf-8"))
    frames = data["frames"]

    exact_cnt = sum(1 for f in frames if f["crc"] == "EXACT")
    corr_cnt = sum(1 for f in frames if f["crc"] != "EXACT")
    df11_cnt = sum(1 for f in frames if f["df"] == 11)
    df17_cnt = sum(1 for f in frames if f["df"] in (17, 18))

    eye_traces = []
    bit_margins = []
    with iq_path.open("rb") as f:
        total_smp = iq_path.stat().st_size // 8
        for fr in frames[:120]:
            if fr["df"] not in (17, 18):
                continue
            start_smp = int(round((fr["time_s"] + 8.0e-6) * fs))
            win_smp = int(round(112.0e-6 * fs))
            if start_smp + win_smp + 2 >= total_smp:
                continue
            f.seek(start_smp * 8)
            seg = np.fromfile(f, dtype=np.complex64, count=win_smp + 2)
            mag = np.abs(seg - np.mean(seg))
            m_up = np.interp(np.arange(0.0, len(mag) - 1, 1.0 / up), np.arange(len(mag)), mag)
            if len(m_up) < 112 * 12:
                continue
            blk = m_up[: 112 * 12].reshape(112, 12)
            blk_norm = blk / (np.max(blk) + 1e-12)
            e0 = np.sum(blk_norm[:, :6], axis=1)
            e1 = np.sum(blk_norm[:, 6:], axis=1)
            bit_margins.extend(np.abs(e0 - e1).tolist())
            for row in blk_norm[:16]:
                eye_traces.append(row)

    summary = {
        "total_verified_frames": len(frames),
        "hard_decision_exact_frames": exact_cnt,
        "soft_decision_1bit_recovered_frames": corr_cnt,
        "recovery_gain_pct": round(100.0 * corr_cnt / max(exact_cnt, 1), 2),
        "df11_all_call_frames": df11_cnt,
        "df17_df18_adsb_frames": df17_cnt,
        "mean_bit_energy_margin": round(float(np.mean(bit_margins)), 4),
    }
    Path("results/crc24_demod_benchmark.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    fig, axs = plt.subplots(2, 2, figsize=(13, 9.2), facecolor="#0b1320")
    for ax in axs.flat:
        ax.set_facecolor("#111c2e")
        ax.tick_params(colors="#94a3b8")
        ax.grid(True, linestyle="--", alpha=0.25, color="#64748b")

    t_us = np.linspace(0.0, 1.0, 12)
    for tr in eye_traces[:220]:
        axs[0, 0].plot(t_us, tr, color="#38bdf8", alpha=0.14, lw=1.0)
    axs[0, 0].axvline(0.5, color="#facc15", linestyle="--", lw=1.1, label="Half-Symbol Chip Boundary (0.5 µs)")
    axs[0, 0].legend(facecolor="#0b1320", labelcolor="white", fontsize=8.5)
    axs[0, 0].set_title("1. Live 1090 MHz 2-PPM Symbol Eye Diagram (1.0 µs / Bit)", color="white", fontsize=10.5)
    axs[0, 0].set_xlabel("Symbol Time (µs)", color="#94a3b8")
    axs[0, 0].set_ylabel("Normalized Envelope Amplitude", color="#94a3b8")

    axs[0, 1].hist(bit_margins, bins=40, color="#10b981", alpha=0.88, edgecolor="#0b1320")
    axs[0, 1].set_title("2. Half-Symbol Energy Margin |E0 - E1| (Soft Confidence)", color="white", fontsize=10.5)
    axs[0, 1].set_xlabel("Bit Energy Decision Margin (Normalized)", color="#94a3b8")
    axs[0, 1].set_ylabel("Bit Count", color="#94a3b8")

    bars = ["Hard-Decision\n(Exact CRC=0)", "Soft-Decision\n(1-Bit Corrected)", "Total Verified\nMode-S Frames"]
    vals = [exact_cnt, corr_cnt, len(frames)]
    axs[1, 0].bar(bars, vals, color=["#38bdf8", "#f59e0b", "#10b981"])
    for i, v in enumerate(vals):
        axs[1, 0].text(i, v + 6, str(v), color="white", ha="center", fontweight="bold")
    axs[1, 0].set_ylim(0, max(vals) * 1.15)
    axs[1, 0].set_title(f"3. CRC-24 Syndrome Recovery Gain (+{summary['recovery_gain_pct']}% Yield)", color="white", fontsize=10.5)
    axs[1, 0].set_ylabel("Decoded Packets", color="#94a3b8")

    axs[1, 1].bar(["DF-11 (56-bit)\nAll-Call Reply", "DF-17/18 (112-bit)\nExtended Squitter"], [df11_cnt, df17_cnt], color=["#a855f7", "#f43f5e"])
    axs[1, 1].text(0, df11_cnt + 5, str(df11_cnt), color="white", ha="center", fontweight="bold")
    axs[1, 1].text(1, df17_cnt + 5, str(df17_cnt), color="white", ha="center", fontweight="bold")
    axs[1, 1].set_ylim(0, max(df11_cnt, df17_cnt) * 1.15)
    axs[1, 1].set_title("4. Decoded Mode-S Downlink Format Distribution", color="white", fontsize=10.5)
    axs[1, 1].set_ylabel("Frame Count", color="#94a3b8")

    fig.suptitle("Mode-S 1090 MHz 2-PPM Demodulation & Soft-Decision CRC-24 Benchmark", color="white", fontsize=13, fontweight="bold")
    fig.tight_layout()
    out_png = Path("results/ppm_crc24_benchmark_dashboard.png")
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Benchmark Complete -> {out_png} | Gain: +{summary['recovery_gain_pct']}%")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
