#!/usr/bin/env python3
"""
曲线对比与差值生成工具（GUI）

功能：
1. 从 test_results 或任意路径加载多个 CSV 曲线并同轴对比
2. 选择任意两条曲线，计算 curve_a - curve_b 的差值并保存新 CSV
"""

import os
import re
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

from data_manager import DataManager


PLOT_FREQ_MIN_HZ = 100.0
# Speaker

# LOWER_LIMIT_POINTS = np.array([
#     [100.0, 0.0],
#     [250.0, 0.0],
#     [350.0, -1.0],
#     [10000.0, -1.0],
# ], dtype=np.float64)

# UPPER_LIMIT_POINTS = np.array([
#     [200.0, -20.0],
#     [350.0, -14.0],
#     [5000.0, -14.0],
#     [6300.0, -20.0],
# ], dtype=np.float64)

# Capture limits (for reference, not strictly enforced)

LOWER_LIMIT_POINTS = np.array([
    [100.0, -10.0],
    [250.0, -10.0],
    [350.0, -10.0],
    [10000.0, -10.0],
], dtype=np.float64)

UPPER_LIMIT_POINTS = np.array([
    [200.0, -20.0],
    [350.0, -20.0],
    [5000.0, -20.0],
    [6300.0, -25.0],
], dtype=np.float64)


class CurveCompareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Curve Compare Tool")
        self.root.geometry("980x720")

        self.data_manager = DataManager(output_dir="./test_results")

        # name -> absolute csv path
        self.curve_files = {}
        self.curve_offsets = {}

        self._build_ui()
        self.refresh_from_test_results()

    def _build_ui(self):
        top = ttk.LabelFrame(self.root, text="1) Curve List", padding=10)
        top.pack(fill="both", expand=True, padx=10, pady=6)

        list_frame = tk.Frame(top)
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            height=16,
            exportselection=False,
            font=("Consolas", 10),
        )
        self.listbox.pack(side="left", fill="both", expand=True)

        sb = tk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        sb.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=sb.set)

        btn_row = tk.Frame(top)
        btn_row.pack(fill="x", pady=8)

        tk.Button(btn_row, text="Refresh test_results", width=22,
                  command=self.refresh_from_test_results).pack(side="left", padx=4)
        tk.Button(btn_row, text="Add CSV Files...", width=18,
                  command=self.add_csv_files).pack(side="left", padx=4)
        tk.Button(btn_row, text="Remove Selected", width=15,
                  command=self.remove_selected_entries).pack(side="left", padx=4)
        tk.Button(btn_row, text="Plot Selected Curves", width=20,
                  bg="#1f6feb", fg="white", command=self.plot_selected_curves).pack(side="left", padx=4)
        self.fractional_octave_var = tk.StringVar(value="3")
        ttk.Combobox(
            btn_row,
            textvariable=self.fractional_octave_var,
            values=["3", "6", "12"],
            state="readonly",
            width=6,
        ).pack(side="left", padx=(10, 4))
        tk.Button(btn_row, text="Plot Fractional-Octave Steps", width=28,
                  bg="#bf8700", fg="white", command=self.plot_selected_fractional_octave_curves).pack(side="left", padx=4)
        self.auto_shift_to_limit_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            btn_row,
            text="Auto Shift To Limits",
            variable=self.auto_shift_to_limit_var,
        ).pack(side="left", padx=(8, 4))

        middle = ttk.LabelFrame(self.root, text="2) Subtract Curves (A - B)", padding=10)
        middle.pack(fill="x", padx=10, pady=6)

        tk.Label(middle, text="Curve A (minuend):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.curve_a_var = tk.StringVar()
        self.curve_a_combo = ttk.Combobox(middle, textvariable=self.curve_a_var,
                                          state="readonly", width=58)
        self.curve_a_combo.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        tk.Label(middle, text="Curve B (subtrahend):").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.curve_b_var = tk.StringVar()
        self.curve_b_combo = ttk.Combobox(middle, textvariable=self.curve_b_var,
                                          state="readonly", width=58)
        self.curve_b_combo.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        tk.Button(middle, text="Create A - B And Save", width=24,
                  bg="#2da44e", fg="white", command=self.create_difference_curve).grid(
            row=0, column=2, rowspan=2, padx=10, pady=5
        )

        self.subtract_use_fractional_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            middle,
            text="Preprocess A/B as fractional octave",
            variable=self.subtract_use_fractional_var,
        ).grid(row=2, column=0, sticky="w", padx=5, pady=4)
        self.subtract_fractional_var = tk.StringVar(value="3")
        ttk.Combobox(
            middle,
            textvariable=self.subtract_fractional_var,
            values=["3", "6", "12"],
            state="readonly",
            width=8,
        ).grid(row=2, column=1, sticky="w", padx=5, pady=4)

        manual = ttk.LabelFrame(self.root, text="3) Manual Curve Input", padding=10)
        manual.pack(fill="both", expand=False, padx=10, pady=6)

        tk.Label(manual, text="Curve Name:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.manual_name_var = tk.StringVar(value="manual_curve")
        tk.Entry(manual, textvariable=self.manual_name_var, width=28).grid(row=0, column=1, sticky="w", padx=5, pady=4)

        tk.Label(manual, text="Initial Offset (dB):").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.manual_offset_var = tk.StringVar(value="0")
        tk.Entry(manual, textvariable=self.manual_offset_var, width=12).grid(row=0, column=3, sticky="w", padx=5, pady=4)

        hint = (
            "Paste two rows from external tool, or manually enter frequency/value lists below. "
            "Supported separators: space, comma, tab, newline."
        )
        tk.Label(manual, text=hint, fg="#555555", justify="left").grid(
            row=1, column=0, columnspan=4, sticky="w", padx=5, pady=4
        )

        tk.Label(manual, text="Raw Table Paste:").grid(row=2, column=0, sticky="nw", padx=5, pady=4)
        self.manual_table_text = tk.Text(manual, height=4, width=86, wrap="word")
        self.manual_table_text.grid(row=2, column=1, columnspan=3, sticky="we", padx=5, pady=4)

        tk.Label(manual, text="Frequencies (Hz):").grid(row=3, column=0, sticky="nw", padx=5, pady=4)
        self.manual_freq_text = tk.Text(manual, height=3, width=40, wrap="word")
        self.manual_freq_text.grid(row=3, column=1, sticky="we", padx=5, pady=4)

        tk.Label(manual, text="Magnitudes (dB):").grid(row=3, column=2, sticky="nw", padx=5, pady=4)
        self.manual_mag_text = tk.Text(manual, height=3, width=40, wrap="word")
        self.manual_mag_text.grid(row=3, column=3, sticky="we", padx=5, pady=4)

        tk.Button(manual, text="Create Manual Curve And Save", width=28,
                  bg="#0969da", fg="white", command=self.create_manual_curve).grid(
            row=4, column=3, sticky="e", padx=5, pady=6
        )

        offset_frame = ttk.LabelFrame(self.root, text="4) Curve Offset", padding=10)
        offset_frame.pack(fill="x", padx=10, pady=6)

        tk.Label(offset_frame, text="Curve:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.offset_curve_var = tk.StringVar()
        self.offset_curve_combo = ttk.Combobox(offset_frame, textvariable=self.offset_curve_var,
                                               state="readonly", width=48)
        self.offset_curve_combo.grid(row=0, column=1, sticky="w", padx=5, pady=4)

        tk.Label(offset_frame, text="Shift (dB):").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.offset_value_var = tk.StringVar(value="0")
        tk.Entry(offset_frame, textvariable=self.offset_value_var, width=12).grid(
            row=0, column=3, sticky="w", padx=5, pady=4
        )

        tk.Button(offset_frame, text="Apply Offset", width=14,
                  command=self.apply_curve_offset).grid(row=0, column=4, padx=5, pady=4)
        tk.Button(offset_frame, text="Reset Offset", width=14,
                  command=self.reset_curve_offset).grid(row=0, column=5, padx=5, pady=4)

        bottom = ttk.LabelFrame(self.root, text="5) Output", padding=10)
        bottom.pack(fill="both", expand=False, padx=10, pady=6)

        self.output_text = tk.Text(bottom, height=10, wrap="word")
        self.output_text.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Ready")
        status = tk.Label(self.root, textvariable=self.status_var, anchor="w", bd=1, relief="sunken")
        status.pack(fill="x", side="bottom")

    def _log(self, msg: str):
        self.output_text.insert("end", msg + "\n")
        self.output_text.see("end")

    def _refresh_listbox(self):
        self.listbox.delete(0, "end")
        for name in sorted(self.curve_files.keys()):
            self.listbox.insert("end", name)

        values = sorted(self.curve_files.keys())
        self.curve_a_combo["values"] = values
        self.curve_b_combo["values"] = values
        self.offset_curve_combo["values"] = values

        if values and not self.curve_a_var.get():
            self.curve_a_var.set(values[0])
        if len(values) > 1 and not self.curve_b_var.get():
            self.curve_b_var.set(values[1])
        if values and not self.offset_curve_var.get():
            self.offset_curve_var.set(values[0])

    def refresh_from_test_results(self):
        self.status_var.set("Loading test_results CSV files...")
        self.root.update_idletasks()

        csv_files = self.data_manager.list_csv_files(self.data_manager.output_dir)
        self.curve_files = {}

        for path in csv_files:
            name = os.path.basename(path)
            self.curve_files[name] = os.path.abspath(path)
            self.curve_offsets.setdefault(name, 0.0)

        self._refresh_listbox()
        self._log(f"Loaded {len(self.curve_files)} curves from test_results")
        self.status_var.set("Ready")

    def add_csv_files(self):
        files = filedialog.askopenfilenames(
            title="Select CSV files",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            initialdir=self.data_manager.output_dir,
        )
        if not files:
            return

        added = 0
        for path in files:
            name = os.path.basename(path)
            if name in self.curve_files and self.curve_files[name] != os.path.abspath(path):
                base, ext = os.path.splitext(name)
                i = 2
                while f"{base} ({i}){ext}" in self.curve_files:
                    i += 1
                name = f"{base} ({i}){ext}"

            self.curve_files[name] = os.path.abspath(path)
            self.curve_offsets.setdefault(name, 0.0)
            added += 1

        self._refresh_listbox()
        self._log(f"Added {added} external curve files")

    def remove_selected_entries(self):
        selected = list(self.listbox.curselection())
        if not selected:
            return

        names = [self.listbox.get(i) for i in selected]
        for name in names:
            self.curve_files.pop(name, None)
            self.curve_offsets.pop(name, None)

        self._refresh_listbox()
        self._log(f"Removed {len(names)} entries from list")

    def _load_curve(self, curve_name):
        path = self.curve_files[curve_name]
        freqs, mag = self.data_manager.load_csv_data(path)
        return freqs, mag, path

    def _get_curve_offset(self, curve_name):
        return float(self.curve_offsets.get(curve_name, 0.0))

    def _parse_numeric_sequence(self, text):
        tokens = re.split(r"[\s,;]+", text.strip())
        values = []
        for token in tokens:
            if not token:
                continue
            values.append(float(token))
        return np.array(values, dtype=np.float64)

    def _split_table_line(self, line):
        if "\t" in line:
            return [item.strip() for item in line.split("\t") if item.strip()]
        return [item.strip() for item in re.split(r"\s+", line.strip()) if item.strip()]

    def _parse_manual_table(self, text):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) < 2:
            raise ValueError("Pasted table must contain at least 2 non-empty lines")

        header_tokens = self._split_table_line(lines[0])
        value_tokens = self._split_table_line(lines[1])

        hz_index = None
        for idx, token in enumerate(header_tokens):
            if token.lower() == "hz":
                hz_index = idx
                break

        if hz_index is None:
            raise ValueError("Cannot find Hz column in pasted table")

        frequencies = []
        for token in header_tokens[hz_index + 1:]:
            frequencies.append(float(token))

        value_start = None
        for idx, token in enumerate(value_tokens):
            if token.lower() in {"dbspl", "db", "spl"}:
                value_start = idx + 1
                break

        if value_start is None:
            numeric_tail = []
            for token in value_tokens:
                try:
                    numeric_tail.append(float(token))
                except ValueError:
                    continue
            if len(numeric_tail) < len(frequencies):
                raise ValueError("Cannot locate enough numeric magnitude values in pasted table")
            magnitudes = numeric_tail[-len(frequencies):]
        else:
            magnitudes = [float(token) for token in value_tokens[value_start:value_start + len(frequencies)]]

        if len(frequencies) != len(magnitudes):
            raise ValueError("Frequency count does not match magnitude count")

        return np.array(frequencies, dtype=np.float64), np.array(magnitudes, dtype=np.float64)

    def _sanitize_curve_name(self, name):
        sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
        return sanitized.strip("_") or "manual_curve"

    def _format_curve_label(self, name):
        offset = self._get_curve_offset(name)
        if abs(offset) < 1e-12:
            return name
        return f"{name} ({offset:+.2f} dB)"

    def _generate_fractional_octave_centers(self, fraction, min_freq, max_freq):
        centers = []
        n_start = int(np.floor(fraction * np.log2(max(min_freq, 1e-9) / 1000.0))) - 2
        n_end = int(np.ceil(fraction * np.log2(max_freq / 1000.0))) + 2

        for n in range(n_start, n_end + 1):
            center = 1000.0 * (2.0 ** (n / fraction))
            if min_freq <= center <= max_freq:
                centers.append(center)

        return np.array(sorted(set(centers)), dtype=np.float64)

    def _fractional_octave_average(self, frequencies, magnitudes, fraction):
        valid_mask = (
            np.isfinite(frequencies)
            & np.isfinite(magnitudes)
            & (frequencies > 0)
            & (frequencies >= PLOT_FREQ_MIN_HZ)
        )
        frequencies = frequencies[valid_mask]
        magnitudes = magnitudes[valid_mask]

        if len(frequencies) < 2:
            return np.array([]), np.array([]), np.array([]), np.array([])

        order = np.argsort(frequencies)
        frequencies = frequencies[order]
        magnitudes = magnitudes[order]

        centers = self._generate_fractional_octave_centers(
            fraction,
            float(frequencies[0]),
            float(frequencies[-1]),
        )

        valid_centers = []
        band_lowers = []
        band_uppers = []
        band_values = []
        half_band_ratio = 2.0 ** (1.0 / (2.0 * fraction))

        for center in centers:
            lower = center / half_band_ratio
            upper = center * half_band_ratio
            mask = (frequencies >= lower) & (frequencies < upper)

            if np.any(mask):
                value = float(np.mean(magnitudes[mask]))
            else:
                if lower < frequencies[0] or upper > frequencies[-1]:
                    continue
                value = float(np.interp(center, frequencies, magnitudes))

            valid_centers.append(center)
            band_lowers.append(lower)
            band_uppers.append(upper)
            band_values.append(value)

        if not band_values:
            return np.array([]), np.array([]), np.array([]), np.array([])

        return (
            np.array(band_lowers, dtype=np.float64),
            np.array(band_uppers, dtype=np.float64),
            np.array(band_values, dtype=np.float64),
            np.array(valid_centers, dtype=np.float64),
        )

    def _build_step_series(self, band_lowers, band_uppers, band_values):
        x_values = []
        y_values = []
        for lower, upper, value in zip(band_lowers, band_uppers, band_values):
            x_values.extend([lower, upper])
            y_values.extend([value, value])

        return np.array(x_values, dtype=np.float64), np.array(y_values, dtype=np.float64)

    def _interp_polyline_logx(self, points, target_freqs):
        x = points[:, 0]
        y = points[:, 1]
        valid = (target_freqs >= x[0]) & (target_freqs <= x[-1])
        out = np.full_like(target_freqs, np.nan, dtype=np.float64)
        if np.any(valid):
            out[valid] = np.interp(np.log10(target_freqs[valid]), np.log10(x), y)
        return out

    def _find_best_shift_to_limits(self, freqs, mags, lower_line, upper_line):
        valid = np.isfinite(freqs) & np.isfinite(mags) & np.isfinite(lower_line) & np.isfinite(upper_line)
        if not np.any(valid):
            return 0.0, 0, 0

        y = mags[valid]
        lo = np.minimum(lower_line[valid], upper_line[valid])
        hi = np.maximum(lower_line[valid], upper_line[valid])

        intervals = np.column_stack((lo - y, hi - y))
        events = []
        for start, end in intervals:
            if start > end:
                start, end = end, start
            events.append((start, 1))
            events.append((end, -1))

        events.sort(key=lambda item: (item[0], -item[1]))

        current = 0
        best = -1
        best_start = None
        best_end = None

        for i, (pos, delta) in enumerate(events):
            current += delta
            if i < len(events) - 1:
                next_pos = events[i + 1][0]
                if next_pos > pos and current > best:
                    best = current
                    best_start = pos
                    best_end = next_pos

        if best_start is None or best_end is None:
            shift = float(np.mean(intervals))
            inside = int(np.sum((y + shift >= lo) & (y + shift <= hi)))
            return shift, inside, len(y)

        shift = float((best_start + best_end) / 2.0)
        inside = int(np.sum((y + shift >= lo) & (y + shift <= hi)))
        return shift, inside, len(y)

    def plot_selected_fractional_octave_curves(self):
        selected_idx = self.listbox.curselection()
        if not selected_idx:
            messagebox.showwarning("Warning", "Please select at least one curve")
            return

        try:
            fraction = int(self.fractional_octave_var.get())
        except ValueError:
            messagebox.showerror("Error", "Fractional octave must be 3, 6, or 12")
            return

        selected_names = [self.listbox.get(i) for i in selected_idx]

        plt.figure(figsize=(13, 6), dpi=100)
        plotted_count = 0

        for name in selected_names:
            freqs, mag, _ = self._load_curve(name)
            if len(freqs) == 0:
                self._log(f"Skip empty curve: {name}")
                continue

            shifted_mag = mag + self._get_curve_offset(name)
            band_lowers, band_uppers, band_values, centers = self._fractional_octave_average(
                freqs,
                shifted_mag,
                fraction,
            )
            if len(band_values) == 0:
                self._log(f"Skip curve without valid fractional-octave bands: {name}")
                continue

            lower_line = self._interp_polyline_logx(LOWER_LIMIT_POINTS, centers)
            upper_line = self._interp_polyline_logx(UPPER_LIMIT_POINTS, centers)

            auto_shift = 0.0
            if self.auto_shift_to_limit_var.get():
                auto_shift, inside_count, total_count = self._find_best_shift_to_limits(
                    centers,
                    band_values,
                    lower_line,
                    upper_line,
                )
                band_values = band_values + auto_shift
                self._log(
                    f"Auto-shift {name}: {auto_shift:+.2f} dB, "
                    f"in-limit points {inside_count}/{total_count}"
                )

            step_x, step_y = self._build_step_series(band_lowers, band_uppers, band_values)
            label = self._format_curve_label(name)
            if self.auto_shift_to_limit_var.get() and abs(auto_shift) > 1e-12:
                label = f"{label} [auto {auto_shift:+.2f} dB]"

            plt.plot(step_x, step_y, linewidth=2.0, label=label)
            plt.scatter(centers, band_values, s=14)
            plotted_count += 1

        if plotted_count == 0:
            plt.close()
            messagebox.showwarning("Warning", "No valid fractional-octave data could be plotted")
            return

        plt.xscale("log")
        plt.axhline(y=0, color="k", linestyle="--", linewidth=1, alpha=0.5)
        plt.grid(True, which="both", alpha=0.3)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude (dB)")
        plt.title(f"{1}/{fraction} Octave Step Comparison")

        limit_freqs_lower = np.logspace(np.log10(LOWER_LIMIT_POINTS[0, 0]), np.log10(LOWER_LIMIT_POINTS[-1, 0]), 240)
        limit_vals_lower = self._interp_polyline_logx(LOWER_LIMIT_POINTS, limit_freqs_lower)
        plt.plot(limit_freqs_lower, limit_vals_lower, color="#d1242f", linewidth=2.2, linestyle="--", label="Lower Limit")

        limit_freqs_upper = np.logspace(np.log10(UPPER_LIMIT_POINTS[0, 0]), np.log10(UPPER_LIMIT_POINTS[-1, 0]), 240)
        limit_vals_upper = self._interp_polyline_logx(UPPER_LIMIT_POINTS, limit_freqs_upper)
        plt.plot(limit_freqs_upper, limit_vals_upper, color="#8250df", linewidth=2.2, linestyle="--", label="Upper Limit")

        plt.legend(loc="best", fontsize=9)
        plt.xlim(left=PLOT_FREQ_MIN_HZ)
        plt.tight_layout()
        plt.show()

        self._log(f"Plotted {plotted_count} curves with 1/{fraction} octave step processing")

    def create_manual_curve(self):
        curve_name = self.manual_name_var.get().strip()
        if not curve_name:
            messagebox.showwarning("Warning", "Please enter a curve name")
            return

        try:
            initial_offset = float(self.manual_offset_var.get().strip() or "0")
        except ValueError:
            messagebox.showerror("Error", "Initial offset must be a valid number")
            return

        raw_table = self.manual_table_text.get("1.0", "end").strip()
        freqs_text = self.manual_freq_text.get("1.0", "end").strip()
        mags_text = self.manual_mag_text.get("1.0", "end").strip()

        try:
            if raw_table:
                frequencies, magnitudes = self._parse_manual_table(raw_table)
            else:
                if not freqs_text or not mags_text:
                    raise ValueError("Please paste a raw table or enter both frequency and magnitude lists")
                frequencies = self._parse_numeric_sequence(freqs_text)
                magnitudes = self._parse_numeric_sequence(mags_text)

            if len(frequencies) != len(magnitudes):
                raise ValueError("Frequency count does not match magnitude count")

            if len(frequencies) < 2:
                raise ValueError("At least 2 points are required")

            order = np.argsort(frequencies)
            frequencies = frequencies[order]
            magnitudes = magnitudes[order]
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to parse manual curve:\n{exc}")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = self._sanitize_curve_name(curve_name)
        filename = f"manual_{safe_name}_{timestamp}.csv"

        saved = self.data_manager.save_hardware_response_with_metadata(
            frequencies,
            magnitudes,
            metadata={
                "source": "curve_compare_tool_manual_input",
                "curve_name": curve_name,
                "initial_offset_db": initial_offset,
                "points": int(len(frequencies)),
                "freq_min_hz": float(frequencies[0]),
                "freq_max_hz": float(frequencies[-1]),
            },
            filename=filename,
        )

        if not saved:
            messagebox.showerror("Error", "Failed to save manual curve")
            return

        display_name = os.path.basename(saved)
        self.curve_files[display_name] = os.path.abspath(saved)
        self.curve_offsets[display_name] = initial_offset
        self._refresh_listbox()
        self._log(f"Created manual curve: {display_name} ({len(frequencies)} points)")
        self.status_var.set(f"Created: {display_name}")

    def apply_curve_offset(self):
        curve_name = self.offset_curve_var.get().strip()
        if not curve_name:
            messagebox.showwarning("Warning", "Please choose a curve")
            return

        try:
            offset_db = float(self.offset_value_var.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Shift must be a valid number")
            return

        self.curve_offsets[curve_name] = offset_db
        self._log(f"Applied offset {offset_db:+.2f} dB to {curve_name}")
        self.status_var.set(f"Offset set: {curve_name} {offset_db:+.2f} dB")

    def reset_curve_offset(self):
        curve_name = self.offset_curve_var.get().strip()
        if not curve_name:
            messagebox.showwarning("Warning", "Please choose a curve")
            return

        self.curve_offsets[curve_name] = 0.0
        self.offset_value_var.set("0")
        self._log(f"Reset offset for {curve_name}")
        self.status_var.set(f"Offset reset: {curve_name}")

    def plot_selected_curves(self):
        selected_idx = self.listbox.curselection()
        if not selected_idx:
            messagebox.showwarning("Warning", "Please select at least one curve")
            return

        selected_names = [self.listbox.get(i) for i in selected_idx]

        plt.figure(figsize=(12, 6), dpi=100)
        for name in selected_names:
            freqs, mag, _ = self._load_curve(name)
            if len(freqs) == 0:
                self._log(f"Skip empty curve: {name}")
                continue
            shifted_mag = mag + self._get_curve_offset(name)
            plt.semilogx(freqs, shifted_mag, linewidth=1.8, label=self._format_curve_label(name))

        plt.axhline(y=0, color="k", linestyle="--", linewidth=1, alpha=0.5)
        plt.grid(True, which="both", alpha=0.3)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude (dB)")
        plt.title("Multi-Curve Comparison")
        plt.legend(loc="best", fontsize=9)
        plt.xlim(left=PLOT_FREQ_MIN_HZ)
        plt.tight_layout()
        plt.show()

        self._log(f"Plotted {len(selected_names)} selected curves")

    def _align_for_subtraction(self, f1, m1, f2, m2):
        # 使用曲线A的频点作为基准，在两者重叠频段内进行插值对齐
        low = max(float(np.min(f1)), float(np.min(f2)))
        high = min(float(np.max(f1)), float(np.max(f2)))

        if low >= high:
            return np.array([]), np.array([]), np.array([])

        mask = (f1 >= low) & (f1 <= high)
        target_f = f1[mask]
        if len(target_f) == 0:
            return np.array([]), np.array([]), np.array([])

        m1_target = m1[mask]
        m2_interp = np.interp(target_f, f2, m2)
        return target_f, m1_target, m2_interp

    def _prepare_curve_for_subtraction(self, freqs, mags):
        if not self.subtract_use_fractional_var.get():
            return freqs, mags, None

        try:
            fraction = int(self.subtract_fractional_var.get())
        except ValueError:
            raise ValueError("Fractional octave must be 3, 6, or 12")

        _, _, band_values, centers = self._fractional_octave_average(freqs, mags, fraction)
        if len(centers) < 2:
            raise ValueError("Not enough fractional-octave points for subtraction")

        return centers, band_values, fraction

    def create_difference_curve(self):
        curve_a = self.curve_a_var.get().strip()
        curve_b = self.curve_b_var.get().strip()

        if not curve_a or not curve_b:
            messagebox.showwarning("Warning", "Please choose both curve A and curve B")
            return

        if curve_a == curve_b:
            messagebox.showwarning("Warning", "Curve A and Curve B cannot be the same")
            return

        f1, m1, p1 = self._load_curve(curve_a)
        f2, m2, p2 = self._load_curve(curve_b)

        offset_a = self._get_curve_offset(curve_a)
        offset_b = self._get_curve_offset(curve_b)
        m1 = m1 + offset_a
        m2 = m2 + offset_b

        if len(f1) == 0 or len(f2) == 0:
            messagebox.showerror("Error", "One of the selected curves is empty")
            return

        try:
            f1, m1, subtraction_fraction = self._prepare_curve_for_subtraction(f1, m1)
            f2, m2, subtraction_fraction_b = self._prepare_curve_for_subtraction(f2, m2)
            if subtraction_fraction != subtraction_fraction_b:
                subtraction_fraction = subtraction_fraction or subtraction_fraction_b
        except Exception as exc:
            messagebox.showerror("Error", f"Fractional-octave preprocessing failed:\n{exc}")
            return

        target_f, m1_target, m2_interp = self._align_for_subtraction(f1, m1, f2, m2)
        if len(target_f) == 0:
            messagebox.showerror("Error", "The two curves do not have overlapping frequency range")
            return

        diff = m1_target - m2_interp

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name_a = os.path.splitext(os.path.basename(curve_a))[0]
        name_b = os.path.splitext(os.path.basename(curve_b))[0]
        save_name = f"diff_{name_a}_minus_{name_b}_{timestamp}.csv"

        saved = self.data_manager.save_hardware_response_with_metadata(
            target_f,
            diff,
            metadata={
                "source": "curve_compare_tool",
                "operation": "A - B",
                "curve_a": curve_a,
                "curve_b": curve_b,
                "curve_a_offset_db": offset_a,
                "curve_b_offset_db": offset_b,
                "fractional_preprocess": bool(self.subtract_use_fractional_var.get()),
                "fractional_octave": int(subtraction_fraction) if subtraction_fraction else None,
                "curve_a_path": p1,
                "curve_b_path": p2,
                "points": int(len(target_f)),
                "freq_min_hz": float(target_f[0]),
                "freq_max_hz": float(target_f[-1]),
            },
            filename=save_name,
        )

        if not saved:
            messagebox.showerror("Error", "Failed to save difference curve")
            return

        new_name = os.path.basename(saved)
        self.curve_files[new_name] = os.path.abspath(saved)
        self._refresh_listbox()

        plt.figure(figsize=(12, 6), dpi=100)
        plt.semilogx(
            target_f,
            diff,
            color="#2da44e",
            linewidth=2,
            label=f"{self._format_curve_label(curve_a)} - {self._format_curve_label(curve_b)}",
        )
        plt.axhline(y=0, color="k", linestyle="--", linewidth=1, alpha=0.5)
        plt.grid(True, which="both", alpha=0.3)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude Difference (dB)")
        title = "Difference Curve (A - B)"
        if subtraction_fraction:
            title = f"Difference Curve (A - B) after 1/{subtraction_fraction} octave"
        plt.title(title)
        plt.legend(loc="best", fontsize=9)
        plt.xlim(left=PLOT_FREQ_MIN_HZ)
        plt.tight_layout()
        plt.show()

        self._log(f"Saved difference curve: {saved}")
        self.status_var.set(f"Saved: {new_name}")
        messagebox.showinfo("Done", f"Difference curve saved:\n{saved}")


def main():
    root = tk.Tk()
    CurveCompareApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
