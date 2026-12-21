# 湖南师范大学 量子力学 历年真题重制版（2001–2024）

仅收录**题干**（不含解答），以 XeLaTeX 重制排版，成品为 `main.pdf`。

- **收录年份**：2001–2002、2004–2024（共 23 个年份；缺 2003）
- **原始截图**：`原始截图/qzYYYY_pK.png`（2004、2005、2021–2024 已按 200 dpi 导出并逐页人工校对）

## 原卷存疑记录（忠实转录，未静默修改）

- **2004 年第三题(1)**：原卷手写公式作 $E = \int \mathrm{d}^3 x \left[\frac{\hbar^2}{2m}\nabla\psi^*\cdot\nabla\psi + \psi^*\nabla\psi\right]$，末项疑为 $\psi^* V \psi$ 之笔误。
- **2004 年第六题提示**：题干用 $\omega_0$，提示中写作 $\alpha = (\mu\omega/\hbar)^{1/2}$。
- **2005 年第六题**：原卷波函数径向部分写作 $R_{12}(r)$，疑为 $R_{21}(r)$ 之笔误。

## 编译命令

```powershell
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```
