# AI Voice 项目操作手册

## 环境准备

### Python 虚拟环境

```bash
source ~/ai-voice-env/bin/activate
```

> **注意**: 必须在虚拟环境下运行所有测试脚本。

### 依赖检查

```bash
source ~/ai-voice-env/bin/activate
python -c "import kokoro_onnx; import soundfile; import onnxruntime; print('OK')"
```

---

## 测试脚本运行流程

### 标准流程

```bash
cd /home/jiancui2026/ai-voice
source ~/ai-voice-env/bin/activate

# 运行单个测试
python test_whisper.py
python test_kokoro_pth.py
python test_kokoro_gguf.py
python test_kokoro_onnx.py
```

### 自动运行全部测试

```bash
cd /home/jiancui2026/ai-voice
source ~/ai-voice-env/bin/activate

for script in test_whisper.py test_kokoro_pth.py test_kokoro_gguf.py test_kokoro_onnx.py; do
    echo "=== Running $script ==="
    python "$script" 2>&1 | grep -v "UserWarning\|FutureWarning\|Could not find a CPU kernel"
    echo ""
done
```

---

## 调试自动化循环

### 通用调试流程

1. **运行测试，捕获错误输出**
   ```bash
   cd /home/jiancui2026/ai-voice
   source ~/ai-voice-env/bin/activate
   python <test_script>.py 2>&1
   ```

2. **分析错误类型**

   | 错误类型 | 典型表现 | 处理方式 |
   |----------|----------|----------|
   | 模块导入失败 | `ModuleNotFoundError` | 安装依赖 `pip install xxx` |
   | 文件不存在 | `FileNotFoundError` | 检查路径，更新配置 |
   | 数据类型不匹配 | `dtype mismatch` | 转换 dtype (e.g. `int64`→`float32`) |
   | Shape 不匹配 | `cannot reshape` | 分析实际 shape，调整 reshape 参数 |
   | NaN 输出 | `nan` in audio | 换用其他量化精度模型 |
   | 超时 | `TimeoutExpired` | 检查 CLI 参数是否正确（如 `--n-threads`） |

3. **定位代码问题**
   - 读取测试脚本，分析输入数据流
   - 单独运行问题代码段，缩小范围
   - 打印中间变量 shape/dtype/value 验证

4. **修复并重新运行**

### Kokoro ONNX 调试示例

典型问题及解决方法：

```bash
# 问题1: Voice file shape 不匹配
# 原因: .bin 是 raw float32，不是 numpy pickle
# 解决: 用 fromfile 读取后 reshape

python -c "
import numpy as np
voices_raw = np.fromfile('/path/to/voice.bin', dtype=np.float32)
style = voices_raw.reshape(510, 256)[0:1, :]  # 取第一行 -> (1, 256)
"

# 问题2: Speed dtype 不匹配
# 原因: 模型期望 float32，代码传入 int32
# 解决: 强制转换

speed_arr = np.array([1.0], dtype=np.float32)

# 问题3: FP16 模型产生 NaN
# 原因: FP16 动态范围不足，长序列下溢
# 解决: 换用 INT8 模型

# 问题4: trim_audio 返回 tuple
# 原因: 函数返回 (audio,) 而非直接 audio
# 解决:

trimmed = trim_audio(audio)
audio = trimmed[0] if isinstance(trimmed, (list, tuple)) else trimmed

# 问题5: Chinese 音素化 (kokoro-onnx 用 espeak，不支持中文)
# 解决: 使用 misaki

from misaki import zh as misaki_zh
g2p = misaki_zh.ZHG2P(version='1.1')
phonemes, _ = g2p(text)
ids = [vocab[p] for p in phonemes if p in vocab]
tokens = [0, *ids, 0]
```

### Whisper.cpp 调试示例

```bash
# 检查 CLI 支持的参数
/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli --help

# 常用参数
-t 8        # 8线程
-np         # 不打印进度
-otxt       # 输出文本
-of /path   # 输出文件路径

# 错误: unknown argument: --output-format
# 解决: 用 -otxt 代替
```

### TTS.cpp GGUF 调试示例

```bash
# 问题: 超时无响应
# 原因: 默认线程数不足，需要显式指定

# 解决: 添加 --n-threads 参数
tts-cli --model-path xxx.gguf --prompt "Hello" --save-path out.wav \
    --voice af_heart --n-threads 8
```

---

## 性能测试流程

### STT 性能测试

```bash
cd /home/jiancui2026/ai-voice
source ~/ai-voice-env/bin/activate
python -c "
import subprocess, time, soundfile as sf

cli = '/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli'
model = '/home/jiancui2026/model/whisper.cpp/models/ggml-small-q5_1.bin'
audio = '/path/to/audio.wav'
out_txt = '/tmp/whisper_out'

d, sr = sf.read(audio)
dur = len(d) / sr

start = time.time()
r = subprocess.run([cli, '-m', model, '-f', audio, '-otxt', '-of', out_txt, '-t', '8', '-np'],
    capture_output=True, text=True)
elapsed = time.time() - start

transcribed = open(out_txt + '.txt').read().strip()
rtf = elapsed / dur if dur > 0 else 0

print(f'转写: {transcribed!r}')
print(f'时间: {elapsed:.2f}s, RTF: {rtf:.2f}x')
"
```

