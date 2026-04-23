# AI Voice 项目

WSL2 环境下的 Whisper.cpp + Kokoro TTS 语音合成与识别项目。

## 项目概述

本项目包含 Whisper.cpp (语音识别) 和 Kokoro TTS (语音合成) 的性能测试和部署配置。

### 支持的模型

| 模型 | 类型 | 路径 | 格式 |
|------|------|------|------|
| Whisper.cpp | STT | `~/model/whisper.cpp/` | GGML |
| Kokoro PyTorch | TTS | `~/model/kokoro/pth/` | .pth |
| Kokoro ONNX | TTS | `~/model/kokoro/onx/` | .onnx |
| Kokoro GGUF | TTS | `~/model/kokoro/gguf/` | .gguf |

## 目录结构

```
ai-voice/
├── README.md                    # 本文件
├── config.yaml                 # 配置文件
├── OPERATIONS_MANUAL.md         # 操作手册
├── PERFORMANCE_TTS.md         # TTS 性能记录
├── PERFORMANCE_STT.md          # STT 性能记录
├── test_whisper.py            # Whisper STT 测试
├── test_kokoro_pth.py         # Kokoro PyTorch 测试
├── test_kokoro_onnx.py        # Kokoro ONNX 测试
├── test_kokoro_gguf.py        # Kokoro GGUF 测试
└── output/                    # 生成的音频文件
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv ~/ai-voice-env
source ~/ai-voice-env/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 运行测试

```bash
source ~/ai-voice-env/bin/activate

# Whisper STT 测试
python test_whisper.py

# Kokoro TTS 各版本测试
python test_kokoro_pth.py   # PyTorch 版本
python test_kokoro_onnx.py  # ONNX 版本
python test_kokoro_gguf.py  # GGUF 版本
```

---

## 模型下载

### 1. Whisper.cpp (STT)

**仓库**: [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp)

**预量化模型下载**:

| 模型 | 量化 | 下载链接 |
|------|------|----------|
| tiny | Q5_1 | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.q5_1.bin |
| base | Q5_1 | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.q5_1.bin |
| small | Q5_1 | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.q5_1.bin |
| medium | Q5_1 | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium.q5_1.bin |
| large-v3 | Q5_1 | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3.q5_1.bin |

> 完整列表: https://huggingface.co/ggerganov/whisper.cpp/tree/main

**下载方式**:

```bash
mkdir -p ~/model/whisper.cpp/models
wget -O ~/model/whisper.cpp/models/ggml-small-q5_1.bin \
    https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.q5_1.bin
```

**或者使用官方脚本**:

```bash
cd ~/model/whisper.cpp
./models/download-ggml-model.sh small
```

**CLI 编译**:

```bash
git clone https://github.com/ggml-org/whisper.cpp
cd whisper.cpp
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j4
```

### 2. Kokoro PyTorch (TTS)

**仓库**: [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh)

**模型下载**:

| 文件 | 下载链接 |
|------|----------|
| kokoro-v1_1-zh.pth | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/kokoro-v1_1-zh.pth |
| config.json | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/config.json |
| zf_001.pt | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/voices/zf_001.pt |

**下载方式**:

```bash
mkdir -p ~/model/kokoro/pth
wget -O ~/model/kokoro/pth/kokoro-v1_1-zh.pth \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/kokoro-v1_1-zh.pth
wget -O ~/model/kokoro/pth/config.json \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/config.json
wget -O ~/model/kokoro/pth/zf_001.pt \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/voices/zf_001.pt
```

### 3. Kokoro ONNX (TTS)

**仓库**: [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh)

**ONNX 模型下载**:

| 文件 | 精度 | 下载链接 |
|------|------|----------|
| model_int8.onnx | INT8 | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/model_int8.onnx |
| model_fp16.onnx | FP16 | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/model_fp16.onnx |

**Voice 文件下载**:

| 文件 | 下载链接 |
|------|----------|
| zf_001.bin | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/voices/zf_001.bin |
| af_heart.bin | https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/voices/af_heart.bin |

**下载方式**:

```bash
mkdir -p ~/model/kokoro/onx ~/model/kokoro/onx/voices
wget -O ~/model/kokoro/onx/model_int8.onnx \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/model_int8.onnx
wget -O ~/model/kokoro/onx/model_fp16.onnx \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/model_fp16.onnx
wget -O ~/model/kokoro/onx/voices/zf_001.bin \
    https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/resolve/main/onnx/voices/zf_001.bin
```

### 4. Kokoro GGUF (TTS)

**来源**: TTS.cpp 项目

**仓库**: [mmwillet/TTS.cpp](https://github.com/mmwillet/TTS.cpp)

**GGUF 模型下载**:

| 文件 | 下载链接 |
|------|----------|
| Kokoro_no_espeak_Q8.gguf | https://huggingface.co/mmwillett/TTS.cpp/resolve/main/models/kokoro/Kokoro_no_espeak_Q8.gguf |
| af_heart.spx | https://huggingface.co/mmwillett/TTS.cpp/resolve/main/models/kokoro/voices/af_heart.spx |

> 也可从 [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/tree/main/gguf) 下载

**下载方式**:

```bash
mkdir -p ~/model/kokoro/gguf ~/model/kokoro/gguf/voices
wget -O ~/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf \
    https://huggingface.co/mmwillett/TTS.cpp/resolve/main/models/kokoro/Kokoro_no_espeak_Q8.gguf
