#!/usr/bin/env python3
"""
Kokoro PyTorch 版本性能测试
使用 kokoro 库 (kokoro-v1_1-zh.pth)
"""

import os
import sys
import time
import yaml

# 添加项目目录到路径
PROJECT_DIR = "/home/jiancui2026/ai-voice"
sys.path.insert(0, PROJECT_DIR)

# 加载配置
CONFIG = {}
config_path = os.path.join(PROJECT_DIR, "config.yaml")
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        CONFIG = yaml.safe_load(f)

# Kokoro PyTorch 配置
KOKORO_PTH_CONFIG = CONFIG.get("kokoro", {}).get("pth", {})
MODEL_REPO_ID = KOKORO_PTH_CONFIG.get("repo_id", "hexgrad/Kokoro-82M-v1.1-zh")
DEFAULT_VOICE = KOKORO_PTH_CONFIG.get("default_voice", "zf_001")
LOCAL_MODEL = KOKORO_PTH_CONFIG.get("local_model_path", "/home/jiancui2026/model/kokoro/pth/kokoro-v1_1-zh.pth")

# 测试文本
TEST_TEXT = CONFIG.get("test", {}).get("text", {}).get("zh", "你好，这是中文语音合成测试")
OUTPUT_DIR = CONFIG.get("output", {}).get("output_dir", "/home/jiancui2026/ai-voice/output")

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "kokoro_pth_output.wav")


def check_dependencies():
    """检查依赖"""
    errors = []
    
    try:
        import kokoro
    except ImportError:
        errors.append("kokoro 库未安装: pip install kokoro")
    
    try:
        import torch
    except ImportError:
        errors.append("torch 库未安装: pip install torch")
    
    try:
        import soundfile as sf
    except ImportError:
        errors.append("soundfile 库未安装: pip install soundfile")
    
    return errors


def run_kokoro_pth():
    """运行 Kokoro PyTorch 版本"""
    print("=" * 50)
    print("Kokoro PyTorch 版本性能测试")
    print("=" * 50)
    print(f"模型: {MODEL_REPO_ID}")
    print(f"本地模型: {LOCAL_MODEL}")
    print(f"语音: {DEFAULT_VOICE}")
    print(f"测试文本: {TEST_TEXT}")
    print()
    
    # 检查依赖
    errors = check_dependencies()
    if errors:
        print("❌ 依赖检查失败:")
        for e in errors:
            print(f"   - {e}")
        return None
    
    # 检查本地模型
    if not os.path.exists(LOCAL_MODEL):
        print(f"⚠️ 本地模型不存在: {LOCAL_MODEL}")
        print("   将尝试从HuggingFace下载...")
    
    try:
        from kokoro import KPipeline
        import soundfile as sf
        
        print("🔄 加载模型...")
        
        # 创建pipeline - 会自动下载模型如果本地没有
        pipeline = KPipeline(lang_code='zh', repo_id=MODEL_REPO_ID)
        
        print("🔄 生成语音...")
        start_time = time.time()
        
        # 生成语音 (返回生成器)
        result_gen = pipeline(TEST_TEXT, voice=DEFAULT_VOICE)
        elapsed = time.time() - start_time
        
        # 处理音频数据 - 从生成器获取第一个结果
        audio_result = next(result_gen)
        audio_np = audio_result.audio
        if hasattr(audio_np, 'numpy'):
            audio_np = audio_np.numpy()
        
        sr = 24000  # Kokoro 采样率
        
        # 保存音频
        sf.write(OUTPUT_FILE, audio_np, sr)
        
        # 计算音频时长
        duration = len(audio_np) / sr
        
        # 计算RTF (Real-Time Factor)
        # RTF = 处理时间 / 音频时长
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
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """主函数"""
    result = run_kokoro_pth()
    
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