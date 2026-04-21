#!/usr/bin/env python3
"""
使用示例脚本 - 演示如何使用各个模块

这个脚本展示了几种使用方式：
1. 基本测试
2. 多次连续测试
3. 加载和对比历史数据
4. 自定义信号处理
"""

import numpy as np
import os
from audio_manager import AudioManager
from signal_processor import SignalProcessor
from data_manager import DataManager
from visualization import Visualization
from config import *
from encoding_utils import setup_text_encoding


def example_1_basic_test():
    """示例1：基本的频响测试"""
    print("\n" + "="*60)
    print("示例1：基本的频响测试")
    print("="*60)
    
    # 初始化模块
    audio_mgr = AudioManager(sample_rate=DEFAULT_SAMPLE_RATE)
    signal_proc = SignalProcessor(sample_rate=DEFAULT_SAMPLE_RATE)
    data_mgr = DataManager(output_dir=OUTPUT_DIR)
    viz = Visualization(dpi=PLOT_DPI)
    
    # 加载WAV文件
    wav_file = "reference_signal.wav"  # 需要存在
    if not os.path.exists(wav_file):
        print(f"[提示] 请将语言信号WAV文件放在当前目录，命名为 {wav_file}")
        print("[演示] 创建一个合成的参考信号...")
        reference_audio = np.sin(2 * np.pi * 1000 * np.linspace(0, 2, DEFAULT_SAMPLE_RATE * 2))
        reference_audio = reference_audio.astype(np.float32) * 0.5
    else:
        reference_audio, sr = audio_mgr.load_wav_file(wav_file)
    
    print(f"参考信号长度: {len(reference_audio)} samples ({len(reference_audio)/DEFAULT_SAMPLE_RATE:.2f}s)")
    
    # 播放和录制
    print("播放和录制...")
    recorded_audio = audio_mgr.simple_play_sync(reference_audio)
    
    if len(recorded_audio) > 0:
        # 计算频响
        print("计算频响...")
        ref_freqs, ref_mag = signal_proc.compute_frequency_response(reference_audio)
        rec_freqs, rec_mag = signal_proc.compute_frequency_response(recorded_audio)
        
        # 计算硬件频响
        hw_freqs, hw_response = signal_proc.compute_hardware_frequency_response(
            ref_mag, rec_mag, ref_freqs
        )
        
        # 保存结果
        csv_path = data_mgr.save_hardware_response_with_metadata(
            hw_freqs, hw_response,
            metadata={
                "example": "basic_test",
                "sample_rate": DEFAULT_SAMPLE_RATE
            }
        )
        
        # 显示图表
        viz.plot_hardware_response(hw_freqs, hw_response, show=True)
    else:
        print("[错误] 录制失败")


def example_2_octave_analysis():
    """示例2：进行倍频分析"""
    print("\n" + "="*60)
    print("示例2：倍频分析")
    print("="*60)
    
    signal_proc = SignalProcessor(sample_rate=DEFAULT_SAMPLE_RATE)
    
    # 创建模拟硬件频响
    freqs = np.logspace(1, 4.5, 1000)  # 10Hz到30kHz
    hardware_response = -5 * np.sin(np.log10(freqs) * np.pi)  # 模拟频响曲线
    
    print(f"频率点数: {len(freqs)}")
    print(f"频率范围: {freqs[0]:.1f} - {freqs[-1]:.1f} Hz")
    
    # 进行不同倍频分析
    for octave in [3, 6, 12]:
        band_freqs, band_response = signal_proc.fractional_octave_band_analysis(
            freqs, hardware_response, fraction=octave
        )
        print(f"\n1/{octave}倍频分析:")
        print(f"  频带数: {len(band_freqs)}")
        print(f"  中心频率范围: {band_freqs[0]:.1f} - {band_freqs[-1]:.1f} Hz")
        print(f"  响应范围: {np.nanmin(band_response):.2f} - {np.nanmax(band_response):.2f} dB")


def example_3_multiple_signals():
    """示例3：多个信号对比"""
    print("\n" + "="*60)
    print("示例3：多个频响信号对比")
    print("="*60)
    
    viz = Visualization(dpi=PLOT_DPI)
    
    # 创建模拟数据
    freqs = np.logspace(1, 4.5, 1000)
    
    data_list = []
    for i in range(3):
        # 创建不同的模拟频响
        response = -5 * np.sin(np.log10(freqs) * np.pi + i * np.pi/3) + i * 2
        data_list.append((freqs, response, f"设备 {i+1}"))
    
    print(f"对比 {len(data_list)} 个频响曲线")
    
    # 绘制对比图
    fig, ax = viz.plot_multiple_frequency_responses(
        data_list, 
        title="Multiple Frequency Responses Comparison",
        show=True
    )


