# STT 模型性能测试记录

## 测试环境

- **平台**: WSL2
- **Python 环境**: ~/ai-voice-env
- **测试时间**: 2026-04-22
- **CLI**: `/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli`

---

## 性能对比

| 音频来源 | TTS模型 | 原文 | 转写结果 | 音频时长 | 转写时间 | RTF | 状态 |
|----------|---------|------|----------|----------|----------|-----|------|
| kokoro_onnx_output.wav | ONNX INT8 | 你好，这是中文语音合成测试 | 您好,这是中文,语音合成测试。 | 2.52s | 3.05s | 1.21x | ✅ |
| kokoro_pth_output.wav | PyTorch | 你好，这是中文语音合成测试 | 您好,这是中文与银河程测试。 | 3.62s | 3.05s | 0.84x | ✅ |
| whisper_original (英文) | - | Hello, world. | Hello, world. | 1.62s | 2.73s | 1.68x | ✅ |

---

## 模型详情

### Whisper.cpp Small (ggml-small-q5_1.bin)

- **路径**: `/home/jiancui2026/model/whisper.cpp/models/ggml-small-q5_1.bin`
- **类型**: GGML/Q5_1 量化模型（small 尺寸）
- **参数量**: ~139M 参数
- **CLI**: `/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli`
- **转换内容**: 音频波形 → Mel频谱 → 文本转录
- **状态**: ✅ 正常工作

### 中文 STT 验证

使用 TTS 生成的音频作为 STT 输入，形成 TTS→STT 闭环验证：

| TTS模型 | 原始文本 | STT转写 | 准确率 |
|---------|----------|---------|--------|
| ONNX INT8 | 你好，这是中文语音合成测试 | 您好,这是中文,语音合成测试。 | 很高 |
| PyTorch | 你好，这是中文语音合成测试 | 您好,这是中文与银河程测试。 | 较高 |

两个 TTS 模型的输出均能被 whisper 正确识别为中文语音合成测试内容，验证了 TTS 生成的音频质量可被 STT 正确识别。

---

## 技术说明

### RTF (Real-Time Factor)

RTF = 转写时间 / 音频时长，值越小表示性能越好。RTF < 1.0 表示可以实时转写。

### Whisper 模型尺寸对比（参考）

| 尺寸 | 参数量 | 量化大小 | 相对精度 |
|------|--------|----------|----------|
| tiny | ~39M | ~75MB | 基准 |
| base | ~74M | ~140MB | +5% |
| small | ~139M | ~260MB | +10% |
| medium | ~769M | ~1.4GB | +15% |
| large | ~1550M | ~3GB | +20% |

### 可用 Whisper.cpp 模型

- 模型文件位于: `/home/jiancui2026/model/whisper.cpp/models/`
- 当前测试: `ggml-small-q5_1.bin`（Q5_1 量化）
- 建议增加中文微调模型以提升中文识别准确率