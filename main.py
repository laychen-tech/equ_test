import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import numpy as np
from datetime import datetime
from audio_manager import AudioManager
from signal_processor import SignalProcessor
from data_manager import DataManager
from visualization import Visualization


class AudioFrequencyTestApp:
    """音频频响测试主程序GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Audio Frequency Test Tool")
        self.root.geometry("900x750")
        
        # 初始化各个模块
        self.sample_rate = 44100
        self.audio_manager = AudioManager(sample_rate=self.sample_rate)
        self.signal_processor = SignalProcessor(sample_rate=self.sample_rate)
        self.data_manager = DataManager()
        self.visualization = Visualization()
        
        # 存储测试数据
        self.test_history = []
        self.reference_audio = None
        self.recorded_audio = None
        
        # 创建GUI
        self.create_widgets()
    
    def create_widgets(self):
        """创建UI组件"""
        
        # 第一行：文件选择
        frame1 = ttk.LabelFrame(self.root, text="1. 选择标准语言信号 (WAV文件)", padding=10)
        frame1.pack(fill="x", padx=10, pady=5)
        
        self.wav_file_var = tk.StringVar(value="未选择")
        tk.Label(frame1, textvariable=self.wav_file_var, fg="blue", width=60).pack(side="left")
        tk.Button(frame1, text="浏览", command=self.select_wav_file).pack(side="left", padx=5)
        
        # 第二行：分数倍频选择
        frame2 = ttk.LabelFrame(self.root, text="2. 选择分数倍频分析", padding=10)
        frame2.pack(fill="x", padx=10, pady=5)
        
        self.octave_var = tk.StringVar(value="3")
        
        for value, label in [("3", "1/3倍频"), ("6", "1/6倍频"), ("12", "1/12倍频"), ("0", "不进行倍频分析")]:
            tk.Radiobutton(frame2, text=label, variable=self.octave_var, value=value).pack(anchor="w")
        
        # 第三行：测试选项
        frame3 = ttk.LabelFrame(self.root, text="3. 测试设置", padding=10)
        frame3.pack(fill="x", padx=10, pady=5)
        
        tk.Label(frame3, text="样本率 (Hz):").pack(side="left", padx=5)
        self.sample_rate_var = tk.StringVar(value="44100")
        tk.Entry(frame3, textvariable=self.sample_rate_var, width=10).pack(side="left", padx=5)

        # 第四行：当前设备信息
        frame_device = ttk.LabelFrame(self.root, text="4. 当前音频设备", padding=10)
        frame_device.pack(fill="x", padx=10, pady=5)

        self.speaker_device_var = tk.StringVar(value="播放设备: 未获取")
        self.mic_device_var = tk.StringVar(value="录音设备: 未获取")
        tk.Label(frame_device, textvariable=self.speaker_device_var, anchor="w", fg="navy").pack(fill="x", padx=5, pady=2)
        tk.Label(frame_device, textvariable=self.mic_device_var, anchor="w", fg="darkgreen").pack(fill="x", padx=5, pady=2)
        tk.Button(frame_device, text="刷新设备", command=self.refresh_device_display, width=12).pack(anchor="e", padx=5, pady=2)
        
        # 第五行：操作按钮
        frame4 = ttk.LabelFrame(self.root, text="5. 操作", padding=10)
        frame4.pack(fill="x", padx=10, pady=5)
        
        tk.Button(frame4, text="开始测试", command=self.start_test, bg="green",
                 fg="white", font=("Arial", 12, "bold"), width=15).pack(side="left", padx=5)
        tk.Button(frame4, text="显示参考信号", command=self.plot_reference_signal,
                 width=15).pack(side="left", padx=5)
        tk.Button(frame4, text="显示录制信号", command=self.plot_recorded_signal,
                 width=15).pack(side="left", padx=5)
        tk.Button(frame4, text="显示频响对比", command=self.plot_comparison,
                 width=15).pack(side="left", padx=5)
        
        # 第六行：结果查看
        frame5 = ttk.LabelFrame(self.root, text="6. 测试结果", padding=10)
        frame5.pack(fill="both", expand=True, padx=10, pady=5)
        
        tk.Button(frame5, text="查看所有硬件频响结果", command=self.plot_all_tests,
                 bg="blue", fg="white", width=25).pack(pady=5)
        
        tk.Button(frame5, text="加载并对比其他CSV文件", command=self.load_compare_csv,
                 bg="orange", width=25).pack(pady=5)
        
        tk.Button(frame5, text="打开测试结果目录", command=self.open_result_dir,
                 width=25).pack(pady=5)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1,
                             relief="sunken", anchor="w", bg="lightgray")
        status_bar.pack(fill="x", side="bottom")

        self.refresh_device_display()

    def refresh_device_display(self):
        """刷新UI中的播放/录音设备显示"""
        try:
            device_info = self.audio_manager.get_current_device_info()
            self.speaker_device_var.set(
                f"播放设备: {device_info['speaker_name']} (ID: {device_info['speaker_id']})"
            )
            self.mic_device_var.set(
                f"录音设备: {device_info['mic_name']} (ID: {device_info['mic_id']})"
            )
        except Exception as e:
            self.speaker_device_var.set("播放设备: 获取失败")
            self.mic_device_var.set("录音设备: 获取失败")
            self.status_var.set(f"设备信息获取失败: {e}")
    
    def select_wav_file(self):
        """选择WAV文件"""
        file_path = filedialog.askopenfilename(
            title="选择WAV文件",
            filetypes=[("WAV文件", "*.wav"), ("所有文件", "*.*")],
            initialdir="."
        )
        
        if file_path:
            self.wav_file_var.set(file_path)
            self.status_var.set(f"已加载: {os.path.basename(file_path)}")
    
    def start_test(self):
        """开始频响测试"""
        wav_file = self.wav_file_var.get()
        
        if wav_file == "未选择" or not os.path.exists(wav_file):
            messagebox.showerror("错误", "请先选择WAV文件")
            return
        
        # 加载参考音频
        self.status_var.set("正在加载音频文件...")
        self.root.update()
        
        self.reference_audio, sr = self.audio_manager.load_wav_file(wav_file)
        
        if self.reference_audio is None:
            messagebox.showerror("错误", "无法加载WAV文件")
            return
        
        self.status_var.set("正在进行播放和录制...")
        self.root.update()
        
        try:
            self.refresh_device_display()
            device_info = self.audio_manager.get_current_device_info()
            device_text = (
                f"播放设备: {device_info['speaker_name']} (ID: {device_info['speaker_id']}) | "
                f"录音设备: {device_info['mic_name']} (ID: {device_info['mic_id']})"
            )
            self.status_var.set(f"正在进行播放和录制... {device_text}")
            self.root.update()

            # 播放和录制
            self.recorded_audio = self.audio_manager.simple_play_sync(
                self.reference_audio,
                duration=len(self.reference_audio) / self.sample_rate + 1.0
            )
            
            if len(self.recorded_audio) == 0:
                messagebox.showerror("错误", "录制失败，请检查麦克风连接")
                return
            
            self.status_var.set("正在计算频响...")
            self.root.update()
            
            # 计算参考信号的频响
            ref_freqs, ref_mag = self.signal_processor.compute_frequency_response(
                self.reference_audio, method='welch'
            )
            
            # 计算录制信号的频响
            rec_freqs, rec_mag = self.signal_processor.compute_frequency_response(
                self.recorded_audio, method='welch'
            )
            
            # 计算硬件频响
            hw_freqs, hw_response = self.signal_processor.compute_hardware_frequency_response(
                ref_mag, rec_mag, ref_freqs
            )
            
            # 执行倍频分析（如果选择）
            octave_choice = self.octave_var.get()
            octave_data = None
            if octave_choice != "0":
                fraction = int(octave_choice)
                octave_freqs, octave_response = self.signal_processor.fractional_octave_band_analysis(
                    hw_freqs, hw_response, fraction=fraction
                )
                octave_data = (octave_freqs, octave_response)

            # 计算 PESQ（语音质量损耗指标）
            self.status_var.set("正在计算PESQ...")
            self.root.update()
            pesq_result = self.signal_processor.compute_pesq_score(
                self.reference_audio,
                self.recorded_audio
            )
            
            # 保存结果
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            csv_filename = f"hardware_response_{timestamp}.csv"
            csv_path = self.data_manager.save_hardware_response_with_metadata(
                hw_freqs, hw_response,
                metadata={
                    "timestamp": timestamp,
                    "reference_signal_file": os.path.basename(wav_file),
                    "fractional_octave": octave_choice,
                    "sample_rate": self.sample_rate,
                    "pesq": pesq_result
                },
                filename=csv_filename
            )
            
            # 保存和显示图表
            if csv_path:
                fig, ax = self.visualization.plot_hardware_response(
                    hw_freqs, hw_response,
                    title=f"Hardware Frequency Response ({timestamp})",
                    show=False
                )
                
                fig_path = csv_path.replace('.csv', '.png')
                self.visualization.save_figure(fig, fig_path)
                
                # 保存对比图
                fig2, ax2 = self.visualization.plot_comparison_before_after(
                    ref_freqs, ref_mag, rec_freqs, rec_mag,
                    show=False
                )
                fig2_path = csv_path.replace('.csv', '_comparison.png')
                self.visualization.save_figure(fig2, fig2_path)
            
            # 储存到历史记录
            self.test_history.append({
                "timestamp": timestamp,
                "frequencies": hw_freqs,
                "hardware_response": hw_response,
                "reference_signal": os.path.basename(wav_file),
                "csv_path": csv_path,
                "octave_data": octave_data
            })
            
            self.status_var.set("测试完成！")
            if pesq_result.get("status") == "ok":
                pesq_text = f"PESQ(WB): {pesq_result.get('score', 0):.3f}"
            else:
                pesq_text = f"PESQ计算失败: {pesq_result.get('error', '')}"

            messagebox.showinfo(
                "成功",
                f"测试完成！\n{device_text}\n{pesq_text}\n硬件频响已保存到: {csv_path}"
            )
            
        except Exception as e:
            messagebox.showerror("错误", f"测试过程中出错: {str(e)}")
            self.status_var.set("测试失败")
    
    def plot_reference_signal(self):
        """绘制参考信号频响"""
        if self.reference_audio is None or len(self.reference_audio) == 0:
            messagebox.showwarning("警告", "请先加载WAV文件")
            return
        
        freqs, mag = self.signal_processor.compute_frequency_response(
            self.reference_audio, method='welch'
        )
        
        fig, ax = self.visualization.plot_frequency_response(
            freqs, mag, title="参考信号频响", show=True
        )
    
    def plot_recorded_signal(self):
        """绘制录制信号频响"""
        if self.recorded_audio is None or len(self.recorded_audio) == 0:
            messagebox.showwarning("警告", "请先执行测试")
            return
        
        freqs, mag = self.signal_processor.compute_frequency_response(
            self.recorded_audio, method='welch'
        )
        
        fig, ax = self.visualization.plot_frequency_response(
            freqs, mag, title="Recorded Signal Frequency Response", show=True
        )
    
    def plot_comparison(self):
        """绘制参考和录制信号的对比"""
        if self.reference_audio is None or self.recorded_audio is None:
            messagebox.showwarning("警告", "请先执行测试")
            return
        
        ref_freqs, ref_mag = self.signal_processor.compute_frequency_response(
            self.reference_audio, method='welch'
        )
        rec_freqs, rec_mag = self.signal_processor.compute_frequency_response(
            self.recorded_audio, method='welch'
        )
        
        fig, ax = self.visualization.plot_comparison_before_after(
            ref_freqs, ref_mag, rec_freqs, rec_mag, show=True
        )
    
    def plot_all_tests(self):
        """绘制所有测试的硬件频响对比"""
        if len(self.test_history) == 0:
            messagebox.showwarning("警告", "没有测试历史记录")
            return
        
        data_list = []
        for test in self.test_history:
            label = f"{test['timestamp']}"
            data_list.append((test['frequencies'], test['hardware_response'], label))
        
        fig, ax = self.visualization.plot_multi_test_results(
            data_list, title="Comparison of Multiple Test Results for Hardware Frequency Response", show=True
        )
    
    def load_compare_csv(self):
        """加载CSV文件进行对比"""
        files = filedialog.askopenfilenames(
            title="选择CSV文件进行对比",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")],
            initialdir=self.data_manager.output_dir
        )
        
        if not files:
            return
        
        data_list = []
        
        # 添加当前测试的结果
        for test in self.test_history:
            label = f"本次测试 - {test['timestamp']}"
            data_list.append((test['frequencies'], test['hardware_response'], label))
        
        # 添加加载的CSV数据
        for file_path in files:
            try:
                freqs, mag = self.data_manager.load_csv_data(file_path)
                if len(freqs) > 0:
                    label = os.path.basename(file_path)
                    data_list.append((freqs, mag, label))
            except Exception as e:
                messagebox.showwarning("警告", f"加载 {file_path} 失败: {str(e)}")
        
        if data_list:
            fig, ax = self.visualization.plot_multi_test_results(
                data_list, title="Comparison of Multiple Test Results for Hardware Frequency Response", show=True
            )
        else:
            messagebox.showwarning("警告", "没有成功加载任何CSV文件")
    
    def open_result_dir(self):
        """打开测试结果目录"""
        result_dir = os.path.abspath(self.data_manager.output_dir)
        if os.path.exists(result_dir):
            os.startfile(result_dir)
        else:
            messagebox.showinfo("信息", f"结果目录不存在: {result_dir}")


def main():
    root = tk.Tk()
    app = AudioFrequencyTestApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
