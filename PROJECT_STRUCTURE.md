# 项目结构说明

## 文件组织

```
audio_frequency_test/
│
├── 📋 核心程序
│   ├── main.py                    # GUI主程序（推荐用户使用）
│   ├── cli_test.py               # 命令行版本（高级用户）
│   ├── example_usage.py           # 交互式使用示例
│   └── check_env.py               # 环境检查工具
│
├── 🔧 功能模块
│   ├── audio_manager.py           # 音频I/O管理
│   ├── signal_processor.py        # 信号处理和FFT分析
│   ├── data_manager.py            # CSV数据保存/加载
│   ├── visualization.py           # matplotlib可视化
│   └── config.py                  # 全局配置参数
│
├── 📚 文档
│   ├── README.md                  # 完整文档
│   ├── QUICKSTART.md              # 快速开始指南
│   ├── PROJECT_STRUCTURE.md       # 本文件
│   └── requirements.txt           # pip依赖
│
└── 📁 测试结果目录（自动创建）
    └── test_results/
        ├── hardware_response_*.csv
        ├── hardware_response_*_metadata.json
        ├── hardware_response_*.png
        └── ...
```

## 模块详细说明

### audio_manager.py
**功能**：管理音频输入输出

**主要类**：
- `AudioManager`: 音频管理器

**主要方法**：
```python
# 加载WAV文件
audio_data, sample_rate = manager.load_wav_file("speech.wav")

# 播放和录制
recorded = manager.simple_play_sync(audio_data)

# 获取设备信息
speaker_id = manager.get_speaker_device_id()
mic_id = manager.get_mic_device_id()
```

**依赖**：
- sounddevice（音频I/O）
- scipy.io.wavfile（WAV读取）
- numpy（数据处理）

---

### signal_processor.py
**功能**：信号处理和频响分析

**主要类**：
- `SignalProcessor`: 信号处理器

**主要方法**：
```python
# 计算频响
freqs, magnitude = processor.compute_frequency_response(
    audio_data, 
    method='welch'  # or 'fft'
)

# 倍频分析
band_freqs, band_mag = processor.fractional_octave_band_analysis(
    frequencies, 
    magnitude,
    fraction=3  # 1/3倍频
)

# 硬件频响计算
hw_freqs, hw_response = processor.compute_hardware_frequency_response(
    reference_magnitude,
    recorded_magnitude,
    frequencies,
    smoothing=True
)
```

**支持的功能**：
- FFT和Welch方法
- 窗函数应用（Hann、Hamming等）
- 1/3、1/6、1/12倍频分析
- 音频归一化
- 平滑处理

**依赖**：
- scipy.signal（信号处理）
- scipy.fft（快速傅里叶变换）
- numpy（数值计算）

---

### data_manager.py
**功能**：CSV数据文件管理

**主要类**：
- `DataManager`: 数据管理器

**主要方法**：
```python
# 保存频响到CSV
path = manager.save_frequency_response_csv(
    frequencies, 
    magnitude,
    filename="test1.csv"
)

# 保存包含元数据的结果
path = manager.save_hardware_response_with_metadata(
    frequencies,
    hardware_response,
    metadata={...}
)

# 加载CSV文件
freqs, mag = manager.load_csv_data("test1.csv")

# 加载多个CSV文件
results = manager.load_multiple_csv_files(
    ["test1.csv", "test2.csv"]
)

# 列出所有CSV文件
csv_files = manager.list_csv_files("./test_results")

# 导出测试总结
manager.export_test_summary(test_results)
```

**文件格式**：
- CSV：频率和幅度
- JSON：元数据（时间戳、参数等）

**依赖**：
- csv（CSV写入）
- json（元数据）
- os（文件操作）
- datetime（时间戳）

---

### visualization.py
**功能**：数据可视化和图表生成

**主要类**：
- `Visualization`: 可视化器