wget -O ~/model/kokoro/gguf/voices/af_heart.spx \
    https://huggingface.co/mmwillett/TTS.cpp/resolve/main/models/kokoro/voices/af_heart.spx
```

**TTS.cpp CLI 编译**:

```bash
git clone https://github.com/mmwillet/TTS.cpp
cd TTS.cpp
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j4
```

### 5. Whisper 测试音频

**下载链接**: https://huggingface.co/datasets/ggerganov/whisper.cpp/resolve/main/samples/jfk.wav

```bash
wget -O ~/model/whisper.cpp/models/output.wav \
    https://huggingface.co/datasets/ggerganov/whisper.cpp/resolve/main/samples/jfk.wav
```

---

## 配置文件 (config.yaml)

```yaml
whisper:
  cli_path: "/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli"
  model_path: "/home/jiancui2026/model/whisper.cpp/models/ggml-small-q5_1.bin"
  language: "auto"

kokoro:
  pth:
    repo_id: "hexgrad/Kokoro-82M-v1.1-zh"
    local_model: "/home/jiancui2026/model/kokoro/pth/kokoro-v1_1-zh.pth"
    default_voice: "zf_001"
  onnx:
    model_path: "/home/jiancui2026/model/kokoro/onx/model_int8.onnx"
    voices_path: "/home/jiancui2026/model/kokoro/onx/voices/zf_001.bin"
    default_voice: "zf_001"
  gguf:
    cli_path: "/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli"
    model_path: "/home/jiancui2026/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf"
    default_voice: "af_heart"

test:
  text:
    zh: "你好，这是中文语音合成测试"
    en: "Hello, this is a test for speech synthesis"

output:
  output_dir: "/home/jiancui2026/ai-voice/output"
```

## 性能数据

### TTS 实测结果 (WSL2, CPU-only)

| 模型 | 精度 | RTF | 支持语言 | 状态 |
|------|------|-----|----------|------|
| Kokoro PyTorch | FP32 | 8.97x | 中文+英文 | ✅ |
| Kokoro TTS.cpp GGUF | Q8 | 1.12x | 英文 | ✅ |
| Kokoro ONNX INT8 | INT8 | 2.56x | 中文 | ✅ |
| Kokoro ONNX FP16 | FP16 | - | 中文 | ❌ NaN |

### STT 实测结果 (WSL2, CPU-only)

| 模型 | 精度 | RTF | 转写效果 | 状态 |
|------|------|-----|----------|------|
| Whisper.cpp small | Q5_1 | 1.74x | 英文准确 | ✅ |

### 中文 TTS→STT 闭环验证

| TTS来源 | 原文 | STT转写 | 准确率 |
|---------|------|---------|--------|
| Kokoro ONNX INT8 | 你好，这是中文语音合成测试 | 您好,这是中文,语音合成测试。 | 很高 |
| Kokoro PyTorch | 你好，这是中文语音合成测试 | 您好,这是中文与银河程测试。 | 较高 |

---

## 依赖要求

- Python 3.11+
- torch
- soundfile
- onnxruntime
- kokoro >= 0.9.4
- kokoro-onnx >= 0.5.0
- misaki[zh]
- pyyaml

## 常见问题

### 1. kokoro 安装失败

```bash
pip install torch soundfile
pip install "misaki[zh]>=0.8"
pip install kokoro kokoro-onnx
```

### 2. 模型文件缺失

确保以下文件存在：

```bash
~/model/whisper.cpp/models/ggml-small-q5_1.bin
~/model/kokoro/pth/kokoro-v1_1-zh.pth
~/model/kokoro/onx/model_int8.onnx
~/model/kokoro/onx/voices/zf_001.bin
~/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf
```

### 3. ONNX FP16 产生 NaN

**原因**: FP16 动态范围不足，长文本（>8音素）产生下溢

**解决**: 使用 `model_int8.onnx` 而非 `model_fp16.onnx`

### 4. TTS.cpp GGUF 超时

**原因**: 默认线程数不足

**解决**: 添加 `--n-threads 8` 参数

```bash
tts-cli --model-path xxx.gguf --prompt "Hello" --save-path out.wav \
    --voice af_heart --n-threads 8
```

### 5. Whisper CLI 参数错误

**原因**: 参数名错误

**解决**: 使用 `-otxt` 而非 `--output-format`

### 6. Voice 文件格式错误

**原因**: `.bin` 文件是 raw float32，不是 numpy pickle

**解决**: 使用 `np.fromfile(path, dtype=np.float32)` + `reshape(510, 256)`

## 相关链接

### 模型
- [Whisper.cpp](https://github.com/ggml-org/whisper.cpp) — STT
- [TTS.cpp](https://github.com/mmwillet/TTS.cpp) — TTS GGUF
- [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) — TTS PyTorch/ONNX/GGUF
- [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) — ONNX 推理

### 模型下载
- [Whisper GGML](https://huggingface.co/ggerganov/whisper.cpp) — 量化模型
- [Whisper 测试音频](https://huggingface.co/datasets/ggerganov/whisper.cpp) — 音频样本
- [TTS.cpp 模型](https://huggingface.co/mmwillett/TTS.cpp) — GGUF 模型

## 许可证

本项目仅包含配置和测试代码，模型和底层库各有其许可证。