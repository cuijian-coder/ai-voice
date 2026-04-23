# Kokoro ONNX 模型性能测试记录

## 测试环境

- **平台**: WSL2
- **Python 环境**: ~/ai-voice-env
- **测试时间**: 2026-04-22
- **测试文本**: "你好，这是中文语音合成测试"
- **语音文件**: zf_001.bin
- **采样率**: 24000 Hz

## 测试文本详情

- **原始文本**: 你好，这是中文语音合成测试
- **音素 (misaki ZHG2P)**: ㄋㄧ2ㄏㄠ3, ㄓㄜ4/ㄕ十4/ㄓ中1文2/ㄩ3阴1/ㄏㄜ2ㄔㄥ2/ㄘㄜ4ㄕ十4
- **Token IDs**: [0, 73, 127, 172, 88, 108, 169, 3, 16, 23, 140, 173, 7, 95, 144, 173, 7, 23, 155, 171, 166, 172, 7, 137, 169, 151, 171, 7, 88, 140, 172, 94, 124, 172, 7, 97, 140, 173, 95, 144, 173, 0] (共 42 个)

## 模型性能对比

| 模型 | 状态 | 生成时间 | 音频时长 | RTF | 输出文件 |
|------|------|----------|----------|-----|----------|
| model_fp16.onnx | ❌ FAILED (NaN) | - | - | - | - |
| model_int8.onnx | ✅ SUCCESS | 3.99s | 2.52s | 1.58x | kokoro_onnx_model_int8.wav |

## 模型详情

### model_fp16.onnx
- **路径**: /home/jiancui2026/model/kokoro/onx/model_fp16.onnx
- **精度**: FP16 (半精度浮点)
- **文件大小**: ~164 MB
- **状态**: ❌ 不推荐使用
- **问题**: 对于较长文本（>8个音素）产生 NaN 值，数值不稳定
- **原因分析**: FP16 动态范围不足以处理长序列的中间计算结果，导致下溢

### model_int8.onnx
- **路径**: /home/jiancui2026/model/kokoro/onx/model_int8.onnx
- **精度**: INT8 (整数量化)
- **文件大小**: ~127 MB
- **状态**: ✅ 推荐使用
- **性能**: RTF 1.58x，生成 2.52 秒音频耗时 3.99 秒

## 技术说明

### 语音文件格式
- `.bin` 文件为原始 float32 二进制数据，非 numpy pickle
- zf_001.bin: 522240 bytes = 130560 float32 elements = 510×256
- 使用时需 reshape 为 (510, 256)，取第一行 [0:1, :] 得到 shape (1, 256) 作为 style 输入

### ONNX 模型输入
- **input_ids**: shape [1, N], dtype int64, N 为 token 数量
- **style**: shape [1, 256], dtype float32
- **speed**: shape [1], dtype float32

### ��文音素化
- 使用 `misaki.zh.ZHG2P(version='1.1')` 进行中文到音素的转换
- Token ID 通过 config.json 中的 vocab 映射表获取
- 序列首尾需添加 0 (padding token)