**主要方法**：
```python
# 单条曲线
fig, ax = viz.plot_frequency_response(
    frequencies,
    magnitude,
    title="Frequency Response",
    log_freq=True
)

# 多条曲线对比
fig, ax = viz.plot_multiple_frequency_responses(
    [(freq1, mag1, "Label1"), (freq2, mag2, "Label2")],
    show=True
)

# 参考/录制对比
fig, ax = viz.plot_comparison_before_after(
    ref_freqs, ref_mag,
    rec_freqs, rec_mag
)

# 硬件频响
fig, ax = viz.plot_hardware_response(
    frequencies,
    hardware_response
)

# 多次测试对比
fig, ax = viz.plot_multi_test_results(
    test_results_list
)

# 保存图表
viz.save_figure(fig, "output.png")
```

**特性**：
- 对数/线性频率轴
- 自动颜色管理
- 网格和标签
- PNG/PDF导出

**依赖**：
- matplotlib（绘图）
- numpy（数据）

---

### config.py
**功能**：全局配置参数

**主要配置项**：
```python
# 音频参数
DEFAULT_SAMPLE_RATE = 44100
AUDIO_CHANNELS = 1  # 单声道

# 信号处理
FFT_WINDOW = 'hann'
FFT_METHOD = 'welch'
SMOOTHING_WINDOW = 5

# 输出
OUTPUT_DIR = './test_results'
PLOT_DPI = 100

# GUI
GUI_WINDOW_WIDTH = 900
GUI_WINDOW_HEIGHT = 750
```

**修改方式**：
直接编辑 config.py 文件中的值即可。

---

### main.py
**功能**：GUI主程序

**基本用法**：
```bash
python main.py
```

**功能面板**：
1. 选择WAV文件
2. 选择倍频分析方式
3. 设置采样率
4. 开始测试
5. 查看各种图表
6. 对比多个结果

**特性**：
- 图形化界面
- 文件浏览器集成
- 实时进度更新
- 图表即时显示
- 历史数据加载对比

---

### cli_test.py
**功能**：命令行工具（高级用户）

**基本用法**：
```bash
# 基本测试
python cli_test.py -w signal.wav-o 3

# 查看帮助
python cli_test.py --help

# 对比多个文件
python cli_test.py --compare test1.csv test2.csv
```

**命令行选项**：
```
-w, --wav             输入WAV文件路径
-o, --octave          倍频选项 (0/3/6/12)
-s, --sample-rate     采样率 (默认44100)
-d, --output-dir      输出目录
--compare             对比模式，指定CSV文件列表
--no-plot             只保存数据，不显示图表
-v, --verbose         详细输出
--help                显示帮助
```

---

## 数据流图

```
┌──────────────────┐
│  WAV文件         │
│  (参考信号)      │
└────────┬─────────┘
         │ load_wav_file()
         ▼
    ┌────────────────────┐
    │  AudioManager      │
    │  (音频I/O)        │
    └────────┬───────────┘
             │ play_and_record()
             ▼
    ┌─────────────────────────┐
    │  麦克风採集            │
    │  (录制信号)           │
    └────────┬────────────────┘
             │
    ┌────────▼──────────┐      ┌─────────────────┐
    │ 参考信号          │      │  录制信号       │
    └────────┬──────────┘      └────────┬────────┘
             │                         │
             └──────────┬──────────────┘
                        │ compute_frequency_response()
                        ▼
             ┌─────────────────────┐
             │ SignalProcessor     │
             │ (FFT分析)          │
             └──────────┬──────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
    ┌─────────┐  ┌────────────────────┐  ┌─────────┐
    │ 参考    │  │ 计算硬件频响      │  │ 倍频    │
    │ 频响    │  │ (差值)            │  │ 分析    │
    └────┬────┘  └────────┬─────────┘  └────┬────┘
         │                 │                 │
         └─────────┬───────┴─────────────────┘
                   │ save_hardware_response_with_metadata()
                   ▼
        ┌──────────────────────┐
        │ DataManager          │
        │ (保存CSV和JSON)     │
        └──────────┬───────────┘
                   │
        ┌──────────▼──────────┐
        │ test_results/       │
        ├─ *.csv             │
        ├─ *.json            │
        └─ *.png             │
        
        ▼ 同时进行
    ┌──────────────────┐
    │ Visualization    │
    │ (绘制图表)      │
    └──────────┬───────┘
               │
        ┌──────▼───────────────────┐
        │ GUI / matplotlib窗口    │
        └──────────────────────────┘
```

