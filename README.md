# AniForge — Universal Style Animation Engine
将任意图片/视频一键动漫化/漫画化，并尽量保持原始人物与场景结构。支持多风格（如 Tom & Jerry、Rick and Morty、日系动漫、赛博朋克等），并提供“主程序自检 + 环境一键修复 + 可扩展风格插件机制”。

---

## 🔭 核心目标
- **输入**：单张图片或整段视频  
- **选择**：目标风格（风格参数可配置/可热插拔扩展）  
- **输出**：风格化的图片或视频（保持构图与主体一致性）  
- **一致性**：视频侧支持时间一致性（将在后续轮次接入）  
- **开发体验**：主程序自检、环境检测、一键补齐依赖；所有代码含逐行注释；严禁提交二进制/权重文件

---

## 🧱 项目结构（首轮）
```

aniForge/
├─ main.py                         # 主程序：统一入口、可调用项目各模块进行自检/干跑
├─ modules/
│  ├─ env_check.py                 # 环境检测：Python/包/FFmpeg/CUDA/GPU 等
│  ├─ bootstrap_env.py             # 环境一键补齐：自动安装缺失依赖（可交互/可强制）
│  ├─ input_loader.py              # 输入解析：图片/视频元信息抽取
│  ├─ style_selector.py            # 风格注册/选择/参数管理（插件式）
│  ├─ style_transfer.py            # 风格转换引擎（首轮为占位/日志，后续接入 SD/ControlNet/AnimateDiff）
│  └─ output_manager.py            # 输出管理：命名、目录、格式化导出（首轮占位）
├─ configs/
│  ├─ styles.toml                  # 风格清单与默认参数（可扩展）
│  └─ pipeline.toml                # 推理/一致性/性能参数（后续轮次生效）
├─ assets/
│  ├─ models/                      # （空）模型权重存放（**不提交**）
│  └─ samples/                     # 示例输入（仅占位的空目录）
├─ tests/
│  └─ smoke_cases/                 # 冒烟用的占位输入清单（路径说明，不含二进制）
├─ .gitignore                      # 忽略：assets/models/*、输出产物、虚拟环境等
├─ requirements.txt                # 依赖清单（首轮最小集合）
└─ README.md

````

> 版本约束：首轮仅做“流程打通 + 自检 + 干跑日志”，**不含任何模型权重、不过度依赖重型库**。后续轮次逐步引入 `torch/diffusers/ffmpeg` 等。

---

## 🧰 功能清单（按模块）
### 1) 环境检测（`modules/env_check.py`）
- 检测：
  - Python 版本、平台信息
  - 关键包是否可导入（首轮：`toml`, `opencv-python`（可选）, `ffmpeg` 是否可执行）
  - 是否存在 GPU/CUDA（仅探测，不强制）
- 产物：
  - 控制台表格报告
  - JSON 报告（`./env_report.json`）

### 2) 一键补齐（`modules/bootstrap_env.py`）
- 根据检测结果，自动 `pip install` 缺失依赖
- 可选参数：`--yes` 静默安装、`--cpu-only` 跳过 CUDA 相关
- 仅修改 Python 依赖，不下载任何模型权重

### 3) 输入解析（`modules/input_loader.py`）
- 判断文件类型（图片/视频）
- 提取元信息：
  - 图片：尺寸、色彩模式
  - 视频：时长、帧率、分辨率、总帧数（若本机有 ffprobe 则读取，否则降级）

### 4) 风格选择（`modules/style_selector.py`）
- 从 `configs/styles.toml` 读取风格清单与参数（可扩展）
- 提供风格注册机制（后续可自动加载 `styles/` 目录下的插件 Python 文件）

### 5) 风格转换引擎（`modules/style_transfer.py`）
- **首轮**：仅打印“风格转换流程”日志（dry-run），不做实际推理
- **后续轮次**：接入 Stable Diffusion / ControlNet / IP-Adapter / AnimateDiff，含：
  - 图像风格迁移
  - 视频逐帧生成 + 时间一致性（光流/插帧/噪声再利用）
  - 可中断/续跑

### 6) 输出管理（`modules/output_manager.py`）
- 组织输出目录：`runs/{datetime}/{style}/...`
- 命名规则、扩展名与后缀管理（首轮仅目录/路径占位）

### 7) 主程序（`main.py`）
- 子命令：
  - `check`：运行环境检测并生成 `env_report.json`
  - `fix`：一键补齐依赖（支持 `--yes`）
  - `dryrun`：以指定输入与风格跑一遍“流程日志”（不实际推理）
- 可选统一参数：`--input`, `--style`, `--output`

---

## 🧭 使用方法
### 0) 克隆与虚拟环境
```bash
git clone <your-repo-url> aniForge
cd aniForge
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
````

