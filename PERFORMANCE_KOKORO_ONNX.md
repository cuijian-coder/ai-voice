# Kokoro ONNX 模型性能测试记录

## 测试环境

- **平台**: WSL2
- **Python 环境**: ~/ai-voice-env
- **测试时间**: 2026-04-23
- **测试文本**: "你好，我的腰疼"
- **语音文件**: zf_001.bin
- **采样率**: 24000 Hz

## 测试文本详情

- **原始文本**: 你好，我的腰疼
- **音素 (misaki ZHG2P)**: ㄋㄧ2ㄏㄠ3/ㄨㄛ2/ㄧ1ㄠ3腰1疼2
- **Token IDs**: 42 tokens

## 模型性能对比

| 模型 | 状态 | 生成时间 | 音频时长 | RTF | 输出文件 |
|------|------|----------|----------|-----|----------|
| model_fp16.onnx | ❌ FAILED (NaN) | - | - | - | - |
| model_int8.onnx | ✅ SUCCESS | 7.25s | 1.47s | 4.92x | kokoro_onnx_model_int8.wav |

## TTS→STT 验证

| 音频来源 | TTS模型 | 原始文本 | STT转写 | 准确率 |
|----------|---------|----------|---------|--------|
| kokoro_onnx_output.wav | ONNX INT8 | 你好，我的腰疼 | 你好我的腰疼 | 很高 |

## 技术说明

### 语音文件格式
- `.bin` 文件为原始 float32 二进制数据，非 numpy pickle
- zf_001.bin: 522240 bytes = 130560 float32 elements = 510×256
- 使用时需 reshape 为 (510, 256)，取第一行 [0:1, :] 得到 shape (1, 256) 作为 style 输入

### ONNX 模型输入
- **input_ids**: shape [1, N], dtype int64, N 为 token 数量
- **style**: shape [1, 256], dtype float32
- **speed**: shape [1], dtype float32

### 中文音素化
- 使用 `misaki.zh.ZHG2P(version='1.1')` 进行中文到音素的转换
- Token ID 通过 config.json 中的 vocab 映射表获取
- 序列首尾需添加 0 (padding token)