### TTS 性能测试

```bash
cd /home/jiancui2026/ai-voice
source ~/ai-voice-env/bin/activate
python -c "
import subprocess, time, soundfile as sf

# GGUF 版本
cli = '/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli'
model = '/home/jiancui2026/model/kokoro/gguf/Kokoro_no_espeak_Q8.gguf'
out = '/home/jiancui2026/ai-voice/output/gguf_output.wav'

start = time.time()
r = subprocess.run([cli, '--model-path', model, '--prompt', 'text',
    '--save-path', out, '--voice', 'af_heart', '--n-threads', '8'],
    capture_output=True, text=True)
elapsed = time.time() - start

d, sr = sf.read(out)
dur = len(d) / sr
rtf = elapsed / dur

print(f'生成时间: {elapsed:.2f}s, RTF: {rtf:.2f}x')
"
```

---

## 性能文档自动生成模板

### TTS 性能文档结构

```markdown
# TTS 模型性能测试记录

## 测试环境
- 平台: WSL2
- Python 环境: ~/ai-voice-env
- 测试时间: YYYY-MM-DD

## 性能对比总览
| 模型 | 精度 | 生成时间 | 音频时长 | RTF | 状态 | 支持语言 |
|------|------|----------|----------|-----|------|----------|

## 模型详情

### 1. [模型名称] ([文件路径])
- 类型:
- 精度:
- 文件大小:
- 转换内容:
- 音频输出:
- RTF:
- 状态:
- 备注:

## 技术说明
- RTF 计算方式
- 各实现对比
- 推荐方案
```

### STT 性能文档结构

```markdown
# STT 模型性能测试记录

## 测试环境
- 平台: WLSL2
- Python 环境: ~/ai-voice-env
- 测试时间: YYYY-MM-DD

## 性能对比
| 音频来源 | TTS模型 | 原文 | 转写结果 | 音频时长 | RTF | 状态 |

## 模型详情

### Whisper.cpp [模型名称]
- 路径:
- 类型:
- 转换内容:
- 状态:

### 中文 STT 验证
使用 TTS 输出作为 STT 输入进行闭环验证。

## 技术说明
- RTF 计算方式
- Whisper 模型尺寸对比
```

### 生成步骤

1. 运行所有测试脚本，收集 RTF、时间、输出结果
2. 对 STT，额外用 TTS 生成的音频做中文转写验证
3. 填充模板，输出到 `PERFORMANCE_TTS.md` 和 `PERFORMANCE_STT.md`

---

## 重要操作约束

| 约束 | 说明 |
|------|------|
| 必须激活虚拟环境 | `source ~/ai-voice-env/bin/activate` 在所有操作前执行 |
| grep 过滤日志 | stderr 包含大量 onnxruntime/cuda 警告，用 `grep -v "Could not find a CPU kernel"` 过滤 |
| TTS.cpp 必须加线程参数 | `--n-threads 8`，否则超时 |
| Whisper CLI 参数名 | 用 `-otxt` 不是 `--output-format` |
| ONNX voice 文件是 raw float32 | 不是 numpy pickle，需 `fromfile` + `reshape` |
| 中文音素化用 misaki | kokoro-onnx 内置 espeak 不支持中文 |
| FP16 ONNX 不稳定 | 长文本产生 NaN，用 INT8 模型 |
| trim_audio 返回 tuple | 需取 `trimmed[0]` |

---

## 文件路径速查

| 类型 | 路径 |
|------|------|
| 项目根目录 | `/home/jiancui2026/ai-voice/` |
| Python 环境 | `~/ai-voice-env/` |
| 测试脚本 | `/home/jiancui2026/ai-voice/test_*.py` |
| Kokoro PyTorch | `/home/jiancui2026/model/kokoro/pth/` |
| Kokoro GGUF | `/home/jiancui2026/model/kokoro/gguf/` |
| Kokoro ONNX | `/home/jiancui2026/model/kokoro/onx/` |
| Whisper.cpp CLI | `/home/jiancui2026/model/whisper.cpp/build/bin/whisper-cli` |
| Whisper.cpp 模型 | `/home/jiancui2026/model/whisper.cpp/models/` |
| TTS.cpp CLI | `/home/jiancui2026/model/TTS.cpp/build/bin/tts-cli` |
| 输出目录 | `/home/jiancui2026/ai-voice/output/` |
| TTS 性能文档 | `/home/jiancui2026/ai-voice/PERFORMANCE_TTS.md` |
| STT 性能文档 | `/home/jiancui2026/ai-voice/PERFORMANCE_STT.md` |