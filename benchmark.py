#!/usr/bin/env python3
"""
统一性能对比测试
同时运行所有 Kokoro 版本并对比性能
"""

import os
import sys
import time
import yaml
import subprocess

# 项目目录
PROJECT_DIR = "/home/jiancui2026/ai-voice"
sys.path.insert(0, PROJECT_DIR)

# 加载配置
CONFIG = {}
config_path = os.path.join(PROJECT_DIR, "config.yaml")
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        CONFIG = yaml.safe_load(f)

# 测试文本
TEST_TEXT = CONFIG.get("test", {}).get("text", {}).get("zh", "你好，这是中文语音合成测试")
OUTPUT_DIR = CONFIG.get("output", {}).get("output_dir", "/home/jiancui2026/ai-voice/output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def print_header(title):
    """打印标题"""
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


def run_pyth():
    """运行 Kokoro PyTorch 版本"""
    print_header("Kokoro PyTorch 版本")
    
    try:
        from kokoro import KPipeline
        import soundfile as sf
        
        # 配置
        repo_id = "hexgrad/Kokoro-82M-v1.1-zh"
        voice = "zf_001"
        
        # 加载模型
        print("  加载模型...")
        pipeline = KPipeline(repo_id=repo_id)
        
        # 生成
        print(f"  生成语音: {TEST_TEXT[:20]}...")
        start = time.time()
        audio = pipeline(TEST_TEXT, voice=voice)
        elapsed = time.time() - start
        
        # 处理音频
        audio_np = audio[0].numpy() if hasattr(audio[0], 'numpy') else audio[0]
        sr = 24000
        output_file = os.path.join(OUTPUT_DIR, "bench_pth.wav")
        sf.write(output_file, audio_np, sr)
        
        duration = len(audio_np) / sr
        rtf = elapsed / duration
        
        print(f"  ✅ 成功!")
        print(f"     生成时间: {elapsed:.2f}s")
        print(f"     音频时长: {duration:.2f}s")
        print(f"     RTF: {rtf:.2f}x")
        print(f"     输出: {output_file}")
        
        return {"time": elapsed, "duration": duration, "rtf": rtf, "output": output_file}
        
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return None


def run_onnx():
    """运行 Kokoro ONNX 版本"""
    print_header("Kokoro ONNX 版本")
    
    try:
        from kokoro_onnx import Kokoro
        import soundfile as sf
        
        # 配置
        model_path = "/home/jiancui2026/model/kokoro/onx/model_int8.onnx"
        voices_path = "/home/jiancui2026/model/kokoro/onx/zf_001.bin"
        voice = "zf_001"
        
        # 加载模型
        print("  加载模型...")
        kokoro = Kokoro(model_path, voices_path)
        
        # 生成
        print(f"  生成语音: {TEST_TEXT[:20]}...")
        start = time.time()
        samples, sr = kokoro.create(TEST_TEXT, voice=voice, lang="zh")
        elapsed = time.time() - start
        
        # 保存
        output_file = os.path.join(OUTPUT_DIR, "bench_onnx.wav")
        sf.write(output_file, samples, sr)
        
        duration = len(samples) / sr
        rtf = elapsed / duration
        
        print(f"  ✅ 成功!")
        print(f"     生成时间: {elapsed:.2f}s")
        print(f"     音频时长: {duration:.2f}s")
        print(f"     RTF: {rtf:.2f}x")
        print(f"     输出: {output_file}")
        
        return {"time": elapsed, "duration": duration, "rtf": rtf, "output": output_file}
        
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return None


def run_tts_cpp():
    """运行 TTS.cpp GGUF 版本"""
    print_header("Kokoro TTS.cpp (GGUF) 版本")
    
    try:
        import soundfile as sf
        
        # 配置
        cli = "/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli"
        model = "/home/jiancui2026/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf"
        voice = "af_heart"
        output_file = os.path.join(OUTPUT_DIR, "bench_gguf.wav")
        
        # 生成
        print(f"  生成语音: {TEST_TEXT[:20]}...")
        start = time.time()
        
        result = subprocess.run(
            [cli, "--model-path", model, "--prompt", TEST_TEXT, "-o", output_file, "--voice", voice],
            capture_output=True,
            text=True,
            timeout=600
        )
        elapsed = time.time() - start
        
        if result.returncode != 0:
            print(f"  ❌ CLI错误: {result.stderr}")
            return None
        
        # 读取音频
        data, sr = sf.read(output_file)
        duration = len(data) / sr
        rtf = elapsed / duration
        
        print(f"  ✅ 成功!")
        print(f"     生成时间: {elapsed:.2f}s")
        print(f"     音频时长: {duration:.2f}s")
        print(f"     RTF: {rtf:.2f}x")
        print(f"     输出: {output_file}")
        
        return {"time": elapsed, "duration": duration, "rtf": rtf, "output": output_file}
        
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return None


def main():
    """主函数"""
    print()
    print("#" * 60)
    print("#  Kokoro 性能对比测试")
    print("#" * 60)
    print(f"  测试文本: {TEST_TEXT}")
    
    results = {}
    
    # 1. PyTorch 版本
    print("\n[1/3] 运行 PyTorch 版本...")
    results["PyTorch"] = run_pyth()
    
    # 2. ONNX 版本
    print("\n[2/3] 运行 ONNX 版本...")
    results["ONNX"] = run_onnx()
    
    # 3. TTS.cpp GGUF 版本
    print("\n[3/3] 运行 TTS.cpp GGUF 版本...")
    results["GGUF"] = run_tts_cpp()
    
    # 打印对比结果
    print()
    print("#" * 60)
    print("#  结果对比")
    print("#" * 60)
    print()
    print(f"  {'版本':<15} {'生成时间':>10} {'音频时长':>10} {'RTF':>10}")
    print("  " + "-" * 45)
    
    valid_results = []
    for name, r in results.items():
        if r:
            valid_results.append(name)
            print(f"  {name:<15} {r['time']:>10.2f}s {r['duration']:>10.2f}s {r['rtf']:>10.2f}x")
    
    if valid_results:
        # 找出最快的
        fastest = min(valid_results, key=lambda x: results[x]['time'])
        print()
        print(f"  🏆 最快: {fastest} ({results[fastest]['time']:.2f}秒)")
    
    print()


if __name__ == "__main__":
    main()