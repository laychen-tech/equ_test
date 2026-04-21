import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')
import numpy as np


class Visualization:
    """可视化模块"""
    
    def __init__(self, dpi=100):
        self.dpi = dpi
        self.colors = plt.cm.tab10(np.linspace(0, 1, 10))
        self.plot_freq_min_hz = 100.0

    def _apply_freq_axis_start(self, ax, *freq_arrays):
        valid_freqs = [arr for arr in freq_arrays if arr is not None and len(arr) > 0]
        if not valid_freqs:
            return

        positive_max_values = [float(np.max(arr)) for arr in valid_freqs if np.max(arr) > 0]
        if not positive_max_values:
            return

        upper = max(positive_max_values)
        lower = self.plot_freq_min_hz
        if upper <= lower:
            upper = lower * 1.01

        ax.set_xlim(left=lower, right=upper)
    
    def plot_frequency_response(self, frequencies, magnitude, title="Frequency Response",
                               xlabel="Frequency (Hz)", ylabel="Magnitude (dB)",
                               log_freq=True, show=True):
        """
        Plot frequency response
        
        Parameters:
        - frequencies: Frequency array
        - magnitude: magnitude array
        - title: Chart title
        - xlabel, ylabel: Axis labels
        - log_freq: Log frequency axis
        - show: Show the plot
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
        self._apply_freq_axis_start(ax, frequencies)
        
        return fig, ax
    
    def plot_multiple_frequency_responses(self, data_list, title="Multiple Frequency Responses",
                                         xlabel="Frequency (Hz)", ylabel="Magnitude (dB)",
                                         log_freq=True, show=True):
        """
        Plot multiple frequency responses
        
        Parameters:
        - data_list: List of tuples, each tuple is (frequencies, magnitude, label) or (frequencies, magnitude)
        - title: Chart title
        - xlabel, ylabel: Axis labels
        - log_freq: Log frequency axis
        - show: Show the plot
        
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
        self._apply_freq_axis_start(ax, *[data[0] for data in data_list if len(data) >= 2])
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_comparison_before_after(self, ref_freqs, ref_mag, rec_freqs, rec_mag,
                                    title="Comparison of Reference and Recorded Signals",
                                    log_freq=True, show=True):
        """
        Plot comparison of reference and recorded signals
        
        Parameters:
        - ref_freqs, ref_mag: Reference signal frequency and magnitude arrays
        - rec_freqs, rec_mag: Recorded signal frequency and magnitude arrays
        - title: Chart title
        - log_freq: Log frequency axis
        - show: Show the plot
        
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
        
        ax.set_xlabel('Frequency (Hz)', fontsize=12)
        ax.set_ylabel('Magnitude (dB)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(fontsize=11)
        self._apply_freq_axis_start(ax, ref_freqs, rec_freqs)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_hardware_response(self, frequencies, hardware_response,
                              title="Hardware Frequency Response",
                              xlabel="Frequency (Hz)", ylabel="Magnitude Difference (dB)",
                              log_freq=True, show=True):
        """
        Plot hardware frequency response
        """
        fig, ax = plt.subplots(figsize=(12, 6), dpi=self.dpi)
        
        if log_freq and len(frequencies) > 0:
            ax.semilogx(frequencies, hardware_response, linewidth=2.5,
                       label='Hardware Frequency Response', color='green', marker='o', markersize=4)
        else:
            ax.plot(frequencies, hardware_response, linewidth=2.5,
                   label='Hardware Frequency Response', color='green', marker='o', markersize=4)
        
        ax.axhline(y=0, color='k', linestyle='--', linewidth=1, alpha=0.5)
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(fontsize=11)
        self._apply_freq_axis_start(ax, frequencies)
        
        plt.tight_layout()
        
        if show:
            plt.show()
        
        return fig, ax
    
    def plot_multi_test_results(self, test_results, title="Comparison of Multiple Test Results for Hardware Frequency Response",
                               log_freq=True, show=True):
        """
        Plot multiple test results for hardware frequency response
        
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
                label = f"Test {idx+1}"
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
        ax.set_xlabel('Frequency (Hz)', fontsize=12)
        ax.set_ylabel('Magnitude Difference (dB)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, which='both', alpha=0.3)
        ax.legend(loc='best', fontsize=10)
        self._apply_freq_axis_start(ax, *[data[0] for data in test_results if len(data) >= 2])
        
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
