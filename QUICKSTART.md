# 快速开始指南

## 第1步：安装依赖

```bash
# 确保已安装 pip，然后运行
pip install -r requirements.txt
```

## 第2步：验证环境

```bash
# 检查所有依赖和音频设备
python check_env.py
```

如果所有检查都通过，你会看到：
```
[✓] 所有检查都通过！
    你可以运行: python main.py
```

## 第3步：准备测试信号

准备一个WAV文件作为参考信号。这应该是：
- 格式：WAV （PCM）
- 时长：3-10秒较为合适
- 内容：可以是语言、音乐或扫频信号
- 位置：与脚本放在同一目录或任意位置（程序会提示选择）

常见的参考信号选择：
- **语音**: 男性或女性朗读的文本
- **音乐**: 包含广泛频率范围的音乐段落
- **扫频信号**: 从低到高的一条线性扫频 (20Hz-20kHz)
- **白噪声**: 所有频率权重相等的噪声

## 第4步：运行测试

### 方式1：GUI模式（推荐初学者）

```bash
python main.py
```

然后：
1. 点击"浏览"选择WAV文件
2. 选择倍频分析方式（1/3、1/6、1/12 或不分析）
3. 点击"开始测试"绿色按钮
4. 等待测试完成
5. 查看结果

### 方式2：命令行模式（高级用户）

```bash
# 基本测试
python cli_test.py -w signal.wav

# 使用1/3倍频分析
python cli_test.py -w signal.wav -o 3

# 自定义采样率
python cli_test.py -w signal.wav -o 3 -s 44100

# 对比多个CSV文件
python cli_test.py --compare result1.csv result2.csv result3.csv

# 帮助
python cli_test.py --help
```

### 方式3：学习示例

```bash
# 运行交互式示例
python example_usage.py
```

提供了多个示例，包括：
- 基本测试
- 倍频分析
- 信号对比
- CSV加载和对比
- 自定义分析
- 批量测试

## 典型工作流

### 快速单次测试
```
1. python main.py
2. 选择 WAV 文件 → 选择倍频 → 开始测试
3. 查看结果图表
4. CSV 自动保存到 test_results/ 目录
```

### 多次连续测试
```
1. python main.py
2. 第1次测试：选择文件 → 开始测试
3. 第2次测试：直接点击"开始测试"（文件已记忆）
4. 完成多次后 → 点击"查看所有硬件频响结果" 对比所有测试
```

### 对比历史数据
```
1. python main.py
2. 完成一次新测试
3. 点击"加载并对比其他CSV文件"
4. 选择要对比的历史 CSV 文件
5. 新测试结果和历史数据在同一图表显示
```

## 输出文件说明

所有测试结果自动保存到 `test_results/` 目录：

```
test_results/
├── hardware_response_20240101_120000.csv          # 硬件频响数据
├── hardware_response_20240101_120000_metadata.json # 元数据
├── hardware_response_20240101_120000.png          # 频响曲线图
├── hardware_response_20240101_120000_comparison.png # 对比图
├── hardware_response_20240101_120001.csv          # 第2次测试
├── ...
└── test_summary.json                             # 测试总结
```

### CSV 文件格式

```csv
Frequency (Hz),Magnitude (dB)
20.0,-50.23
21.5,-49.87
...
20000.0,-45.12
```

可以用 Excel、Python ​pandas 等任何工具打开。

### 元数据文件格式

```json
{
  "timestamp": "20240101_120000",
  "reference_signal_file": "speech.wav",
  "fractional_octave": "3",
  "sample_rate": 44100
}
```

## 常见问题

### Q: 为什么看不到任何输出？
A: 
- 检查音量设置（点击"显示参考信号"看是否有输出）
- 检查扬声器/麦克风连接
- 运行 `python check_env.py` 验证设备

### Q: 录制的信号很小/很大？
A: 
- 在 Windows 控制面板调整录音音量
- 在 config.py 中修改 `TARGET_AUDIO_LEVEL`

### Q: 如何使用不同的音频设备？
A:
```python
# 修改 main.py 中的这些行
speaker_id = 2  # 改成你想要的设备 ID
mic_id = 1
# 運行 check_env.py 查看设备 ID
```

### Q: 支持立体声吗？
A: 
当前版本仅支持单声道。立体声会自动混合为单声道。

### Q: CSV 数据太多，如何简化？
A:
```python
# 在 config.py 中调整
FFT_METHOD = 'welch'  # 使用 Welch 方法减少数据点
SMOOTHING_WINDOW = 7  # 增加平滑窗口
```

### Q: 能导出为其他格式吗？
A:
- PNG 图表可以用任何图片查看器打开
- CSV 可以在 Excel 中打开并导出为 XLSX

## 下一步

1. **了解参数**：查看 [config.py](config.py) 文件了解所有可调参数
2. **查看文档**：阅读 [README.md](README.md) 获取完整文档
3. **学习代码**：查看源代码了解工作原理
4. **自定义**：根据需要修改代码以支持特定需求

## 获取帮助

### 查看帮助文本
```bash
python cli_test.py --help
python main.py --help
```

### 检查音频设备
```bash
python check_env.py
```

### 运行诊断
```python
import sounddevice as sd
print(sd.query_devices())
```

## 许可和支持

- **许可**: MIT License
- **版本**: 1.0
- **Python**: 3.7+
- **系统**: Windows 10+

祝你测试顺利！ 🎵
