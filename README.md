# Raricy Fanyi (本地离线翻译)

一个不依赖外部前端资源（无外链）的本地翻译网站：
- 后端：Python + Flask（可在 9198 端口运行）
- 翻译：优先使用离线的 Argos Translate 模型；若无可用模型，使用简易字典兜底（仅少量中英词语）。
- 前端：自适应移动端，无任何外部 CSS/JS/CDN 链接。

## 快速开始

1. 创建虚拟环境并安装依赖

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. 下载所需语言模型（优先与英文相关的方向）

- 单对方向（示例：英->中）
```bash
python download_models.py en zh
```
- 四语互译（仅英语相关对，会用于运行时中转）
```bash
python download_quartet_models.py
```

> 说明：目前官方索引对部分语言方向缺少模型（如 zh->ja、ru->ja 等）。本项目在运行时自动采用英文中转：例如 zh->ja 会先 zh->en 再 en->ja。

3. 启动服务（9198 端口）

```bash
python app.py
```

访问：`http://127.0.0.1:9198/`

同局域网中的手机可通过你的电脑局域网 IP 访问（因为绑定了 `0.0.0.0`）。

## 功能说明

- 已安装的方向会直接离线整句翻译。
- 未安装的非英文方向，将自动通过英文进行中转翻译（zh->en->ja 之类）。
- 若某方向既无模型也无法通过英文中转，则会回退到极简词典（仅中英少量词条）。

## 目录结构

- `app.py`：Flask 入口，端口 9198
- `translation.py`：翻译服务，Argos 模型优先，支持英文中转，内置兜底词典
- `templates/index.html`：页面模板
- `static/css/styles.css`：样式
- `static/js/app.js`：前端逻辑
- `download_models.py`：下载并安装与英文相关的模型（其它方向请通过英文中转）
- `download_quartet_models.py`：批量下载 zh/en/ja/ru 与英文相关的方向
- `models/`：放置 `.argosmodel` 文件的目录（可手动复制进来）
- `requirements.txt`：依赖列表

## 常见问题

- 如遇到 Argos 安装/下载过慢，可提前离线下载模型文件并复制到 `models/`。
- Windows 上若 PowerShell 拒绝脚本执行，可临时使用：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` 后再激活虚拟环境。
