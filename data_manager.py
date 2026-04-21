import os
import csv
import json
from datetime import datetime
import numpy as np


class DataManager:
    """数据管理：保存和加载CSV文件"""
    
    def __init__(self, output_dir="./test_results"):
        self.output_dir = output_dir
        self._ensure_dir()
    
    def _ensure_dir(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def save_frequency_response_csv(self, frequencies, magnitude, filename=None):
        """
        保存频响数据到CSV
        
        Parameters:
        - frequencies: 频率数组
        - magnitude: 幅度数组
        - filename: 文件名，如果为None则自动生成
        
        Returns:
        - saved_path: 保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"frequency_response_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['Frequency (Hz)', 'Magnitude (dB)'])
                for freq, mag in zip(frequencies, magnitude):
                    writer.writerow([float(freq), float(mag)])
            
            print(f"频响数据已保存到: {filepath}")
            return filepath
        except Exception as e:
            print(f"保存CSV失败: {e}")
            return None
    
    def save_hardware_response_with_metadata(self, frequencies, hardware_response, 
                                             metadata, filename=None):
        """
        保存硬件频响和元数据
        
        Parameters:
        - frequencies: 频率数组
        - hardware_response: 硬件频响数据
        - metadata: 元数据字典 (e.g., {"test_index": 1, "ref_signal_file": "...", ...})
        - filename: CSV文件名
        
        Returns:
        - saved_path: 保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hardware_response_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        metadata_path = filepath.replace('.csv', '_metadata.json')
        
        try:
            # 保存频响数据
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['Frequency (Hz)', 'Magnitude (dB)'])
                for freq, mag in zip(frequencies, hardware_response):
                    writer.writerow([float(freq), float(mag)])
            
            # 保存元数据
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            print(f"硬件频响已保存到: {filepath}")
            print(f"元数据已保存到: {metadata_path}")
            return filepath
        except Exception as e:
            print(f"保存数据失败: {e}")
            return None
    
    def load_csv_data(self, filepath):
        """
        从CSV文件加载频响数据
        
        Parameters:
        - filepath: CSV文件路径
        
        Returns:
        - frequencies, magnitude: 两个数组
        """
        try:
            frequencies = []
            magnitude = []
            
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                next(reader)  # 跳过header
                for row in reader:
                    if len(row) >= 2:
                        frequencies.append(float(row[0]))
                        magnitude.append(float(row[1]))
            
            return np.array(frequencies), np.array(magnitude)
        except Exception as e:
            print(f"加载CSV失败: {e}")
            return np.array([]), np.array([])
    
    def load_multiple_csv_files(self, filepaths):
        """
        加载多个CSV文件
        
        Parameters:
        - filepaths: CSV文件路径列表
        
        Returns:
        - list of (frequencies, magnitude, filename) tuples
        """
        results = []
        for filepath in filepaths:
            freq, mag = self.load_csv_data(filepath)
            if len(freq) > 0:
                filename = os.path.basename(filepath)
                results.append((freq, mag, filename))
        
        return results
    
    def list_csv_files(self, directory=None):
        """
        列出指定目录下的所有CSV文件
        
        Parameters:
        - directory: 目录路径，如果为None则使用输出目录
        
        Returns:
        - CSV文件路径列表
        """
        if directory is None:
            directory = self.output_dir
        
        csv_files = []
        try:
            if os.path.exists(directory):
                for file in os.listdir(directory):
                    if file.endswith('.csv') and not file.endswith('_metadata.json'):
                        csv_files.append(os.path.join(directory, file))
        except Exception as e:
            print(f"列放目录失败: {e}")
        
        return sorted(csv_files)
    
    def export_test_summary(self, test_results, filename="test_summary.json"):
        """
        导出测试总结
        
        Parameters:
        - test_results: 测试结果列表，每项包含 {'timestamp', 'file', 'frequencies', 'magnitude', ...}
        - filename: 输出文件名
        """
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            summary = {
                "total_tests": len(test_results),
                "test_results": []
            }
            
            for result in test_results:
                summary["test_results"].append({
                    "timestamp": result.get("timestamp"),
                    "reference_signal": result.get("reference_signal_file"),
                    "fractional_octave": result.get("fractional_octave"),
                    "frequencies_count": len(result.get("frequencies", []))
                })
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            print(f"测试总结已保存到: {filepath}")
        except Exception as e:
            print(f"保存测试总结失败: {e}")
