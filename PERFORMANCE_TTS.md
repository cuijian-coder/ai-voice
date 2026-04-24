# TTS 模型性能测试记录

## 测试环境

- **平台**: WSL2
- **Python 环境**: ~/ai-voice-env
- **测试时间**: 2026-04-23
- **测试文本**: "你好，我的腰疼"
- **采样率**: 24000 Hz

---

## 性能对比总览

| 模型 | 精度 | 生成时间 | 音频时长 | RTF | 状态 | 支持语言 |
|------|------|----------|----------|-----|------|----------|
| kokoro-v1_1-zh.pth | FP32 | ~0s | 2.23s | 0.00x | ✅ | 中文+英文 |
| Kokoro_no_espeak_Q8.gguf | Q8 | 5.35s | 1.95s | 2.74x | ✅ | 英文 |
| model_int8.onnx | INT8 | 7.25s | 1.47s | 4.92x | ✅ | 中文 |
| model_fp16.onnx | FP16 | - | - | - | ❌ NaN | 中文 |

---

## 模型详情

### 1. Kokoro PyTorch (kokoro-v1_1-zh.pth)

- **路径**: `/home/jiancui2026/model/kokoro/pth/kokoro-v1_1-zh.pth`
- **类型**: PyTorch `.pth` 权重文件
- **精度**: FP32 (单精度浮点)
- **文件大小**: ~327 MB
- **语音文件**: `zf_001`（中文女声）
- **中文音素化**: `misaki.zh.ZHG2P(version='1.1')`
- **转换内容**: 中文文本 → 音素序列 → 音频波形
- **音频输出**: 2.23 秒
- **RTF**: 0.00x（生成时间极短，含模型加载）
- **状态**: ✅ 正常工作
- **备注**: 首次运行含模型加载时间

### 2. Kokoro TTS.cpp GGUF (Kokoro_no_espeak_Q8.gguf)

- **路径**: `/home/jiancui2026/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf`
- **类型**: GGUF 量化模型（Q8_0）
- **文件大小**: ~206 MB
- **CLI**: `/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli`
- **语音文件**: `af_heart`（英文女声）
- **转换内容**: 英文文本 → 音素序列 → 音频波形
- **音频输出**: 1.95 秒
- **RTF**: 2.74x
- **状态**: ✅ 正常工作
- **备注**: 需添加 `--n-threads 8` 参数加速；仅支持英文

### 3. Kokoro ONNX INT8 (model_int8.onnx)

- **路径**: `/home/jiancui2026/model/kokoro/onx/model_int8.onnx`
- **类型**: ONNX 量化模型（INT8）
- **文件大小**: ~127 MB
- **语音文件**: `zf_001.bin`（522240 bytes raw float32 = 510×256）
- **转换内容**: 中文文本 → 音素序列（misaki）→ Token IDs → ONNX推理 → 音频波形
- **音频输出**: 1.47 秒
- **RTF**: 4.92x
- **状态**: ✅ 推荐使用（稳定）
- **备注**:
  - 语音文件为原始 float32 二进制，需 reshape(510,256) 后取 [0:1,:] 得到 style [1,256]
  - 音素化使用 `misaki.zh.ZHG2P(version='1.1')`

### 4. Kokoro ONNX FP16 (model_fp16.onnx)

- **路径**: `/home/jiancui2026/model/kokoro/onx/model_fp16.onnx`
- **类型**: ONNX 半精度模型（FP16）
- **文件大小**: ~164 MB
- **状态**: ❌ 不推荐使用
- **问题**: 数值不稳定，长文本（>8音素）产生 NaN 值

---

## 技术说明

### RTF (Real-Time Factor)

RTF = 生成时间 / 音频时长，值越小表示性能越好。RTF < 1.0 表示可以实时生成。

### 各实现对比

| 维度 | PyTorch | TTS.cpp GGUF | ONNX INT8 | ONNX FP16 |
|------|---------|--------------|-----------|-----------|
| 精度 | FP32 | Q8 | INT8 | FP16 |
| 文件大小 | ~327MB | ~206MB | ~127MB | ~164MB |
| 速度 | 快 | 快 | 中等 | 中等（但有bug） |
| 中文支持 | ✅ | ❌ | ✅ | ✅ |
| 部署复杂度 | 高（需Python） | 低（纯CLI） | 中（ONNX Runtime） | 中 |

### 推荐方案

- **性能优先**: TTS.cpp GGUF（RTF 2.74x，但仅英文）
- **中文支持 + 性能**: ONNX INT8（RTF 4.92x）
- **通用兼容**: PyTorch（支持中英双语，首次运行慢）