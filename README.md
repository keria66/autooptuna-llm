# AutoOptuna-LLM: 一键式超参数优化助手 (LLM + Optuna)

> 🌟 本项目是一个基于 Flask 的网页应用，结合大语言模型 (LLM) 与 Optuna，自动生成超参数优化脚本，支持用户自定义模型代码上传、自动数据推理、训练逻辑补全，并输出最佳参数。

---

## ✨ 功能特色

- 🔁 **自动识别任务类型**（分类/回归）与目标列信息
- 📊 **支持数据上传**：`.csv` / `.xlsx`
- 🧠 **支持上传用户模型代码**
- ⚙️ **LLM 自动补全训练与超参优化逻辑**
- 🧪 **基于 Optuna 自动搜索最佳参数**
- 🔐 **支持 API Key 浏览器本地保存**
- 📄 **清晰显示执行日志、模型代码、LLM 输出与数据摘要**

---

## 🖥️ 在线演示界面预览

（可在本地运行后访问 `http://localhost:5000`）

![UI Preview Placeholder](image.jpg)

---

## 🚀 快速开始

### 1️⃣ 安装依赖
文件默認會在當前的虛擬環境下運行"python_exec = sys.executable"

如果要啟動本地名為 `venv` 的虛擬環境，請根據你的操作系統選擇對應的指令：

---

### 🪟 Windows：

```bash
venv\Scripts\activate
```

成功後你會看到命令行前綴變成 `(venv)`：

```bash
(venv) E:\your_project_path>
```

---

### 🍎 macOS / 🐧 Linux：

```bash
source venv/bin/activate
```

---

### ✅ 提示啟動成功的標誌：

* 命令行提示符前出現 `(venv)`
* 安裝 `pip list` 只會顯示虛擬環境中的包
* 系統變數 `which python`（Linux/mac）或 `where python`（Windows）會指向 `venv` 目錄下的 Python 可執行檔

---

### ❓ 如果沒創建過 `venv`：

你可以這樣創建一個新的虛擬環境：

```bash
python -m venv venv
```

然後再用上面的方法啟動即可。

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
````

### 2️⃣ 设置 DeepSeek API Key（推荐使用环境变量）

```bash
export DEEPSEEK_API_KEY=your_key_here
```

也可以在网页端通过「API Key 设置」按钮输入并保存至本地浏览器。

---

### 3️⃣ 启动本地服务

```bash
cd auto_optuna_webapp
python app.py
```

默认将在 `http://localhost:5000` 启动服务。

---

## 📁 项目结构说明

```text
autooptuna-llm/
├── auto_optuna_webapp/        # 主应用目录
│   ├── app.py                 # Flask Web App 主入口
│   ├── automated_optuna_logic.py  # 处理 LLM 请求、脚本生成、执行逻辑
│   ├── llm_prompt_builder.py      # ✨ 构建 LLM 提示词（由 LLM 驱动的核心）
│   ├── api_client.py              # 封装 DeepSeek API 客户端初始化逻辑
│   ├── optuna_runner.py           # 执行生成的代码并解析 
│   ├── templates/index.html       # 网页上传界面
│   └── static/
│       ├── style.css              # 页面样式
│       └── script.js              # 表单处理+API Key本地保存
├── dummy_data_for_logic_test     # 内置示例数据集
├── LICENSE                       # 开源协议（MIT）
├── README.md                     # 项目说明文件
└── requirements.txt              # Python依赖
```

---

## 🧪 示例测试

你可以使用提供的 `dummy_data_for_logic_test.csv` 测试上传，并上传如下用户代码（可选）：

```python
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(n_estimators=100, max_depth=5)
```

---

## 🧠 背后机制简述

1. 自动分析上传数据结构（使用 pandas 和 df.info）
2. 构造高质量 Prompt 发送给 LLM（DeepSeek Coder / Chat）
3. 生成完整可执行 Optuna 优化脚本（包含训练、搜索空间、评价指标等）
4. 提取 stdout、stderr、最终 best\_params
5. 展示运行日志、结果与 LLM 响应

---

## 📜 License

本项目基于 MIT 协议开源。详细请见 [LICENSE](./LICENSE) 文件。

---

## 📚 论文/引用（如适用）

> 本项目为以下论文的配套开源仓库：

📄 AutoOptuna: LLM-Assisted Hyperparameter Optimization for User-defined Models
（如有 arXiv 链接请添加）

如在研究中使用，请引用上述工作或附 GitHub 链接。

---

## 🙋‍♀️ 反馈与贡献

如发现 Bug、功能建议，欢迎提 Issue 或 Pull Request。
你也可以发送邮件至作者联系学术合作。

---

