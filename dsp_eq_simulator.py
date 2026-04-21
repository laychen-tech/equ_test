#!/usr/bin/env python3
"""
从 dsp.ini 解析 EQ 参数，模拟频响曲线并导出为可对比的 CSV。

默认输出两组结果：
- eq2 -> 48kHz
- in_eq -> 16kHz
"""

import argparse
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
from scipy import signal

from data_manager import DataManager
from visualization import Visualization


@dataclass
class EqBand:
    section: str
    index: int
    type_code: int
    freq_hz: float
    q: float
    gain_db: float
    filter_kind: str
    comment: str


def _safe_float(text: str):
    text = text.strip()
    try:
        return float(text)
    except ValueError:
        return None


def parse_dsp_ini(ini_path: str) -> Dict[str, List[EqBand]]:
    """解析 dsp.ini，提取 [eq2] / [in_eq] 的 biquad 参数。"""
    target_sections = {"eq2", "in_eq"}
    section_inputs: Dict[str, Dict[int, float]] = {"eq2": {}, "in_eq": {}}
    section_comments: Dict[str, Dict[int, str]] = {"eq2": {}, "in_eq": {}}

    current_section = ""
    pending_comment = ""

    with open(ini_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue

            if line.startswith("[") and line.endswith("]"):
                current_section = line[1:-1].strip().lower()
                pending_comment = ""
                continue

            if current_section not in target_sections:
                continue

            if line.startswith(";"):
                pending_comment = line[1:].strip()
                continue

            if "=" not in line:
                continue

            key, value_with_comment = line.split("=", 1)
            key = key.strip().lower()
            value_text = value_with_comment.split(";", 1)[0].strip()

            if not key.startswith("input_"):
                continue

            idx_text = key.replace("input_", "", 1)
            if not idx_text.isdigit():
                continue

            idx = int(idx_text)
            value = _safe_float(value_text)
            if value is None:
                continue

            section_inputs[current_section][idx] = value

            # 将最近一条注释绑定到本组第一个参数（type）
            if pending_comment and idx not in section_comments[current_section]:
                section_comments[current_section][idx] = pending_comment
                pending_comment = ""

    result: Dict[str, List[EqBand]] = {"eq2": [], "in_eq": []}

    for section in ["eq2", "in_eq"]:
        inputs = section_inputs[section]
        comments = section_comments[section]

        used = set()
        for idx in sorted(inputs.keys()):
            if idx in used:
                continue
            if idx + 1 not in inputs or idx + 2 not in inputs or idx + 3 not in inputs:
                continue

            type_code = int(round(inputs[idx]))
            freq_hz = float(inputs[idx + 1])
            q = float(inputs[idx + 2])
            gain_db = float(inputs[idx + 3])
            comment = comments.get(idx, "")

            kind = infer_filter_kind(type_code, freq_hz, q, gain_db, comment)
            band = EqBand(
                section=section,
                index=idx,
                type_code=type_code,
                freq_hz=freq_hz,
                q=q,
                gain_db=gain_db,
                filter_kind=kind,
                comment=comment,
            )
            result[section].append(band)
            used.update({idx, idx + 1, idx + 2, idx + 3})

    return result


def infer_filter_kind(type_code: int, freq_hz: float, q: float, gain_db: float, comment: str) -> str:
    """根据 type_code 和注释推断滤波器类型。"""
    text = comment.lower()

    if "high-pass" in text or "high pass" in text or "highpass" in text:
        return "highpass"
    if "high-shelf" in text or "high shelf" in text or "highshelf" in text:
        return "highshelf"
    if "notch" in text or "peaking" in text or "boost" in text or "cut" in text:
        return "peaking"

    if type_code == 5:
        return "highshelf"
    if type_code == 6:
        return "peaking"

    # type_code=0 在不同 DSP 里可能含义不同，这里用参数做兜底判断
    if type_code == 0 and abs(gain_db) < 1e-9 and 0.5 <= q <= 1.2 and freq_hz <= 300:
        return "highpass"

    return "peaking"


def biquad_coefficients(filter_kind: str, fs: int, f0: float, q: float, gain_db: float) -> Tuple[np.ndarray, np.ndarray]:
    """生成 RBJ cookbook biquad 系数。"""
    eps = 1e-9
    f0 = np.clip(f0, eps, fs / 2 - eps)
    q = max(q, 1e-6)

    w0 = 2 * np.pi * f0 / fs
    cos_w0 = np.cos(w0)
    sin_w0 = np.sin(w0)

    if filter_kind == "peaking":
        A = 10 ** (gain_db / 40.0)
        alpha = sin_w0 / (2.0 * q)

        b0 = 1 + alpha * A
        b1 = -2 * cos_w0
        b2 = 1 - alpha * A
        a0 = 1 + alpha / A
        a1 = -2 * cos_w0
        a2 = 1 - alpha / A

    elif filter_kind == "highshelf":
        A = 10 ** (gain_db / 40.0)
        S = max(q, 1e-3)
        alpha = sin_w0 / 2.0 * np.sqrt((A + 1 / A) * (1 / S - 1) + 2)
        sqrt_A = np.sqrt(A)

        b0 = A * ((A + 1) + (A - 1) * cos_w0 + 2 * sqrt_A * alpha)
        b1 = -2 * A * ((A - 1) + (A + 1) * cos_w0)
        b2 = A * ((A + 1) + (A - 1) * cos_w0 - 2 * sqrt_A * alpha)
        a0 = (A + 1) - (A - 1) * cos_w0 + 2 * sqrt_A * alpha
        a1 = 2 * ((A - 1) - (A + 1) * cos_w0)
        a2 = (A + 1) - (A - 1) * cos_w0 - 2 * sqrt_A * alpha

    elif filter_kind == "highpass":
        alpha = sin_w0 / (2.0 * q)

        b0 = (1 + cos_w0) / 2.0
        b1 = -(1 + cos_w0)
        b2 = (1 + cos_w0) / 2.0
        a0 = 1 + alpha
        a1 = -2 * cos_w0
        a2 = 1 - alpha

    else:
        raise ValueError(f"不支持的滤波器类型: {filter_kind}")

    b = np.array([b0, b1, b2], dtype=np.float64) / a0
    a = np.array([1.0, a1 / a0, a2 / a0], dtype=np.float64)
    return b, a


def simulate_eq_curve(bands: List[EqBand], sample_rate: int,
                      min_freq: float = 20.0, max_freq: float = None,
                      points: int = 1200) -> Tuple[np.ndarray, np.ndarray]:
    """按给定 EQ 级联模拟频响曲线。"""
    if max_freq is None:
        max_freq = sample_rate / 2 * 0.98

    max_freq = min(max_freq, sample_rate / 2 * 0.999)
    freqs = np.logspace(np.log10(min_freq), np.log10(max_freq), points)
    w = 2 * np.pi * freqs / sample_rate

    h_total = np.ones_like(freqs, dtype=np.complex128)
    for band in bands:
        b, a = biquad_coefficients(
            filter_kind=band.filter_kind,
            fs=sample_rate,
            f0=band.freq_hz,
            q=band.q,
            gain_db=band.gain_db,
        )
        _, h = signal.freqz(b, a, worN=w)
        h_total *= h

    magnitude_db = 20 * np.log10(np.maximum(np.abs(h_total), 1e-12))
    return freqs, magnitude_db


def save_results(section: str, sample_rate: int, bands: List[EqBand],
                 output_dir: str, no_plot: bool):
    """保存 CSV、metadata 和曲线图。"""
    data_mgr = DataManager(output_dir=output_dir)
    viz = Visualization()

    freqs, mag = simulate_eq_curve(bands, sample_rate=sample_rate)

    filename = f"simulated_{section}_{sample_rate//1000}k.csv"
    csv_path = data_mgr.save_hardware_response_with_metadata(
        freqs,
        mag,
        metadata={
            "source": "dsp_eq_simulator",
            "ini_section": section,
            "sample_rate": sample_rate,
            "band_count": len(bands),
            "bands": [
                {
                    "index": b.index,
                    "type_code": b.type_code,
                    "filter_kind": b.filter_kind,
                    "freq_hz": b.freq_hz,
                    "q": b.q,
                    "gain_db": b.gain_db,
                    "comment": b.comment,
                }
                for b in bands
            ],
        },
        filename=filename,
    )

    if csv_path and not no_plot:
        fig, _ = viz.plot_hardware_response(
            freqs,
            mag,
            title=f"Simulated EQ Curve - {section} @ {sample_rate} Hz",
            ylabel="Magnitude (dB)",
            show=False,
        )
        fig_path = csv_path.replace(".csv", ".png")
        viz.save_figure(fig, fig_path)

    return csv_path


def main():
    parser = argparse.ArgumentParser(description="根据 dsp.ini 生成 EQ 模拟曲线和 CSV")
    parser.add_argument("--ini", type=str, default="dsp.ini", help="dsp.ini 路径")
    parser.add_argument("--output-dir", type=str, default="./test_results", help="输出目录")
    parser.add_argument("--no-plot", action="store_true", help="不生成 PNG 曲线图")

    args = parser.parse_args()

    if not os.path.exists(args.ini):
        raise FileNotFoundError(f"找不到 ini 文件: {args.ini}")

    parsed = parse_dsp_ini(args.ini)

    # 按你的需求固定生成两组：eq2@48k, in_eq@16k
    targets = [
        ("eq2", 48000),
        ("in_eq", 16000),
    ]

    print("=" * 68)
    print("DSP EQ 模拟")
    print("=" * 68)
    print(f"INI 文件: {os.path.abspath(args.ini)}")
    print(f"输出目录: {os.path.abspath(args.output_dir)}")

    for section, fs in targets:
        bands = parsed.get(section, [])
        if not bands:
            print(f"[警告] section [{section}] 未解析到可用 biquad，跳过")
            continue

        print("-" * 68)
        print(f"[{section}] @ {fs} Hz")
        for b in bands:
            print(
                f"  input_{b.index:<2d}  kind={b.filter_kind:<9s} "
                f"f={b.freq_hz:>7.1f}Hz  Q={b.q:>4.3f}  gain={b.gain_db:>6.2f}dB"
            )

        csv_path = save_results(
            section=section,
            sample_rate=fs,
            bands=bands,
            output_dir=args.output_dir,
            no_plot=args.no_plot,
        )
        if csv_path:
            print(f"  -> 已生成: {csv_path}")

    print("=" * 68)
    print("完成：可在 GUI 中使用“加载并对比其他CSV文件”直接对比上述结果。")


if __name__ == "__main__":
    main()
