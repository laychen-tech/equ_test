"""
配置文件 - 设置程序的默认参数
"""

# ==================== 音频参数 ====================

# 默认采样率 (Hz)
DEFAULT_SAMPLE_RATE = 44100

# 支持的采样率
SUPPORTED_SAMPLE_RATES = [8000, 16000, 22050, 44100, 48000, 96000]

# 音频通道数
AUDIO_CHANNELS = 1  # 单声道

# 录制块大小
RECORD_CHUNK_SIZE = 4096

# ==================== FFT参数 ====================

# FFT窗函数类型
FFT_WINDOW = 'hann'  # 可选: 'hann', 'hamming', 'blackman', 'rectangular'

# FFT方法
FFT_METHOD = 'welch'  # 可选: 'fft', 'welch'

# ==================== 倍频参数 ====================

# 标准倍频程参考频率
REFERENCE_FREQUENCY = 1000

# 标准倍频程中心频率 (ISO 266)
STANDARD_OCTAVE_FREQUENCIES = [
    31.5, 63, 125, 250, 500, 1000, 
    2000, 4000, 8000, 16000
]

# ==================== 信号处理参数 ====================

# 平滑窗口大小
SMOOTHING_WINDOW = 5

# 是否进行平滑处理
APPLY_SMOOTHING = True

# 目标电平 (dB)
TARGET_AUDIO_LEVEL = -20

# ==================== 输出参数 ====================

# 默认输出目录
OUTPUT_DIR = './test_results'

# 是否自动保存图表
AUTO_SAVE_PLOTS = True

# 图表DPI分辨率
PLOT_DPI = 100

# 图表格式
PLOT_FORMAT = 'png'

# ==================== GUI参数 ====================

# 主窗口大小
GUI_WINDOW_WIDTH = 900
GUI_WINDOW_HEIGHT = 750

# 字体设置
GUI_DEFAULT_FONT = ("Arial", 10)
GUI_TITLE_FONT = ("Arial", 14, "bold")
GUI_BUTTON_FONT = ("Arial", 12, "bold")

# ==================== 设备参数 ====================

# 自动选择默认设备
AUTO_SELECT_DEFAULT_DEVICE = True

# 设备超时时间 (秒)
DEVICE_TIMEOUT = 30

# ==================== 日志参数 ====================

# 是否启用详细日志
VERBOSE_LOG = False

# 日志文件路径
LOG_FILE = './test_results/frequency_test.log'

# ==================== 高级参数 ====================

# 频率范围 (Hz)
FREQ_RANGE_MIN = 20
FREQ_RANGE_MAX = 20000

# 使用对数频率轴
USE_LOG_FREQUENCY_AXIS = True

# 批处理模式：连续多次测试之间的延迟 (秒)
BATCH_TEST_DELAY = 2.0

# 是否显示实时频谱
SHOW_REALTIME_SPECTRUM = False
