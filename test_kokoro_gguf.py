#!/usr/bin/env python3
"""
Kokoro TTS.cpp (GGUF) 版本性能测试
使用 TTS.cpp C++ CLI (Kokoro_no_espeak_Q8.gguf)
"""

import os
import sys
import subprocess
import time
import yaml

# 项目目录
PROJECT_DIR = "/home/jiancui2026/ai-voice"

# 加载配置
CONFIG = {}
config_path = os.path.join(PROJECT_DIR, "config.yaml")
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        CONFIG = yaml.safe_load(f)

# Kokoro GGUF 配置
KOKORO_GGUF_CONFIG = CONFIG.get("kokoro", {}).get("gguf", {})
CLI_PATH = KOKORO_GGUF_CONFIG.get("cli_path", "/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli")
MODEL_PATH = KOKORO_GGUF_CONFIG.get("model_path", "/home/jiancui2026/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf")
DEFAULT_VOICE = "af_heart"  # GGUF版本使用英文语音

# 测试文本 - GGUF版本只支持英文
TEST_TEXT = CONFIG.get("test", {}).get("text", {}).get("en", "Hello, this is a test for speech synthesis")
OUTPUT_DIR = CONFIG.get("output", {}).get("output_dir", "/home/jiancui2026/ai-voice/output")

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "kokoro_gguf_output.wav")


def check_files():
    """检查文件"""
    errors = []
    
    if not os.path.exists(CLI_PATH):
        errors.append(f"CLI不存在: {CLI_PATH}")
    if not os.path.exists(MODEL_PATH):
        errors.append(f"模型不存在: {MODEL_PATH}")
    
    return errors


def run_tts_cpp():
    """运行 TTS.cpp GGUF 版本"""
    print("=" * 50)
    print("Kokoro TTS.cpp (GGUF) 版本性能测试")
    print("=" * 50)
    print(f"CLI: {CLI_PATH}")
    print(f"模型: {MODEL_PATH}")
    print(f"语音: {DEFAULT_VOICE}")
    print(f"测试文本: {TEST_TEXT}")
    print()
    
    # 检查文件
    errors = check_files()
    if errors:
        print("❌ 文件检查失败:")
        for e in errors:
            print(f"   - {e}")
        return None
    
    try:
        print("🔄 生成语音...")
        start_time = time.time()
        
        # 运行 TTS.cpp CLI
        result = subprocess.run(
            [
                CLI_PATH,
                "--model-path", MODEL_PATH,
                "--prompt", TEST_TEXT,
                "--save-path", OUTPUT_FILE,
                "--voice", DEFAULT_VOICE
            ],
            capture_output=True,
            text=True,
            timeout=180  # 3分钟超时 (GGUF很慢)
        )
        elapsed = time.time() - start_time
        
        if result.returncode == 0:
            # 检查输出文件
            if os.path.exists(OUTPUT_FILE):
                import soundfile as sf
                data, sr = sf.read(OUTPUT_FILE)
                duration = len(data) / sr
                
                # 计算RTF
                rtf = elapsed / duration
                
                print(f"✅ 成功!")
                print(f"   生成时间: {elapsed:.2f} 秒")
                print(f"   音频时长: {duration:.2f} 秒")
                print(f"   RTF: {rtf:.2f}x (处理时间/音频时长)")
                print(f"   输出文件: {OUTPUT_FILE}")
                
                return {
                    "time": elapsed,
                    "duration": duration,
                    "rtf": rtf,
                    "output": OUTPUT_FILE
                }
            else:
                print(f"❌ 输出文件未生成")
                print(f"stdout: {result.stdout}")
                print(f"stderr: {result.stderr}")
                return None
        else:
            print(f"❌ 错误:")
            print(f"stdout: {result.stdout}")
            print(f"stderr: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ 超时 (超过10分钟)")
        return None
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """主函数"""
    result = run_tts_cpp()
    
    if result:
        print()
        print("=" * 50)
        print("测试完成")
        print("=" * 50)
    else:
        print()
        print("测试失败")
        sys.exit(1)


if __name__ == "__main__":
    main()