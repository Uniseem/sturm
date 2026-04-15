# Sturm Lab

Sturm Lab 是一个基于 PySide6 的多项式分析桌面工具，支持输入数学表达式或自然语言需求，经 DeepSeek 规范化后完成不可约性判断、实根区间估计和全部实根求解。

## 功能特性

- 多项式输入标准化（`x^2-1` 自动转为 `x**2 - 1` 等）
- 自然语言生成多项式（通过 DeepSeek API）
- 不可约性分析（Eisenstein 判别法及平移变换）
- Sturm 序列求全部实根
- 图像可视化与 LaTeX 渲染
- 一键复制结果、导出实根为 `xlsx`

## 技术栈

- Python 3.10+
- PySide6
- SymPy
- NumPy
- Matplotlib
- aiohttp

## 安装与运行

1. 克隆仓库并进入目录：

```bash
git clone <your-repo-url>
cd sturm
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 配置 DeepSeek API Key（推荐使用环境变量）：

```bash
# PowerShell
$env:DEEPSEEK_API_KEY="your-api-key"
```

安全说明：

- 项目代码中不再内置任何 DeepSeek API Key。
- 请勿把 API Key 写入源码、截图或提交到 GitHub。
- 建议使用系统环境变量管理密钥，并定期轮换。

4. 启动应用：

```bash
python -m sturm_app.main
```

## 项目结构

```text
sturm/
├─ sturm_app/
│  ├─ core/                 # 数学核心逻辑（不可约性、Sturm序列、求根）
│  ├─ services/             # DeepSeek API 客户端
│  ├─ ui/                   # PySide6 界面与 LaTeX 组件
│  ├─ workers/              # 异步计算线程
│  ├─ config.py             # 配置加载（含 API Key）
│  └─ main.py               # 应用入口
├─ requirements.txt
├─ pyproject.toml
└─ sturm_widget.spec
```

## 打包（可选）

项目包含 `sturm_widget.spec`，可用 PyInstaller 进行打包：

```bash
pip install pyinstaller
pyinstaller sturm_widget.spec
```

## 发布 Release（GitHub）

可按以下流程创建版本并发布：

```bash
git tag v1.0.0
git push origin v1.0.0
gh release create v1.0.0 --title "v1.0.0" --notes "First release"
```

如果需要附带构建产物（例如 zip/exe）：

```bash
gh release create v1.0.0 dist/sturm.zip --title "v1.0.0" --notes "First release with binaries"
```
