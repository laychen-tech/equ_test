#!/usr/bin/env python3
"""
命令行版本的音频频响测试工具
用于高级用户和自动化测试

使用方法：
    python cli_test.py -w reference_signal.wav [-o 3] [-s 44100]
    python cli_test.py -w reference_signal.wav --test-wav recorded_signal.wav [-o 3]
    python cli_test.py --help
"""

import argparse
import os
import sys
from datetime import datetime
from audio_manager import AudioManager
from signal_processor import SignalProcessor
from data_manager import DataManager
from visualization import Visualization
from encoding_utils import setup_text_encoding


def main():
    parser = argparse.ArgumentParser(
        description='音频硬件频响测试工具 (命令行版本)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 基本测试
  python cli_test.py -w signal.wav
  
  # 使用1/3倍频分析
  python cli_test.py -w signal.wav -o 3
  
  # 自定义采样率和输出目录
  python cli_test.py -w signal.wav -s 44100 -o 3 -d ./results
  
  # 对比多个结果
  python cli_test.py --compare result1.csv result2.csv result3.csv
        """
    )
    
    # 输入参数
    parser.add_argument('-w', '--wav', type=str,
                       help='参考信号WAV文件路径')

    parser.add_argument('--test-wav', type=str,
                       help='测试结果WAV文件路径（提供后将跳过播放录制，直接计算）')
    
    # 倍频选项
    parser.add_argument('-o', '--octave', type=int, default=3,
                       choices=[0, 3, 6, 12],
                       help='倍频分析: 3=1/3, 6=1/6, 12=1/12, 0=不分析 (默认: 3)')
    
    # 采样率
    parser.add_argument('-s', '--sample-rate', type=int, default=44100,
                       help='采样率 (默认: 44100)')
    
    # 输出目录
    parser.add_argument('-d', '--output-dir', type=str,
                       default='./test_results',
                       help='输出目录 (默认: ./test_results)')
    
    # 对比模式
    parser.add_argument('--compare', nargs='+', type=str,
                       help='对比多个CSV文件')
    
    # 不显示图表
    parser.add_argument('--no-plot', action='store_true',
                       help='不显示图表，仅保存CSV')
    
    # 详细输出
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='显示详细信息')
    
    args = parser.parse_args()
    
    # 检查输入
    if args.compare:
        # 对比模式
        compare_csv_files(args.compare, args.output_dir, args.no_plot, args.verbose)
    elif args.wav and args.test_wav:
        # 双WAV离线模式
        run_test_with_two_wavs(
            args.wav,
            args.test_wav,
            args.octave,
            args.sample_rate,
            args.output_dir,
            args.no_plot,
            args.verbose,
        )
    elif args.wav:
        # 基本测试
        run_test(args.wav, args.octave, args.sample_rate, 
                args.output_dir, args.no_plot, args.verbose)
    else:
        parser.print_help()
        sys.exit(1)


def run_test(wav_file, octave, sample_rate, output_dir, no_plot, verbose):
    """执行单次测试"""
    
    print("=" * 60)
    print("音频硬件频响测试 - 命令行模式")
    print("=" * 60)
    
    # 检查文件存在性
    if not os.path.exists(wav_file):
        print(f"[错误] 文件不存在: {wav_file}")
        sys.exit(1)
    
    # 初始化模块
    audio_manager = AudioManager(sample_rate=sample_rate)
    signal_processor = SignalProcessor(sample_rate=sample_rate)
    data_manager = DataManager(output_dir=output_dir)
    visualization = Visualization()
    
    print(f"\n[1/4] 加载音频文件: {wav_file}")
    reference_audio, sr = audio_manager.load_wav_file(wav_file)
    
    if reference_audio is None:
        print("[错误] 无法加载WAV文件")
        sys.exit(1)
    
    duration = len(reference_audio) / sample_rate
    print(f"      采样率: {sample_rate} Hz")
    print(f"      时长: {duration:.2f} 秒")
    print(f"      样本数: {len(reference_audio)}")
    
    print(f"\n[2/4] 播放和录制音频...")
    recorded_audio = audio_manager.simple_play_sync(
        reference_audio,
        duration=duration + 1.0
    )
    
    if len(recorded_audio) == 0:
        print("[错误] 录制失败")
        sys.exit(1)
    
    print(f"      录制样本数: {len(recorded_audio)}")
    
    print(f"\n[3/4] 计算频响...")
    ref_freqs, ref_mag = signal_processor.compute_frequency_response(
        reference_audio, method='welch'
    )
    print(f"      参考信号频点: {len(ref_freqs)}")
    
    rec_freqs, rec_mag = signal_processor.compute_frequency_response(
        recorded_audio, method='welch'
    )
    print(f"      录制信号频点: {len(rec_freqs)}")
    
    hw_freqs, hw_response = signal_processor.compute_hardware_frequency_response(
        ref_mag, rec_mag, ref_freqs
    )
    
    # 倍频分析
    if octave > 0:
        octave_freqs, octave_response = signal_processor.fractional_octave_band_analysis(
            hw_freqs, hw_response, fraction=octave
        )
        print(f"      倍频分析 (1/{octave}): {len(octave_freqs)} 频带")
        if verbose:
            print("      频带中心频率:")
            for f in octave_freqs[:10]:
                print(f"        {f:.1f} Hz")
            if len(octave_freqs) > 10:
                print(f"        ... ({len(octave_freqs)-10} more)")
    
    print(f"\n[4/4] 保存结果...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    csv_path = data_manager.save_hardware_response_with_metadata(
        hw_freqs, hw_response,
        metadata={
            "timestamp": timestamp,
            "reference_signal_file": os.path.basename(wav_file),
            "fractional_octave": str(octave),
            "sample_rate": sample_rate
        },
        filename=f"hardware_response_{timestamp}.csv"
    )
    
    # 保存图表
    if not no_plot:
        print("      生成图表...")
        
        fig, ax = visualization.plot_hardware_response(
            hw_freqs, hw_response,
            title=f"Hardware Frequency Response ({timestamp})",
            show=False
        )
        
        fig_path = csv_path.replace('.csv', '.png')
        visualization.save_figure(fig, fig_path)
        
        fig2, ax2 = visualization.plot_comparison_before_after(
            ref_freqs, ref_mag, rec_freqs, rec_mag,
            title="Reference Signal Frequency vs Recorded Signal Frequency",
            show=False
        )
        fig2_path = csv_path.replace('.csv', '_comparison.png')
        visualization.save_figure(fig2, fig2_path)
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print(f"结果已保存到: {output_dir}")
    print(f"CSV文件: {os.path.basename(csv_path)}")
    print("=" * 60)


def run_test_with_two_wavs(reference_wav, test_wav, octave, sample_rate, output_dir, no_plot, verbose):
    """使用参考WAV和测试结果WAV直接计算频响（不进行播放录制）"""

    print("=" * 60)
    print("音频硬件频响测试 - 双WAV离线模式")
    print("=" * 60)

    if not os.path.exists(reference_wav):
        print(f"[错误] 参考WAV文件不存在: {reference_wav}")
        sys.exit(1)
    if not os.path.exists(test_wav):
        print(f"[错误] 测试结果WAV文件不存在: {test_wav}")
        sys.exit(1)

    audio_manager = AudioManager(sample_rate=sample_rate)
    signal_processor = SignalProcessor(sample_rate=sample_rate)
    data_manager = DataManager(output_dir=output_dir)
    visualization = Visualization()

    print(f"\n[1/3] 加载参考WAV: {reference_wav}")
    reference_audio, _ = audio_manager.load_wav_file(reference_wav)
    if reference_audio is None:
        print("[错误] 无法加载参考WAV")
        sys.exit(1)

    print(f"[2/3] 加载测试结果WAV: {test_wav}")
    recorded_audio, _ = audio_manager.load_wav_file(test_wav)
    if recorded_audio is None:
        print("[错误] 无法加载测试结果WAV")
        sys.exit(1)

    if verbose:
        print(f"      参考样本数: {len(reference_audio)}")
        print(f"      测试样本数: {len(recorded_audio)}")
        print(f"      采样率: {sample_rate} Hz")

    print("\n[3/3] 计算并保存频响数据...")
    ref_freqs, ref_mag = signal_processor.compute_frequency_response(reference_audio, method='welch')
    rec_freqs, rec_mag = signal_processor.compute_frequency_response(recorded_audio, method='welch')

    # 对齐频率后计算差值，适配不同长度/频点的输入WAV
    hw_freqs, hw_response = signal_processor.compute_response_difference_at_bands(
        ref_freqs, ref_mag, rec_freqs, rec_mag
    )

    if len(hw_freqs) == 0:
        print("[错误] 无法计算硬件频响（频率数据为空）")
        sys.exit(1)

    # 倍频分析
    if octave > 0:
        octave_freqs, octave_response = signal_processor.fractional_octave_band_analysis(
            hw_freqs, hw_response, fraction=octave
        )
        print(f"      倍频分析 (1/{octave}): {len(octave_freqs)} 频带")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = data_manager.save_hardware_response_with_metadata(
        hw_freqs,
        hw_response,
        metadata={
            "timestamp": timestamp,
            "mode": "two_wav_offline",
            "reference_signal_file": os.path.basename(reference_wav),
            "test_signal_file": os.path.basename(test_wav),
            "fractional_octave": str(octave),
            "sample_rate": sample_rate,
        },
        filename=f"hardware_response_from_two_wavs_{timestamp}.csv",
    )

    if not no_plot:
        fig, _ = visualization.plot_hardware_response(
            hw_freqs,
            hw_response,
            title=f"Hardware Frequency Response From Two WAVs ({timestamp})",
            show=False,
        )
        fig_path = csv_path.replace('.csv', '.png')
        visualization.save_figure(fig, fig_path)

        fig2, _ = visualization.plot_comparison_before_after(
            ref_freqs,
            ref_mag,
            rec_freqs,
            rec_mag,
            title="Reference WAV vs Test WAV Frequency Response",
            show=False,
        )
        fig2_path = csv_path.replace('.csv', '_comparison.png')
        visualization.save_figure(fig2, fig2_path)

    print("\n" + "=" * 60)
    print("离线双WAV计算完成！")
    print(f"结果已保存到: {output_dir}")
    print(f"CSV文件: {os.path.basename(csv_path)}")
    print("=" * 60)


def compare_csv_files(csv_files, output_dir, no_plot, verbose):
    """对比多个CSV文件"""
    
    print("=" * 60)
    print("频响数据对比分析")
    print("=" * 60)
    
    data_manager = DataManager(output_dir=output_dir)
    visualization = Visualization()
    
    data_list = []
    
    for csv_file in csv_files:
        if not os.path.exists(csv_file):
            print(f"[警告] 文件不存在: {csv_file}")
            continue
        
        print(f"加载: {csv_file}")
        freqs, mag = data_manager.load_csv_data(csv_file)
        
        if len(freqs) > 0:
            filename = os.path.basename(csv_file)
            data_list.append((freqs, mag, filename))
            print(f"      频点: {len(freqs)}, 频率范围: {freqs[0]:.1f} - {freqs[-1]:.1f} Hz")
        else:
            print(f"      [错误] 加载失败")
    
    if not data_list:
        print("[错误] 没有成功加载任何CSV文件")
        sys.exit(1)
    
    print(f"\n总共加载 {len(data_list)} 个文件")
    
    if not no_plot:
        print("\n生成对比图表...")
        fig, ax = visualization.plot_multi_test_results(
            data_list, title="Hardware Frequency Response Comparison", show=True
        )
    
    print("\n完成！")


if __name__ == "__main__":
    setup_text_encoding()
    main()