### 1) 环境检测

```bash
python main.py check
# 生成 ./env_report.json
```

### 2) 一键补齐依赖

```bash
# 交互式
python main.py fix
# 静默安装
python main.py fix --yes
```

### 3) 干跑流程（不做推理，仅打印每一步）

```bash
python main.py dryrun --input ./assets/samples/sample.jpg --style RickAndMorty --output ./runs/dryrun_out.png
python main.py dryrun --input ./assets/samples/sample.mp4 --style TomAndJerry --output ./runs/dryrun_out.mp4
```

> **重要**：首轮不生成任何二进制产物（不写入真正的图片/视频），仅创建输出路径与日志文本；后续轮次接入推理后再实际写文件。

---

## 🧩 配置

* `configs/styles.toml`（示例）

```toml
[styles.RickAndMorty]
line_weight = 1.4
saturation = 1.2
edge_smooth = 0.3
prompt = "cel-shaded, thick outlines, flat shading, sci-fi palette"

[styles.TomAndJerry]
line_weight = 1.8
saturation = 1.1
edge_smooth = 0.2
prompt = "classic cartoon, slapstick, vintage color palette"
```

---

## 📈 项目大纲（Roadmap）

**Phase 0（当前）**：基础骨架 + 自检 + 干跑
**Phase 1**：接入图像风格迁移（SD + 控制模块），首批风格可用
**Phase 2**：视频逐帧 + 时间一致性（光流/插帧/latent reuse）
**Phase 3**：UI（Gradio/Streamlit/本地桌面） + 队列/中断/续跑
**Phase 4**：风格插件 SDK（第三方作者可扩展风格包）
**Phase 5**：模型/权重/缓存与加速策略、低显存优化、批处理
**Phase 6**：商用合规选项（版权提示、风格侵权检测建议模块）

---

## 📝 每轮更新（持续追加本区块）

### Round 1（当前提交）

* 新增：项目骨架、逐行注释代码模板、.gitignore、最小 requirements
* 功能：环境检测、自修复（pip 级）、输入解析、风格配置读取、主程序干跑
* 合规：不含任何二进制或权重；不写入真实媒体文件

> **要求**：之后每一轮都将把“本轮新增/调整/迁移/兼容性”等内容补充在此区块。

---

## 🔒 合规与风险提示

* 请确保你拥有输入图片/视频与目标风格的合法使用权。
* 对于“特定作品外观高度还原”的风格，请审慎评估版权与肖像权风险。
* 提供“原创风格”选项与“受某类风格启发”表述更安全。

---

## 🤝 贡献

* 统一使用 `black`/`ruff` 格式化与检查（后续轮次加入）
* PR 请附带：变更说明、影响模块、测试方法与截图（如适用）

---

## 🧪 测试与冒烟

* `tests/smoke_cases/` 仅存放 **路径说明文本**，不含样本媒体
* 本地测试：用你自己的小图/短视频，先 `check` → `fix` → `dryrun`

---

## 🗑️ 输出与忽略

* `.gitignore` 默认忽略：

  * `assets/models/*`、`runs/*`、`.venv/`、`__pycache__/`、`*.mp4`、`*.png` 等
* **请勿提交任何二进制文件或权重至仓库**

---

````

---