def example_4_load_and_compare_csv():
    """示例4：加载和对比CSV文件"""
    print("\n" + "="*60)
    print("示例4：加载和对比CSV文件")
    print("="*60)
    
    data_mgr = DataManager(output_dir=OUTPUT_DIR)
    viz = Visualization(dpi=PLOT_DPI)
    
    # 列出所有CSV文件
    csv_files = data_mgr.list_csv_files()
    
    if len(csv_files) < 2:
        print(f"[提示] 需要至少2个CSV文件进行对比，当前目录有 {len(csv_files)} 个")
        print(f"CSV文件位置: {OUTPUT_DIR}")
    else:
        print(f"找到 {len(csv_files)} 个CSV文件")
        
        # 加载数据
        data_list = data_mgr.load_multiple_csv_files(csv_files[:3])  # 加载前3个
        
        if data_list:
            print(f"成功加载 {len(data_list)} 个文件")
            
            # 显示对比图
            fig, ax = viz.plot_multi_test_results(
                data_list,
                title="Hardware Frequency Response Comparison",
                show=True
            )


def example_5_custom_analysis():
    """示例5：自定义信号处理分析"""
    print("\n" + "="*60)
    print("示例5：自定义信号处理分析")
    print("="*60)
    
    signal_proc = SignalProcessor(sample_rate=DEFAULT_SAMPLE_RATE)
    
    # 创建一个带有噪声的模拟信号
    t = np.linspace(0, 1, DEFAULT_SAMPLE_RATE)
    
    # 多频率分量
    signal = (
        np.sin(2 * np.pi * 100 * t) +    # 100 Hz
        0.5 * np.sin(2 * np.pi * 1000 * t) +  # 1000 Hz
        0.2 * np.sin(2 * np.pi * 5000 * t)    # 5000 Hz
    )
    
    # 添加噪声
    noise = 0.05 * np.random.randn(len(signal))
    signal = signal + noise
    signal = signal.astype(np.float32)
    
    print(f"信号长度: {len(signal)} samples")
    print(f"信号包含: 100Hz, 1kHz, 5kHz 的分量")
    
    # 应用窗函数
    windowed_signal = signal_proc.apply_hann_window(signal)
    
    # 计算频响
    freqs_raw, mag_raw = signal_proc.compute_frequency_response(signal)
    freqs_win, mag_win = signal_proc.compute_frequency_response(windowed_signal)
    
    # 绘制对比
    viz = Visualization(dpi=PLOT_DPI)
    fig, ax = viz.plot_multiple_frequency_responses(
        [(freqs_raw, mag_raw, "原始信号"), (freqs_win, mag_win, "加窗信号")],
        title="Custom Signal Processing Analysis",
        show=True
    )


def example_6_batch_testing():
    """示例6：批量测试（演示用）"""
    print("\n" + "="*60)
    print("示例6：批量连续测试演示")
    print("="*60)
    
    print("这个示例展示如何进行连续多次测试")
    print("在实际使用中，可以循环调用基本测试")
    
    num_tests = 3
    results = []
    
    for test_idx in range(num_tests):
        print(f"\n进行第 {test_idx+1}/{num_tests} 次测试...")
        
        # 创建模拟测试数据
        freqs = np.logspace(1, 4.5, 500)
        response = -5 * np.sin(np.log10(freqs) * np.pi) + test_idx * 1.5
        
        results.append((freqs, response, f"测试 {test_idx+1}"))
    
    # 对比所有测试结果
    print(f"\n对比 {len(results)} 次测试结果...")
    viz = Visualization(dpi=PLOT_DPI)
    fig, ax = viz.plot_multi_test_results(
        results,
        title="Comparison of Multiple Test Results for Hardware Frequency Response",
        show=True
    )


def main():
    """主菜单"""
    print("\n" + "="*60)
    print("音频频响测试工具 - 使用示例")
    print("="*60)
    print("\n可用示例:")
    print("1. 基本的频响测试")
    print("2. 倍频分析")
    print("3. 多个频响信号对比")
    print("4. 加载和对比CSV文件")
    print("5. 自定义信号处理分析")
    print("6. 批量测试演示")
    print("0. 运行所有示例")
    print("q. 退出")
    
    try:
        choice = input("\n请选择 (0-6, q): ").strip().lower()
        
        if choice == '1':
            example_1_basic_test()
        elif choice == '2':
            example_2_octave_analysis()
        elif choice == '3':
            example_3_multiple_signals()
        elif choice == '4':
            example_4_load_and_compare_csv()
        elif choice == '5':
            example_5_custom_analysis()
        elif choice == '6':
            example_6_batch_testing()
        elif choice == '0':
            example_2_octave_analysis()
            example_3_multiple_signals()
            example_5_custom_analysis()
            example_6_batch_testing()
            print("\n所有示例完成！")
        elif choice == 'q':
            print("退出")
        else:
            print("无效选择")
    
    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    setup_text_encoding()
    main()