## 类和函数关系

### AudioManager
```
AudioManager
├── load_wav_file(path)
├── get_speaker_device_id()
├── get_mic_device_id()
├── play_and_record_simultaneous(data)
└── simple_play_sync(data, duration)
```

### SignalProcessor
```
SignalProcessor
├── compute_frequency_response(audio, method)
├── fractional_octave_band_analysis(freqs, mag, fraction)
├── compute_hardware_frequency_response(ref_mag, rec_mag, freqs)
├── compute_response_difference_at_bands(...)
├── apply_hann_window(audio)
└── normalize_audio(audio, target_level)
```

### DataManager
```
DataManager
├── save_frequency_response_csv(freqs, mag)
├── save_hardware_response_with_metadata(freqs, response, metadata)
├── load_csv_data(filepath)
├── load_multiple_csv_files(filepaths)
├── list_csv_files(directory)
└── export_test_summary(test_results)
```

### Visualization
```
Visualization
├── plot_frequency_response(freqs, mag, ...)
├── plot_multiple_frequency_responses(data_list, ...)
├── plot_comparison_before_after(ref_freqs, ref_mag, rec_freqs, rec_mag)
├── plot_hardware_response(freqs, hw_response, ...)
├── plot_multi_test_results(test_results, ...)
└── save_figure(fig, filepath)
```

### AudioFrequencyTestApp (main.py中的GUI类)
```
AudioFrequencyTestApp
├── create_widgets()
├── select_wav_file()
├── start_test()
├── plot_reference_signal()
├── plot_recorded_signal()
├── plot_comparison()
├── plot_all_tests()
├── load_compare_csv()
└── open_result_dir()
```

## 典型使用流程

### GUI使用流程
```
1. python main.py
2. 选择 WAV 文件
3. 选择倍频分析
4. 点击"开始测试"
   └─ 加载音频
   └─ 播放和录制
   └─ 计算频响
   └─ 保存 CSV
   └─ 生成图表
5. 查看结果
6. 进行对比分析
```

### CLI使用流程
```
1. python cli_test.py -w signal.wav -o 3
   └─ 加载音频
   └─ 播放和录制
   └─ 计算频响和1/3倍频
   └─ 保存结果
   └─ 显示图表
```

### 批处理使用流程
```
1. 制作多个含有不同参频数据的 WAV
2. 循环调用 cli_test.py 进行多次测试
3. 使用 load_compare_csv() 對比所有結果
4. 生成综合分析报告
```

## 扩展和定制

### 添加新的分析方法
编辑 `signal_processor.py`，添加新方法。

### 修改可视化样式
编辑 `visualization.py`，调整颜色、样式等。

### 支持新的文件格式
编辑 `audio_manager.py` 和 `data_manager.py`，添加对应的读写函数。

### 自定义音频设备
编辑 `main.py` 中的设备选择逻輯。

## 依赖关系图

```
main.py
├── audio_manager.py
│   ├── sounddevice
│   ├── scipy.io.wavfile
│   └── numpy
├── signal_processor.py
│   ├── scipy.signal
│   ├── scipy.fft
│   └── numpy
├── data_manager.py
│   ├── csv
│   ├── json
│   └── os, datetime
├── visualization.py
│   ├── matplotlib
│   └── numpy
└── config.py
    └── (常数定义)

cli_test.py
├── audio_manager.py (同上)
├── signal_processor.py (同上)
├── data_manager.py (同上)
├── visualization.py (同上)
└── config.py (同上)

example_usage.py
├── (所有模块) (同上)
└── tkinter (仅用于演示GUI)

check_env.py
├── 系统检查
└── sounddevice (可选)
```

## 版本历史

**v1.0 (2024-01-XX)**
- ✓ GUI主程序
- ✓ 命令行工具
- ✓ 倍频分析
- ✓ 多次测试对比
- ✓ CSV数据导出
- ✓ 图表可视化

## 许可证

MIT License

## 联系和支持

有问题时，请：
1. 查看 README.md 和 QUICKSTART.md
2. 运行 check_env.py 检查环境
3. 查看 example_usage.py 学习使用方法
4. 查看源代码中的注释
