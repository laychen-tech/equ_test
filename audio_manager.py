import sounddevice as sd
from scipy.io import wavfile
import numpy as np
from threading import Thread, Event
import queue


class AudioManager:
    """音频输入输出管理器"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.is_recording = False
        self.audio_data = None
        self.recording_queue = queue.Queue()
        
    def get_available_devices(self):
        """获取可用的音频设备"""
        devices = sd.query_devices()
        return devices
    
    def get_speaker_device_id(self):
        """获取默认speaker设备ID"""
        try:
            info = sd.query_devices(kind='output')
            return info[0] if isinstance(info, tuple) else sd.default.device[1]
        except:
            return sd.default.device[1]
    
    def get_mic_device_id(self):
        """获取默认Mic设备ID"""
        try:
            info = sd.query_devices(kind='input')
            return info[0] if isinstance(info, tuple) else sd.default.device[0]
        except:
            return sd.default.device[0]

    def get_device_name(self, device_id, kind=None):
        """根据设备ID获取设备名称"""
        try:
            if device_id is None or int(device_id) < 0:
                if kind is not None:
                    info = sd.query_devices(kind=kind)
                    if isinstance(info, dict):
                        return info.get('name', 'Unknown Device')
                return 'Unknown Device'

            info = sd.query_devices(int(device_id))
            if isinstance(info, dict):
                return info.get('name', f'Device {device_id}')
        except Exception:
            pass
        return f'Device {device_id}'

    def get_current_device_info(self):
        """获取当前播放和录音设备信息"""
        speaker_id = self.get_speaker_device_id()
        mic_id = self.get_mic_device_id()
        return {
            'speaker_id': speaker_id,
            'speaker_name': self.get_device_name(speaker_id, kind='output'),
            'mic_id': mic_id,
            'mic_name': self.get_device_name(mic_id, kind='input'),
        }
    
    def load_wav_file(self, file_path):
        """加载WAV文件"""
        try:
            sr, data = wavfile.read(file_path)
            # 转换为float32，范围在-1到1之间
            if data.dtype != np.float32:
                if np.issubdtype(data.dtype, np.integer):
                    data = data.astype(np.float32) / (np.iinfo(data.dtype).max + 1)
            
            # 如果样本率不匹配，需要重采样
            if sr != self.sample_rate:
                from scipy.signal import resample
                num_samples = int(len(data) * self.sample_rate / sr)
                data = resample(data, num_samples)
                sr = self.sample_rate
            
            # 如果是立体声，转换为单声道
            if len(data.shape) > 1:
                data = np.mean(data, axis=1)
            
            return data, sr
        except Exception as e:
            print(f"加载WAV文件失败: {e}")
            return None, None
    
    def play_and_record_simultaneous(self, audio_data, speaker_device=None, mic_device=None, duration=None):
        """
        同时播放和录制音频
        
        Parameters:
        - audio_data: 要播放的音频数据
        - speaker_device: speaker设备ID
        - mic_device: 麦克风设备ID
        - duration: 录制时长（秒），如果为None则根据播放信号长度确定
        
        Returns:
        - recorded_data: 录制的音频数据
        """
        if speaker_device is None:
            speaker_device = self.get_speaker_device_id()
        if mic_device is None:
            mic_device = self.get_mic_device_id()
        
        # 计算需要录制的样本数
        if duration is None:
            num_samples = len(audio_data)
        else:
            num_samples = int(duration * self.sample_rate)
        
        recorded_data = []
        stop_event = Event()
        
        def record_thread(recording_queue):
            """录制线程"""
            try:
                with sd.InputStream(device=mic_device, samplerate=self.sample_rate, 
                                   channels=1, blocksize=4096):
                    frames = 0
                    while frames < num_samples and not stop_event.is_set():
                        chunk_size = min(4096, num_samples - frames)
                        data = sd.rec(chunk_size, samplerate=self.sample_rate, 
                                     device=mic_device, channels=1, blocking=True)
                        recording_queue.put(data)
                        frames += len(data)
            except Exception as e:
                print(f"录制错误: {e}")
        
        # 启动录制线程
        rec_thread = Thread(target=record_thread, args=(self.recording_queue,))
        rec_thread.daemon = True
        rec_thread.start()
        
        try:
            # 播放音频
            print(f"播放音频 ({len(audio_data) / self.sample_rate:.2f}s)...")
            sd.play(audio_data, samplerate=self.sample_rate, device=speaker_device)
            sd.wait()
            print("播放完成")
        except Exception as e:
            print(f"播放错误: {e}")
        finally:
            stop_event.set()
            rec_thread.join(timeout=2)
        
        # 从队列中取出录制的数据
        while not self.recording_queue.empty():
            recorded_data.append(self.recording_queue.get())
        
        if recorded_data:
            recorded_audio = np.vstack(recorded_data).flatten()
            return recorded_audio[:num_samples]
        return np.array([])
    
    def simple_play_sync(self, audio_data, duration=None, speaker_device=None):
        """简单的同步播放和录制"""
        if speaker_device is None:
            speaker_device = self.get_speaker_device_id()
        
        mic_device = self.get_mic_device_id()
        
        if duration is None:
            duration = len(audio_data) / self.sample_rate + 0.5  # 多等待0.5秒用于录制
        
        num_samples = int(duration * self.sample_rate)
        
        try:
            print(f"开始同时播放和录制 ({duration:.2f}s)...")
            
            # 创建播放缓冲
            playback_data = np.zeros(num_samples, dtype=np.float32)
            playback_data[:len(audio_data)] = audio_data
            
            # 同时进行播放和录制
            recorded = sd.playrec(playback_data, samplerate=self.sample_rate,
                                 channels=1, device=(mic_device, speaker_device))
            sd.wait()
            
            print("录制完成")
            return recorded.flatten()
        except Exception as e:
            print(f"播放/录制错误: {e}")
            return np.array([])
