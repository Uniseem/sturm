# Sturm Lab

Sturm Lab 是一个面向多项式教学与研究的工具。  
你可以输入数学表达式或自然语言描述，程序会自动规范化表达式，并给出：

- 不可约性结论（Eisenstein 判别法及平移检验）
- 实根区间估计
- 全部实根数值解（Sturm 序列）
- 函数图像与 LaTeX 显示

**Web 版（推荐）**：React + Neumorphism UI，Python FastAPI 后端复用原有数学核心。  
**桌面版**：PySide6 客户端（仍可用）。

## 适合谁用

- 高数/代数课程作业与演示
- 需要快速验证多项式根分布的用户
- 想把自然语言需求转成标准多项式表达式的用户

## 功能概览

- **智能输入**：支持 `x^2-1`、`3x^3-2x+1` 等非标准输入自动纠正
- **自然语言生成**：如“生成一个四次不可约多项式”
- **不可约性判断**：优先找有理根/可分解情况，再用 Eisenstein 规则判别
- **实根求解**：基于 Sturm 序列求全部实根
- **结果导出**：一键复制 LaTeX、复制实根、导出 CSV（Web）/ xlsx（桌面）
- **可视化**：自动绘制函数图像并标记根位置

## 快速开始（Web 版）

### 1) 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2) 配置 DeepSeek API Key

在 `sturm_app/local_secrets.py` 中填写，或设置环境变量：

```bash
$env:DEEPSEEK_API_KEY="your-api-key"
```

### 3) 启动后端

```bash
python -m uvicorn sturm_app.api.server:app --reload --host 127.0.0.1 --port 8000
```

### 4) 启动前端

```bash
cd web
npm install
npm run dev
```

浏览器打开 [http://localhost:5173](http://localhost:5173)

## 快速开始（桌面版）

```bash
pip install -r requirements.txt
python -m sturm_app.main
```

## 使用示例

可直接输入：

- `x^3 - 2x^2 + 3x - 4`
- `3x^4-5x+2`
- `生成一个四次不可约多项式`

程序会自动转换为 SymPy 兼容格式（如 `x**3 - 2*x**2 + 3*x - 4`）并执行完整分析。

## 下载与发布

- 已发布版本可在 [Releases](https://github.com/FengYuchen1314/sturm/releases) 下载
- 当前首个版本：`v1.0.0`
- 当前 release 使用 **Nuitka** 打包
- 不推荐使用 **PyInstaller** 打包 Windows 版本（更容易被 Windows 安全策略/杀毒软件拦截）

开发者手动发布流程（Nuitka，示例）：

```bash
pip install nuitka
nuitka --onefile --enable-plugin=pyside6 --windows-console-mode=disable --output-dir=dist sturm_app/main.py
# 将 dist 下产物打包为 release.zip（文件名可自定义）
git tag v1.0.1
git push origin v1.0.1
gh release create v1.0.1 release.zip --title "v1.0.1" --notes "Release notes"
```

## 项目结构

```text
sturm/
├─ sturm_app/
│  ├─ api/                  # FastAPI 后端（Web 版）
│  ├─ core/                 # 数学核心逻辑（不可约性、Sturm 序列、求根）
│  ├─ services/             # DeepSeek API 与分析服务
│  ├─ ui/                   # PySide6 桌面界面
│  ├─ workers/              # 后台计算线程
│  ├─ config.py             # 配置读取
│  └─ main.py               # 桌面应用入口
├─ web/                     # React + Tailwind 前端（Neumorphism）
├─ requirements.txt
└─ README.md
```

## 安全说明

- 项目代码中**不内置**任何 API Key
- 请勿把 Key 写入源码、截图或提交到 GitHub
- 建议使用环境变量管理密钥并定期轮换

## 常见问题

**Q: 提示 API Key 未配置？**  
A: 请先设置 `DEEPSEEK_API_KEY`，再重新启动程序。

**Q: 为什么输入 `x^2-1` 也能运行？**  
A: 程序会自动转成 `x**2 - 1` 后再做符号计算。

**Q: release.zip 应该放在哪里？**  
A: 放在项目根目录，然后用 `gh release create ... release.zip` 作为附件上传。

**Q: 为什么文档里强调 Nuitka？**  
A: 当前发布版本由 Nuitka 打包。实践中 PyInstaller 产物在 Windows 环境下更容易触发拦截或误报，因此不作为推荐发布方案。
