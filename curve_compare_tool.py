#!/usr/bin/env python3
"""
曲线对比与差值生成工具（GUI）

功能：
1. 从 test_results 或任意路径加载多个 CSV 曲线并同轴对比
2. 选择任意两条曲线，计算 curve_a - curve_b 的差值并保存新 CSV
"""

import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

from data_manager import DataManager


class CurveCompareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Curve Compare Tool")
        self.root.geometry("980x720")

        self.data_manager = DataManager(output_dir="./test_results")

        # name -> absolute csv path
        self.curve_files = {}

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

        bottom = ttk.LabelFrame(self.root, text="3) Output", padding=10)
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

        if values and not self.curve_a_var.get():
            self.curve_a_var.set(values[0])
        if len(values) > 1 and not self.curve_b_var.get():
            self.curve_b_var.set(values[1])

    def refresh_from_test_results(self):
        self.status_var.set("Loading test_results CSV files...")
        self.root.update_idletasks()

        csv_files = self.data_manager.list_csv_files(self.data_manager.output_dir)
        self.curve_files = {}

        for path in csv_files:
            name = os.path.basename(path)
            self.curve_files[name] = os.path.abspath(path)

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

        self._refresh_listbox()
        self._log(f"Removed {len(names)} entries from list")

    def _load_curve(self, curve_name):
        path = self.curve_files[curve_name]
        freqs, mag = self.data_manager.load_csv_data(path)
        return freqs, mag, path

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
            plt.semilogx(freqs, mag, linewidth=1.8, label=name)

        plt.axhline(y=0, color="k", linestyle="--", linewidth=1, alpha=0.5)
        plt.grid(True, which="both", alpha=0.3)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude (dB)")
        plt.title("Multi-Curve Comparison")
        plt.legend(loc="best", fontsize=9)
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

        if len(f1) == 0 or len(f2) == 0:
            messagebox.showerror("Error", "One of the selected curves is empty")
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
        plt.semilogx(target_f, diff, color="#2da44e", linewidth=2, label=f"{curve_a} - {curve_b}")
        plt.axhline(y=0, color="k", linestyle="--", linewidth=1, alpha=0.5)
        plt.grid(True, which="both", alpha=0.3)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude Difference (dB)")
        plt.title("Difference Curve (A - B)")
        plt.legend(loc="best", fontsize=9)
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
