#!/usr/bin/env python3
"""
Whisper.cpp 性能测试脚本
用于测试 Whisper STT 模型
"""

import subprocess
import time
import os
import sys

# 配置
CONFIG = {
    "cli": "/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli",
    "model": "/home/jiancui2026/model/whisper.cpp/models/ggml-small-q5_1.bin"
}

# 测试音频文件 - 使用已有的wav文件
TEST_AUDIO = "/home/jiancui2026/model/whisper.cpp/models/output.wav"


def check_files():
    """检查必要文件是否存在"""
    global TEST_AUDIO
    errors = []

    if not os.path.exists(CONFIG["cli"]):
        errors.append(f"CLI不存在: {CONFIG['cli']}")
    if not os.path.exists(CONFIG["model"]):
        errors.append(f"模型不存在: {CONFIG['model']}")

    # 尝试查找可用的测试音频
    if not os.path.exists(TEST_AUDIO):
        test_dir = "/home/jiancui2026/model/whisper.cpp/models/"
        possible_files = [
            "for-tests-ggml-base.bin",
            "for-tests-ggml-small.bin",
            "for-tests-ggml-tiny.bin",
            "for-tests-ggml-small.en.bin"
        ]
        for f in possible_files:
            alt_audio = os.path.join(test_dir, f)
            if os.path.exists(alt_audio):
                TEST_AUDIO = alt_audio
                break
        else:
            errors.append(f"测试音频不存在: {TEST_AUDIO}")

    return errors


def run_whisper():
    """运行 Whisper 转写"""
    print("=" * 50)
    print("Whisper.cpp 性能测试")
    print("=" * 50)
    print(f"CLI: {CONFIG['cli']}")
    print(f"模型: {CONFIG['model']}")
    print(f"测试音频: {TEST_AUDIO}")
    print()
    
    # 检查文件
    errors = check_files()
    if errors:
        print("❌ 文件检查失败:")
        for e in errors:
            print(f"   - {e}")
        return None
    
    # 运行转写
    print("🔄 正在转写...")
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [CONFIG["cli"], "-m", CONFIG["model"], "-f", TEST_AUDIO, "-otxt"],
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        elapsed = time.time() - start_time
        
        if result.returncode == 0:
            # 尝试读取输出文件
            output_txt = os.path.splitext(TEST_AUDIO)[0] + ".txt"
            if os.path.exists(output_txt):
                with open(output_txt, 'r', encoding='utf-8') as f:
                    text = f.read().strip()
            else:
                text = result.stdout.strip()
            
            print(f"✅ 成功!")
            print(f"   耗时: {elapsed:.2f} 秒")
            print(f"   结果: {text[:100]}...")
            
            # 计算大约的RTF (假设音频约15秒)
            # Whisper实时倍率 = 处理时间 / 音频时长
            estimated_duration = 15  # 估计值
            rtf = elapsed / estimated_duration
            print(f"   估计RTF: ~{rtf:.1f}x")
            
            return {
                "time": elapsed,
                "text": text,
                "rtf": rtf
            }
        else:
            print(f"❌ 错误: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ 超时 (超过5分钟)")
        return None
    except Exception as e:
        print(f"❌ 异常: {e}")
        return None


def main():
    """主函数"""
    result = run_whisper()
    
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