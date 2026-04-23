#!/usr/bin/env python3
"""
Kokoro ONNX 版本性能测试
使用 model_fp16.onnx (中文模型)
"""

import os
import sys
import time
import json
import yaml

PROJECT_DIR = "/home/jiancui2026/ai-voice"
sys.path.insert(0, PROJECT_DIR)

CONFIG = {}
config_path = os.path.join(PROJECT_DIR, "config.yaml")
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        CONFIG = yaml.safe_load(f)

MODEL_PATH = "/home/jiancui2026/model/kokoro/onx/model_int8.onnx"
VOICES_PATH = "/home/jiancui2026/model/kokoro/onx/zf_001.bin"
DEFAULT_VOICE = "zf_001"
LANG = "zh"
TEST_TEXT = CONFIG.get("test", {}).get("text", {}).get("zh", "你好，这是中文语音合成测试")
OUTPUT_DIR = CONFIG.get("output", {}).get("output_dir", "/home/jiancui2026/ai-voice/output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "kokoro_onnx_output.wav")

ZHG2P_INSTANCE = None
ZH_VOCAB = None

def get_zh_g2p():
    global ZHG2P_INSTANCE, ZH_VOCAB
    if ZHG2P_INSTANCE is None:
        from misaki import zh as misaki_zh
        ZHG2P_INSTANCE = misaki_zh.ZHG2P(version='1.1')
        zh_cache = "/home/jiancui2026/.cache/huggingface/hub/models--hexgrad--Kokoro-82M-v1.1-zh/snapshots/01e7505bd6a7a2ac4975463114c3a7650a9f7218/config.json"
        if os.path.exists(zh_cache):
            with open(zh_cache) as f:
                ZH_VOCAB = json.load(f)['vocab']
        else:
            with open("/home/jiancui2026/model/kokoro/pth/config.json") as f:
                ZH_VOCAB = json.load(f)['vocab']
    return ZHG2P_INSTANCE, ZH_VOCAB

def phonemize_zh(text):
    g2p, vocab = get_zh_g2p()
    phonemes, _ = g2p(text)
    ids = []
    for p in phonemes:
        if p in vocab:
            ids.append(vocab[p])
    return [0, *ids, 0]

def check_dependencies():
    errors = []
    try:
        import kokoro_onnx
    except ImportError:
        errors.append("kokoro-onnx: pip install kokoro-onnx")
    try:
        import soundfile as sf
    except ImportError:
        errors.append("soundfile: pip install soundfile")
    try:
        from misaki import zh
    except ImportError:
        errors.append("misaki[zh]: pip install 'misaki[zh]'")
    return errors

def check_files():
    errors = []
    if not os.path.exists(MODEL_PATH):
        errors.append(f"模型不存在: {MODEL_PATH}")
    if not os.path.exists(VOICES_PATH):
        errors.append(f"voices不存在: {VOICES_PATH}")
    return errors

def run_kokoro_onnx():
    print("=" * 50)
    print("Kokoro ONNX 版本性能测试 (中文)")
    print("=" * 50)
    print(f"模型: {MODEL_PATH}")
    print(f"voices: {VOICES_PATH}")
    print(f"语音: {DEFAULT_VOICE}")
    print(f"测试文本: {TEST_TEXT}")
    print()

    dep_errors = check_dependencies()
    if dep_errors:
        print("❌ 依赖检查失败:")
        for e in dep_errors:
            print(f"   - {e}")
        return None

    file_errors = check_files()
    if file_errors:
        print("❌ 文件检查失败:")
        for e in file_errors:
            print(f"   - {e}")
        return None

    try:
        import numpy as np
        import onnxruntime as rt
        from kokoro_onnx.trim import trim as trim_audio
        import soundfile as sf

        print("🔄 加载模型...")
        sess = rt.InferenceSession(MODEL_PATH)

        voices_raw = np.fromfile(VOICES_PATH, dtype=np.float32)
        style_matrix = voices_raw.reshape(510, 256)
        style = style_matrix[0:1, :]
        voices = np.array({"zf_001": style}, dtype=object)

        print("🔄 生成语音...")
        start_time = time.time()

        tokens = phonemize_zh(TEST_TEXT)
        tokens_arr = np.array([tokens], dtype=np.int64)
        style_arr = np.array(style, dtype=np.float32).reshape(1, 256)
        speed_arr = np.array([1.0], dtype=np.float32)

        inputs = {"input_ids": tokens_arr, "style": style_arr, "speed": speed_arr}
        audio = sess.run(None, inputs)[0]
        trimmed = trim_audio(audio)
        audio = trimmed[0] if isinstance(trimmed, (list, tuple)) else trimmed

        elapsed = time.time() - start_time
        sf.write(OUTPUT_FILE, audio, 24000)

        duration = len(audio) / 24000
        rtf = elapsed / duration

        print(f"✅ 成功!")
        print(f"   生成时间: {elapsed:.2f} 秒")
        print(f"   音频时长: {duration:.2f} 秒")
        print(f"   RTF: {rtf:.2f}x")
        print(f"   输出文件: {OUTPUT_FILE}")

        return {"time": elapsed, "duration": duration, "rtf": rtf, "output": OUTPUT_FILE}

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    result = run_kokoro_onnx()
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