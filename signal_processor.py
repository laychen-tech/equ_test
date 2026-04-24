import numpy as np
from scipy import signal
from scipy.fft import fft, fftfreq


class SignalProcessor:
    """信号处理和频响分析"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        
    def compute_frequency_response(self, audio_data, method='fft', window='hann'):
        """
        计算频响曲线 (FFT方法)
        
        Parameters:
        - audio_data: 音频数据
        - method: 'fft' 或 'welch'
        - window: 窗函数类型
        
        Returns:
        - frequencies: 频率数组
        - magnitude: 幅度数组 (dB)
        """
        if len(audio_data) == 0:
            return np.array([]), np.array([])
        
        if method == 'welch':
            frequencies, power = signal.welch(audio_data, fs=self.sample_rate,
                                             window=window, nperseg=2048)
            magnitude = 10 * np.log10(power + 1e-10)
        else:  # FFT method
            # 应用窗函数
            windowed = audio_data * signal.get_window(window, len(audio_data))
            
            # FFT
            fft_result = fft(windowed)
            frequencies = fftfreq(len(windowed), 1/self.sample_rate)
            
            # 只取正频率
            positive_freqs_idx = frequencies >= 0
            frequencies = frequencies[positive_freqs_idx]
            
            # 计算幅度谱（dB）
            magnitude = np.abs(fft_result[positive_freqs_idx])
            magnitude = 20 * np.log10(magnitude + 1e-10)
            
            # 归一化
            magnitude = magnitude - np.max(magnitude)
        
        return frequencies, magnitude
    
    def fractional_octave_band_analysis(self, frequencies, magnitude, fraction=3):
        """
        进行分数倍频程分析
        
        Parameters:
        - frequencies: 频率数组
        - magnitude: 幅度数组
        - fraction: 1/3, 1/6, 1/12倍频 (设 fraction=3, 6, 12)
        
        Returns:
        - band_freqs: 各频带的中心频率
        - band_magnitude: 各频带的幅度快照或平均值
        """
        # 标准倍频程的中心频率 (ISO 266)
        reference_freq = 1000
        base_freqs = np.array([31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000])
        
        # 生成分数倍频程的中心频率
        octaves = np.arange(-10, 11)
        band_freqs = reference_freq * np.power(2, octaves / fraction)
        
        # 过滤在有效范围内的频率
        valid_mask = (band_freqs >= frequencies[0]) & (band_freqs <= frequencies[-1])
        band_freqs = band_freqs[valid_mask]
        
        # 计算各频带的平均幅度
        band_magnitude = []
        bandwidth = reference_freq / fraction
        
        for center_freq in band_freqs:
            lower = center_freq / (2 ** (1 / (2 * fraction)))
            upper = center_freq * (2 ** (1 / (2 * fraction)))
            
            # 找到在此频带内的索引
            mask = (frequencies >= lower) & (frequencies <= upper)
            if np.any(mask):
                avg_magnitude = np.mean(magnitude[mask])
                band_magnitude.append(avg_magnitude)
            else:
                band_magnitude.append(np.nan)
        
        return band_freqs, np.array(band_magnitude)
    
    def compute_hardware_frequency_response(self, reference_magnitude, recorded_magnitude,
                                           frequencies, smoothing=True, smoothing_window=5):
        """
        计算硬件频响曲线（参考信号与采集信号的差值）
        
        Parameters:
        - reference_magnitude: 参考信号频响 (dB)
        - recorded_magnitude: 采集信号频响 (dB)
        - frequencies: 频率数组
        - smoothing: 是否进行平滑
        - smoothing_window: 平滑窗口大小
        
        Returns:
        - frequencies: 频率数组
        - hardware_response: 硬件频响 (dB)
        """
        # 确保两个信号长度相同
        min_len = min(len(reference_magnitude), len(recorded_magnitude), len(frequencies))
        
        # 计算差值（硬件频响）
        hardware_response = recorded_magnitude[:min_len] - reference_magnitude[:min_len]
        frequencies = frequencies[:min_len]
        
        # 平滑处理
        if smoothing and min_len > smoothing_window:
            if smoothing_window % 2 == 0:
                smoothing_window += 1
            hardware_response = signal.savgol_filter(hardware_response,
                                                    window_length=smoothing_window,
                                                    polyorder=2)
        
        return frequencies, hardware_response
    
    def compute_response_difference_at_bands(self, ref_freqs, ref_mag, 
                                            rec_freqs, rec_mag):
        """
        在相同频度的位置计算两个频响的差值
        """
        # 使用插值来对齐频率
        if len(ref_freqs) > 1 and len(rec_freqs) > 1:
            # 使用更小的频率数组作为基准
            if len(ref_freqs) <= len(rec_freqs):
                target_freqs = ref_freqs
                interp_mag = np.interp(target_freqs, rec_freqs, rec_mag)
                diff = interp_mag - ref_mag
            else:
                target_freqs = rec_freqs
                interp_mag = np.interp(target_freqs, ref_freqs, ref_mag)
                diff = rec_mag - interp_mag
            
            return target_freqs, diff
        
        return np.array([]), np.array([])
    
    def apply_hann_window(self, audio_data):
        """应用Hann窗"""
        return audio_data * signal.hann(len(audio_data))
    
    def normalize_audio(self, audio_data, target_level=-20):
        """
        归一化音频到目标电平
        
        Parameters:
        - audio_data: 输入音频
        - target_level: 目标电平 (dB)
        
        Returns:
        - normalized_audio: 归一化后的音频
        """
        # 计算RMS
        rms = np.sqrt(np.mean(audio_data ** 2))
        if rms > 0:
            target_linear = 10 ** (target_level / 20)
            scale = target_linear / rms
            return audio_data * scale
        return audio_data

    def compute_pesq_score(self, reference_audio, degraded_audio, target_sr=16000):
        """
        计算 PESQ（默认宽带 WB, 16kHz）。

        Returns:
        - dict: {
            "score": float or None,
            "mode": "wb",
            "sample_rate": int,
            "aligned_samples": int,
            "status": "ok" | "failed",
            "error": str
          }
        """
        result = {
            "score": None,
            "mode": "wb",
            "sample_rate": target_sr,
            "aligned_samples": 0,
            "status": "failed",
            "error": ""
        }

        try:
            from pesq import pesq
        except Exception as e:
            result["error"] = f"pesq库不可用: {e}"
            return result

        try:
            ref = np.asarray(reference_audio, dtype=np.float32).flatten()
            deg = np.asarray(degraded_audio, dtype=np.float32).flatten()

            if len(ref) == 0 or len(deg) == 0:
                result["error"] = "输入音频为空"
                return result

            # 重采样到 PESQ 宽带所需的 16k。
            if self.sample_rate != target_sr:
                gcd = np.gcd(self.sample_rate, target_sr)
                up = target_sr // gcd
                down = self.sample_rate // gcd
                ref = signal.resample_poly(ref, up, down).astype(np.float32)
                deg = signal.resample_poly(deg, up, down).astype(np.float32)

            # 对齐长度，优先取重叠区间。
            min_len = min(len(ref), len(deg))
            if min_len < int(0.25 * target_sr):
                result["error"] = "有效音频太短，无法计算 PESQ"
                return result

            ref = ref[:min_len]
            deg = deg[:min_len]
            result["aligned_samples"] = int(min_len)

            score = float(pesq(target_sr, ref, deg, 'wb'))
            result["score"] = score
            result["status"] = "ok"
            return result
        except Exception as e:
            result["error"] = f"PESQ计算失败: {e}"
            return result
