#!/usr/bin/env python3
"""
检查依赖和环境的验证脚本
"""

import sys
import subprocess
from encoding_utils import setup_text_encoding


def check_python_version():
    """检查Python版本"""
    print("[检查] Python版本...")
    version = sys.version_info
    print(f"  Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("  [错误] 需要Python 3.7或更高版本")
        return False
    
    print("  [✓] OK")
    return True


def check_package(package_name, import_name=None):
    """检查pip包是否安装"""
    if import_name is None:
        import_name = package_name
    
    print(f"[检查] {package_name}...")
    
    try:
        module = __import__(import_name)
        
        # 获取版本
        version = "unknown"
        if hasattr(module, '__version__'):
            version = module.__version__
        elif hasattr(module, 'VERSION'):
            version = module.VERSION
        
        print(f"  版本: {version}")
        print("  [✓] OK")
        return True
    
    except ImportError:
        print(f"  [错误] 未安装")
        print(f"  安装命令: pip install {package_name}")
        return False


def check_audio_devices():
    """检查音频设备"""
    print("[检查] 音频设备...")
    
    try:
        import sounddevice as sd
        
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        output_devices = [d for d in devices if d['max_output_channels'] > 0]
        
        print(f"  输入设备: {len(input_devices)}")
        print(f"  输出设备: {len(output_devices)}")
        
        if len(input_devices) > 0:
            default_input = sd.default.device[0]
            print(f"  默认输入: {devices[default_input]['name']} (ID: {default_input})")
        
        if len(output_devices) > 0:
            default_output = sd.default.device[1]
            print(f"  默认输出: {devices[default_output]['name']} (ID: {default_output})")
        
        if len(input_devices) == 0 or len(output_devices) == 0:
            print("  [警告] 没有检测到完整的音频设备")
            return False
        
        print("  [✓] OK")
        return True
    
    except Exception as e:
        print(f"  [错误] {e}")
        return False


def main():
    print("\n" + "="*60)
    print("环境检查和依赖验证")
    print("="*60 + "\n")
    
    checks = [
        ("Python版本", check_python_version),
        ("numpy", lambda: check_package("numpy")),
        ("scipy", lambda: check_package("scipy")),
        ("matplotlib", lambda: check_package("matplotlib")),
        ("sounddevice", lambda: check_package("sounddevice")),
        ("soundfile", lambda: check_package("soundfile")),
        ("pesq", lambda: check_package("pesq")),
        ("音频设备", check_audio_devices),
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"[错误] {e}\n")
            results.append((name, False))
        print()
    
    # 总结
    print("="*60)
    print("总结:")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓" if result else "✗"
        print(f"  [{status}] {name}")
    
    print(f"\n通过: {passed}/{total}")
    
    if passed == total:
        print("\n[✓] 所有检查都通过！")
        print("    你可以运行: python main.py")
        return 0
    else:
        print("\n[✗] 有些检查失败")
        print("    请按照上面的错误信息安装缺少的依赖")
        return 1


if __name__ == "__main__":
    setup_text_encoding()
    sys.exit(main())
