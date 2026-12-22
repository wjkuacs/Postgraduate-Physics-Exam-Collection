# AGENTS.md — 物理考研真题整理与 LaTeX 重制工作流

本文件记录本项目（`d:\Work\考研物理真题整理`）的强制规范、目录约定、原件分类规则，以及将扫描 PDF 补全至现有 LaTeX 重制版的标准流程。

---

## 一、核心强制规范

> **强制要求：扫描 PDF 转为 LaTeX 时，必须使用 `xiaomi-ocr`。**

1. **指定 OCR 工具**：凡是将扫描版 PDF（含图片型 PDF、手写扫描件及含公式的印刷体 PDF）转换为 LaTeX 时，**必须**通过本地 `xiaomi-ocr`（MCP 工具 `ocr_image` / `ocr_pdf` 或直接调用 `mcp_ocr_server.ocr_image`）完成识别。
2. **禁止擅自替代**：**严禁**跳过 `xiaomi-ocr` 直接仅凭视觉目测抄写，也**严禁**改用 `pytesseract`、`pdfplumber` 或其他 OCR 工具/方案替代。
3. **故障处理原则**：若本地 Ollama 服务未监听或 MCP 工具未挂载，按第三节第 3 步启动服务或直接用脚本调用 `mcp_ocr_server.ocr_image`；若仍失败，须立即停止并向用户报告原因，**不得**擅自降级为其他识别方式。
4. **强制人工/视觉校对**：`xiaomi-ocr` 输出仅作为初始草稿，**必须**对照 200 dpi 原始截图逐字逐式校对后，才能写入 `chapter/YYYY.tex`。

---

## 二、目录结构与原件分类规则

```text
考研物理真题整理/
├── 原件/                      # 原始下载的 PDF / DOCX（只读保留，禁止删改）
├── 分类后原件/                # 按「学校 / 科目」分类复制后的原件
│   └── <学校全称>/
│       ├── 普通物理/
│       └── 量子力学/
├── 普通物理/                  # 各校普通物理 LaTeX 重制版
│   └── <学校全称>普通物理<起始年>年-<结束年>年/
├── 量子力学/                  # 各校量子力学 LaTeX 重制版
│   └── <学校全称>量子力学<起始年>年-<结束年>年/
└── AGENTS.md                  # 本工作流说明
```

- **常见高校简称归一化**：`北师大`→`北京师范大学`、`哈工大`→`哈尔滨工业大学`、`华东师大`→`华东师范大学`、`湖师大`→`湖南师范大学`（须核对首页确认非湖北师大）、`西安交大`→`西安交通大学`、`中科大`→`中国科学技术大学`、`中科院`→`中国科学院大学`。
- **多校汇总与未标注文件**：多校合集归入 `各大院校汇总/<科目>/`；无法从文件名及首页确认学校的文件暂存 `未标注学校/<科目>/`。
- **去重规则**：仅当两个文件 **MD5 哈希完全一致**时跳过重复副本；文件名相似但哈希不同的文件须全部保留。
- **科目判定**：含 `量子力学` / `量子真题` / `量子导论` 等归入 `量子力学`；含 `普通物理` / `普物综合` / `物理学基础`（须核对首页确认）等归入 `普通物理`。

---

## 三、真题补全标准流程（`xiaomi-ocr` + LaTeX 重制）

### 第 1 步：盘点可补全年份
1. 查看目标重制版 `chapter/` 目录下已有的 `YYYY.tex`。
2. 检查 `分类后原件/<学校>/<科目>/` 下的单年文件与**历年汇总 PDF**（优先读取 PDF 目录/前几页，确认是否包含缺失年份）。
3. 记录待补全的年份及对应的 PDF 页码范围。

### 第 2 步：导出 200 dpi 原始页面截图
按目标重制版的命名规范导出到 `原始截图/` 目录（量子力学用 `qzYYYY_pK.png`，普通物理用 `physYYYY_pK.png`）：

```python
import os, pymupdf

pdf_path = r"<汇总或单年PDF路径>"
out_dir = r"<重制版目录>\原始截图"
doc = pymupdf.open(pdf_path)
for pnum, year in [(4, 1991), (5, 1992)]:  # pnum 为 1-based PDF 页码
    pix = doc[pnum - 1].get_pixmap(dpi=200)
    pix.save(os.path.join(out_dir, f"qz{year}_p1.png"))
```

### 第 3 步：启动本地 Ollama 并调用 `xiaomi-ocr` 扫描（强制）
1. 本机 MCP 配置（`~/.gemini/antigravity/mcp_config.json`）已接入 `xiaomi-ocr`：
   - 解释器：`C:\Users\UserName\.xiaomi-ocr-venv\Scripts\python.exe`
   - 服务脚本：`D:\Program Files\Xiaomi-OCR-0\skills\xiaomi-ocr\mcp_ocr_server.py`
   - 后端：`XIAOMI_OCR_BACKEND=ollama`，地址 `http://127.0.0.1:11434/v1`
   - 模型：`XIAOMI_OCR_MODEL=longwayxu/xiaomi-ocr-0:bf16`
   - 仓库：`XIAOMI_OCR_REPO=D:\Program Files\Xiaomi-OCR-0`
   - 版面检测设备：`XIAOMI_OCR_LAYOUT_DEVICE=cpu`
