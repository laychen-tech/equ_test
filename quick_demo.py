#!/usr/bin/env python3
"""
快速测试脚本 - 演示基本功能

这个脚本快速演示核心功能，不需要真实的音频硬件
（使用模拟数据代替实际音频I/O）
"""

import numpy as np
from signal_processor import SignalProcessor
from data_manager import DataManager
from visualization import Visualization
from encoding_utils import setup_text_encoding
import os


def quick_demo():
    """快速演示"""
    
    print("\n" + "="*60)
    print("音频频响测试工具 - 快速演示")
    print("="*60 + "\n")
    
    # 初始化模块
    print("[1/4] 初始化模块...")
    sample_rate = 44100
    signal_proc = SignalProcessor(sample_rate=sample_rate)
    data_mgr = DataManager()
    viz = Visualization()
    print("      ✓ 完成\n")
    
    # 创建模拟数据
    print("[2/4] 创建模拟音频数据...")
    
    # 参考信号：包含多个频率分量
    t = np.linspace(0, 2, sample_rate * 2)
    reference = (
        np.sin(2 * np.pi * 100 * t) +      # 100 Hz
        0.7 * np.sin(2 * np.pi * 1000 * t) +  # 1 kHz
        0.5 * np.sin(2 * np.pi * 5000 * t)    # 5 kHz
    )
    reference = reference.astype(np.float32)
    
    # 模拟硬件"测试"：参考信号经过虚拟硬件（增加噪声和失真）
    # 模拟一个有低频下陷、中频提升的硬件
    noise = 0.1 * np.random.randn(len(reference))
    hardware_effect = np.sin(2 * np.pi * 0.5 * t)  # 低频包络
    recorded = reference * (0.8 + 0.3 * hardware_effect) + noise
    recorded = recorded.astype(np.float32)
    
    print(f"      参考信号: {len(reference)} 样本")
    print(f"      录制信号: {len(recorded)} 样本")
    print("      ✓ 完成\n")
    
    # 计算频响
    print("[3/4] 计算频响...")
    
    ref_freqs, ref_mag = signal_proc.compute_frequency_response(
        reference, method='welch'
    )
    print(f"      参考信号频点: {len(ref_freqs)}")
    
    rec_freqs, rec_mag = signal_proc.compute_frequency_response(
        recorded, method='welch'
    )
    print(f"      录制信号频点: {len(rec_freqs)}")
    
    # 计算硬件频响
    hw_freqs, hw_response = signal_proc.compute_hardware_frequency_response(
        ref_mag, rec_mag, ref_freqs
    )
    print(f"      硬件频响频点: {len(hw_freqs)}")
    
    # 1/3倍频分析
    oct3_freqs, oct3_response = signal_proc.fractional_octave_band_analysis(
        hw_freqs, hw_response, fraction=3
    )
    print(f"      1/3倍频频带: {len(oct3_freqs)}")
    print("      ✓ 完成\n")
    
    # 保存结果
    print("[4/4] 生成输出...")
    
    csv_path = data_mgr.save_hardware_response_with_metadata(
        hw_freqs,
        hw_response,
        metadata={
            "demo": "quick_demo",
            "sample_rate": sample_rate,
            "description": "Simulated hardware frequency response"
        }
    )
    print(f"      CSV保存到: {csv_path}")
    
    # 生成图表
    print("\n      生成图表...")
    
    # 图1: 对比参考和录制信号
    viz.plot_comparison_before_after(
        ref_freqs, ref_mag,
        rec_freqs, rec_mag,
        title="Reference Signal Frequency vs Recorded Signal Frequency",
        show=True
    )
    
    # 图2: 硬件频响
    viz.plot_hardware_response(
        hw_freqs, hw_response,
        title="Hardware Frequency Response",
        show=True
    )
    
    print("      ✓ 完成\n")
    
    print("="*60)
    print("演示完成！")
    print("="*60)
    print(f"\n结果保存到: test_results/")
    print(f"CSV文件: {os.path.basename(csv_path)}")
    print("\n如要进行真实测试，请运行:")
    print("  python main.py          # GUI模式")
    print("  python cli_test.py -w speech.wav  # 命令行模式")


if __name__ == "__main__":
    setup_text_encoding()
    quick_demo()
