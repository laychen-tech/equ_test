import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')
import numpy as np


class Visualization:
    """可视化模块"""
    
    def __init__(self, dpi=100):
        self.dpi = dpi
        self.colors = plt.cm.tab10(np.linspace(0, 1, 10))
    
    def plot_frequency_response(self, frequencies, magnitude, title="频率响应",
                               xlabel="频率 (Hz)", ylabel="幅度 (dB)",
                               log_freq=True, show=True):
        """
        绘制频响曲线
        
        Parameters:
        - frequencies: 频率数组
        - magnitude: 幅度数组
        - title: 图表标题
        - xlabel, ylabel: 轴标签
        - log_freq: 是否使用对数频率轴
        - show: 是否显示图表
        """
        fig, ax = plt.subplots(figsize=(12, 6), dpi=self.dpi)
        
        if log_freq and len(frequencies) > 0:
            ax.semilogx(frequencies, magnitude, linewidth=2, label=title)
        else:
            ax.plot(frequencies, magnitude, linewidth=2, label=title)
        
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend()
        
        return fig, ax
    
    def plot_multiple_frequency_responses(self, data_list, title="频率响应对比",
                                         xlabel="频率 (Hz)", ylabel="幅度 (dB)",
                                         log_freq=True, show=True):
        """
        在同一图表上绘制多条频响曲线
        
        Parameters:
        - data_list: 列表，每项为 (frequencies, magnitude, label) 或 (frequencies, magnitude)
        - title: 图表标题
        - xlabel, ylabel: 轴标签
        - log_freq: 是否使用对数频率轴
        - show: 是否显示图表
        
        Returns:
        - fig, ax: matplotlib figure and axes
        """
        fig, ax = plt.subplots(figsize=(14, 7), dpi=self.dpi)
        
        for idx, data in enumerate(data_list):
            if len(data) == 3:
                frequencies, magnitude, label = data
            elif len(data) == 2:
                frequencies, magnitude = data
                label = f"信号 {idx+1}"
            else:
                continue
            
            color = self.colors[idx % len(self.colors)]
            
            if log_freq and len(frequencies) > 0:
                ax.semilogx(frequencies, magnitude, linewidth=2, label=label,
                           color=color, marker='o', markersize=3, alpha=0.7)
            else:
                ax.plot(frequencies, magnitude, linewidth=2, label=label,
                       color=color, marker='o', markersize=3, alpha=0.7)
        
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(loc='best', fontsize=10)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_comparison_before_after(self, ref_freqs, ref_mag, rec_freqs, rec_mag,
                                    title="播放/录制信号对比",
                                    log_freq=True, show=True):
        """
        对比参考信号和录制信号
        
        Parameters:
        - ref_freqs, ref_mag: 参考信号的频率和幅度
        - rec_freqs, rec_mag: 录制信号的频率和幅度
        - title: 图表标题
        - log_freq: 是否使用对数频率轴
        - show: 是否显示图表
        
        Returns:
        - fig, ax: matplotlib figure and axes
        """
        fig, ax = plt.subplots(figsize=(14, 7), dpi=self.dpi)
        
        if log_freq:
            if len(ref_freqs) > 0:
                ax.semilogx(ref_freqs, ref_mag, linewidth=2, label='参考信号',
                           color='blue', alpha=0.7)
            if len(rec_freqs) > 0:
                ax.semilogx(rec_freqs, rec_mag, linewidth=2, label='录制信号',
                           color='red', alpha=0.7)
        else:
            if len(ref_freqs) > 0:
                ax.plot(ref_freqs, ref_mag, linewidth=2, label='参考信号',
                       color='blue', alpha=0.7)
            if len(rec_freqs) > 0:
                ax.plot(rec_freqs, rec_mag, linewidth=2, label='录制信号',
                       color='red', alpha=0.7)
        
        ax.set_xlabel('频率 (Hz)', fontsize=12)
        ax.set_ylabel('幅度 (dB)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(fontsize=11)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_hardware_response(self, frequencies, hardware_response,
                              title="硬件频响曲线",
                              xlabel="频率 (Hz)", ylabel="幅度差值 (dB)",
                              log_freq=True, show=True):
        """
        绘制硬件频响曲线
        """
        fig, ax = plt.subplots(figsize=(12, 6), dpi=self.dpi)
        
        if log_freq and len(frequencies) > 0:
            ax.semilogx(frequencies, hardware_response, linewidth=2.5,
                       label='硬件频响', color='green', marker='o', markersize=4)
        else:
            ax.plot(frequencies, hardware_response, linewidth=2.5,
                   label='硬件频响', color='green', marker='o', markersize=4)
        
        ax.axhline(y=0, color='k', linestyle='--', linewidth=1, alpha=0.5)
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(fontsize=11)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_multi_test_results(self, test_results, title="多次测试结果对比",
                               log_freq=True, show=True):
        """
        对比多次测试的硬件频响结果
        
        Parameters:
        - test_results: 列表，每项为 (frequencies, hardware_response, label)
        - title: 图表标题
        - log_freq: 是否使用对数频率轴
        - show: 是否显示图表
        
        Returns:
        - fig, ax: matplotlib figure and axes
        """
        fig, ax = plt.subplots(figsize=(14, 7), dpi=self.dpi)
        
        for idx, data in enumerate(test_results):
            if len(data) == 3:
                frequencies, hardware_response, label = data
            elif len(data) == 2:
                frequencies, hardware_response = data
                label = f"测试 {idx+1}"
            else:
                continue
            
            color = self.colors[idx % len(self.colors)]
            
            if log_freq and len(frequencies) > 0:
                ax.semilogx(frequencies, hardware_response, linewidth=2, label=label,
                           color=color, marker='o', markersize=3, alpha=0.7)
            else:
                ax.plot(frequencies, hardware_response, linewidth=2, label=label,
                       color=color, marker='o', markersize=3, alpha=0.7)
        
        ax.axhline(y=0, color='k', linestyle='--', linewidth=1, alpha=0.5)
        ax.set_xlabel('频率 (Hz)', fontsize=12)
        ax.set_ylabel('幅度差值 (dB)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(loc='best', fontsize=10)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def save_figure(self, fig, filepath):
        """保存图表到文件"""
        try:
            fig.savefig(filepath, dpi=self.dpi, bbox_inches='tight')
            print(f"图表已保存到: {filepath}")
        except Exception as e:
            print(f"保存图表失败: {e}")