2. 确保 Ollama 已在本地运行（未监听 `127.0.0.1:11434` 时先执行 `ollama serve`）。
3. 扫描模式选择：
   - **单栏排版的印刷体真题、手写扫描件、复杂公式混排页**：优先使用 `mode="page"`（避免版面切分截断行内公式或手写连笔）。
   - **规则多栏印刷文档**：可使用 `mode="region"`。
4. 调用 `xiaomi-ocr` 的 `ocr_image` / `ocr_pdf` 工具获取初始 Markdown OCR 草稿。若当前会话未挂载 MCP 工具，按如下环境直接调用：

```powershell
$env:XIAOMI_OCR_LOCAL_URL = "http://127.0.0.1:11434/v1"
$env:XIAOMI_OCR_MODEL = "longwayxu/xiaomi-ocr-0:bf16"
$env:XIAOMI_OCR_REPO = "D:\Program Files\Xiaomi-OCR-0"
$env:XIAOMI_OCR_BACKEND = "ollama"
$env:XIAOMI_OCR_LAYOUT_DEVICE = "cpu"
$env:PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK = "True"
$env:PYTHONIOENCODING = "utf-8"
& "C:\Users\UserName\.xiaomi-ocr-venv\Scripts\python.exe" -c '
import sys
sys.path.insert(0, r"D:\Program Files\Xiaomi-OCR-0\skills\xiaomi-ocr")
import mcp_ocr_server
res = mcp_ocr_server.ocr_image(image_path=r"<截图路径>", mode="page", max_tokens=4096)
print(res.get("markdown", res) if isinstance(res, dict) else res)
'
```

### 第 4 步：对照 200 dpi 截图逐题人工/视觉校对（强制）
> **重要**：Ollama BF16 后端的公式识别可能出现上下标错位、算符 `\hat{}` 丢失、字母形近替换（如 `\varphi`/`\psi`、`[\cdot,\cdot]`/`\{\cdot,\cdot\}`、`\ket`/`\bra`、`+`/`-`）或中文漏字。**必须**将 `xiaomi-ocr` 的 OCR 草稿与 `原始截图/` 下的原图逐字逐式核对后，才能写入 `chapter/YYYY.tex`。

核对重点：
- 只录**题干**，严禁混入「解：」「答案」「分析」「联立」等解答内容；原题自带的「提示：……」保留。
- 忠实转录原卷符号、分值、常数和单位；原卷明显疑为笔误之处须记录到 `README.md` 的存疑说明中，不静默篡改。
- 若原题含必要示意图，用 TikZ（`figbox` 环境及 `main.tex` 预定义样式）重绘，并加注释 `% 原图：原始截图/qzYYYY_pK.png`。
- 辨认不清之处标记 `\textsf{【不清】}`，不得凭猜测补全。

### 第 5 步：写入 `chapter/YYYY.tex` 并接入 `main.tex`
遵循重制版目录内的 `整理规范.md`（每道大题使用 `\item \begin{minipage}[t][0.43\textheight][t]{\linewidth} ... \end{minipage}\vfill`，通常每页两道大题，每两题后加 `\newpage`）：
1. 新增 `chapter/YYYY.tex`（文件头注释写明来源与 `原始截图/` 路径，正文以 `\yearhead{YYYY}` 和 `\begin{timu}...\end{timu}` 组织）。
2. 在 `main.tex` 中按年份升序插入 `\input{chapter/YYYY.tex}`，并视需要更新封面年份范围和页眉 `\fancyhead[R]`。
3. 使用 `main.tex` 统一宏：`\ket{}`、`\bra{}`、`\braket{}{}`、`\ketbra{}{}`、`\expv{}`、`\ii`、`\dd`、`\hat{}`、`wen`（原卷为 `1. 2.` 时写 `\begin{wen}[label=\arabic*.]`）。

### 第 6 步：自检与编译验收
1. 运行结构自检脚本（检查大题数、小问数、截图引用、疑似解答残留及 `【不清】`）：
   ```powershell
   python "工具/verify.py"
   ```
2. 单年隔离编译（可选）：
   ```powershell
   pwsh -File "工具/check.ps1" -Year 1991
   ```
3. 全册编译两遍以更新目录与页码：
   ```powershell
   xelatex -interaction=nonstopmode main.tex
   xelatex -interaction=nonstopmode main.tex
   ```
4. 确认日志中**无编译错误、无 `Missing character`**。
5. 同步更新项目内的 `说明.tex` 与 `README.md`（年份范围、大题/小问总数、页数、缺年说明及存疑记录）。

---

## 四、当前已完成进度（吉林大学示例）

- **分类归档**：`原件/` 共 193 个文件已分类复制到 `分类后原件/`（共 189 个，跳过 4 个 MD5 完全一致的重复副本）。
- **吉林大学普通物理**：现有 `普通物理/吉林大学普通物理2000年-2026年/`（`分类后原件/吉林大学/普通物理/` 仅含 2017 年，已覆盖，暂无新增年份）。
- **吉林大学量子力学**：已通过 `xiaomi-ocr` 扫描并逐页对照原图校对，从 `分类后原件/吉林大学/量子力学/吉林大学量子力学.pdf` 补全 **1991、1992、1993、1999** 四个年份，当前共 **31 年、160 道大题、299 个小问**（缺 1994–1998 年）。
