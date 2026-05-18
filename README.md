[简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

<div align="center">

# 🔗 WebhookForge

**轻量级 Webhook 测试、调试与监控 CLI 工具**

在终端中实时捕获、查看、重放和导出 Webhook 请求 —— 无需注册账号，无需云端依赖，100% 本地运行。

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/WebhookForge)

</div>

---

## 🎉 项目介绍

开发 Webhook 集成时，你是否遇到过这些烦恼？

- 😫 每次调试都要部署到线上才能收到回调
- 🔍 想看请求内容却只能翻日志，信息零散又难读
- 🔄 测试时要反复手动构造请求，效率低下
- 🛡️ 签名验证总出问题，却不知道实际收到了什么

**WebhookForge** 就是为了解决这些痛点而生的。它是一个开箱即用的命令行工具，只需一行命令就能在本地启动一个 Webhook 接收服务器，实时捕获并美化展示所有收到的 HTTP 请求。你还可以随时重放请求、导出为多种格式的代码片段、验证签名，甚至搜索和过滤历史记录。

**与同类工具的差异化亮点：**

- ⚡ **零配置启动** —— `pip install` 后直接使用，无需任何设置
- 🎨 **终端富文本展示** —— 基于 Rich 库的语法高亮，JSON/Form 数据一目了然
- 📦 **纯本地运行** —— 数据全部存储在本地 SQLite，不经过任何第三方服务
- 🔧 **高度可定制** —— 自定义端口、路径、响应状态码、签名验证等
- 📤 **多格式导出** —— 一键生成 cURL / Python / HTTPie / Fetch 代码

---

## ✨ 核心特性

### 🔗 一键创建 Webhook 接收服务器
支持自定义端口和路径，一条命令即可启动。自动捕获所有到达的 HTTP 请求。

### 📡 实时捕获并美化展示
收到请求后立即在终端中展示，包括 **Headers**、**Body**、**Query 参数**，JSON 数据自动格式化并语法高亮。

### 🔄 请求重放
将捕获到的请求原样或修改后重新发送到目标 URL，支持修改请求方法、添加自定义 Header。

### 📊 历史记录管理
所有请求自动保存到本地 SQLite 数据库，支持按 HTTP 方法过滤、按关键词搜索，随时回顾。

### 🔍 搜索与过滤
在历史记录中快速定位目标请求，支持按方法（GET/POST/PUT...）和关键词组合筛选。

### 📤 多格式导出
一键将请求导出为 **cURL**、**Python requests**、**HTTPie**、**JavaScript fetch** 四种格式的可执行代码。

### 🛡️ 签名验证
内置 HMAC-SHA256 签名验证功能，实时验证 Webhook 签名的真实性，确保请求来源可信。

### 🎨 终端富文本展示
基于 [Rich](https://github.com/Textualize/rich) 库，提供语法高亮的 JSON 展示、彩色方法标签、面板式布局，让终端输出赏心悦目。

---

## 🚀 快速开始

### 环境要求

- **Python 3.8** 或更高版本
- pip（Python 包管理器）

### 安装

```bash
pip install webhookforge
```

### 本地启动

安装完成后，直接运行以下命令即可启动 Webhook 接收服务器：

```bash
# 在默认端口 8080 启动
webhookforge listen
```

启动后你会看到：

```
🔗 WebhookForge - Webhook Receiver Started
   Listening on:   http://0.0.0.0:8080/
   Response code:   200
   Save history:    Yes

   Press Ctrl+C to stop
```

此时，任何发送到 `http://localhost:8080/` 的 HTTP 请求都会被实时捕获并展示在终端中。按 `Ctrl+C` 即可停止服务。

---

## 📖 详细使用指南

### 🎧 `webhookforge listen` —— 启动接收服务器

启动一个本地 HTTP 服务器来接收和展示 Webhook 请求。

```bash
# 默认配置启动（端口 8080，路径 /）
webhookforge listen

# 自定义端口
webhookforge listen -p 3000

# 自定义端口和路径
webhookforge listen -p 3000 --path /webhook

# 自定义响应状态码和响应体
webhookforge listen --status-code 201 --response-body '{"success": true}'

# 启用签名验证
webhookforge listen --signature-header X-Signature-256 --signature-secret mysecret

# 详细模式（展示完整 Headers）
webhookforge listen --verbose

# 不保存到数据库
webhookforge listen --no-save

# 限制历史记录数量
webhookforge listen --max-history 50
```

**所有参数：**

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--port` | `-p` | `8080` | 监听端口 |
| `--host` | `-h` | `0.0.0.0` | 绑定地址 |
| `--path` | — | `/` | 接收路径 |
| `--status-code` | — | `200` | 响应状态码 |
| `--response-body` | — | `{"status": "ok"}` | 响应体内容 |
| `--save/--no-save` | — | `--save` | 是否保存到数据库 |
| `--max-history` | — | `100` | 最大历史记录数 |
| `--signature-header` | — | — | 签名验证的 Header 名称 |
| `--signature-secret` | — | — | 签名验证的密钥 |
| `--verbose/--quiet` | — | `--quiet` | 是否显示完整请求详情 |

---

### 📋 `webhookforge history` —— 查看历史记录

浏览和搜索之前捕获的 Webhook 请求。

```bash
# 查看最近 20 条记录
webhookforge history

# 查看最近 50 条记录
webhookforge history -l 50

# 只看 POST 请求
webhookforge history -m POST

# 搜索包含 "github" 的请求
webhookforge history -s "github"

# 组合过滤：POST 方法 + 关键词搜索
webhookforge history -m POST -s "github"

# 清空所有历史记录
webhookforge history --clear
```

**所有参数：**

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--limit` | `-l` | `20` | 显示记录数量 |
| `--method` | `-m` | — | 按 HTTP 方法过滤 |
| `--search` | `-s` | — | 搜索关键词 |
| `--clear/--keep` | — | `--keep` | 清空历史记录 |

---

### 🔍 `webhookforge show` —— 查看请求详情

展示指定请求的完整信息，包括所有 Headers、Body 和元数据。

```bash
# 查看第 1 号请求的详情
webhookforge show 1

# 查看第 42 号请求的详情
webhookforge show 42
```

---

### 🔄 `webhookforge replay` —— 重放请求

将之前捕获的请求重新发送，可修改目标 URL、请求方法或添加额外 Header。

```bash
# 原样重放第 1 号请求
webhookforge replay 1

# 重放到新的 URL
webhookforge replay 1 -u https://api.example.com/hook

# 修改请求方法并添加自定义 Header
webhookforge replay 1 -m PUT -H "Authorization: Bearer token"

# 延迟 2 秒后发送
webhookforge replay 1 --delay 2
```

**所有参数：**

| 参数 | 缩写 | 默认值 | 说明 |
|------|------|--------|------|
| `--url` | `-u` | 原始 URL | 重放目标地址 |
| `--method` | `-m` | 原始方法 | 覆盖 HTTP 方法 |
| `--header` | `-H` | — | 添加额外 Header（可多次使用） |
| `--delay` | — | `0` | 发送前延迟（秒） |

---

### 📤 `webhookforge export` —— 导出请求

将捕获的请求导出为可直接使用的代码命令。

```bash
# 导出为 cURL 命令（默认）
webhookforge export 1

# 导出为 Python requests 代码
webhookforge export 1 -f python

# 导出为 HTTPie 命令
webhookforge export 1 -f httpie

# 导出为 JavaScript fetch 代码
webhookforge export 1 -f fetch
```

**支持的导出格式：**

| 格式 | 参数值 | 说明 |
|------|--------|------|
| cURL | `curl` | 默认格式，生成 cURL 命令 |
| Python | `python` | 生成 requests 库代码 |
| HTTPie | `httpie` | 生成 HTTPie 命令 |
| Fetch | `fetch` | 生成 JavaScript fetch 代码 |

---

### 🛡️ `webhookforge verify` —— 验证签名

验证捕获请求的 HMAC-SHA256 签名，确保 Webhook 来源可信。

```bash
# 使用默认 Header（X-Signature-256）验证
webhookforge verify 1 my_secret_key

# 指定自定义签名 Header
webhookforge verify 1 my_secret_key --header X-Hub-Signature-256
```

---

### 📌 其他命令

```bash
# 查看版本号
webhookforge --version
webhookforge -v

# 查看帮助信息
webhookforge --help
webhookforge listen --help
```

---

## 💡 设计思路与迭代规划

### 技术选型

| 技术 | 选型理由 |
|------|----------|
| **Python** | 生态丰富、上手简单，是开发者最熟悉的语言之一 |
| **aiohttp** | 高性能异步 HTTP 框架，适合处理并发的 Webhook 请求 |
| **Click** | 优雅的 CLI 构建库，提供参数解析、帮助信息自动生成 |
| **Rich** | 终端富文本渲染引擎，让输出不再单调，提升开发体验 |
| **SQLite** | 零配置的本地数据库，无需额外安装，数据完全在本地 |

### 后续迭代计划

- [ ] 🌐 Web UI 控制台 —— 提供浏览器端的可视化管理界面
- [ ] 📨 多通道通知 —— 支持 Slack、钉钉、邮件等通知方式
- [ ] 🔁 自动重放规则 —— 基于条件匹配的自动请求转发
- [ ] 📊 统计分析面板 —— 请求频率、响应时间、成功率等指标
- [ ] 🔌 插件系统 —— 支持自定义请求处理和转换逻辑
- [ ] 🐳 Docker 镜像 —— 提供开箱即用的容器化部署方案
- [ ] 🌍 ngrok 集成 —— 一键暴露本地服务到公网

---

## 📦 打包与部署指南

### 通过 pip 安装（推荐）

```bash
pip install webhookforge
```

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# 安装依赖并构建
pip install -e .

# 验证安装
webhookforge --version
```

### 开发环境配置

```bash
# 克隆仓库
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=webhookforge
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！无论是 Bug 报告、功能建议还是代码提交。

### 提交 Issue

- 🐛 **Bug 报告**：请描述复现步骤、预期行为和实际行为
- 💡 **功能建议**：请说明使用场景和期望效果
- 📝 **文档改进**：欢迎指出文档中的错误或不清晰之处

### 提交 Pull Request

1. **Fork** 本仓库到你的 GitHub 账号
2. 从 `main` 分支创建新的特性分支：`git checkout -b feature/your-feature`
3. 编写代码并确保通过所有测试：`pytest`
4. 提交代码，使用清晰的 commit message
5. 推送到你的 Fork 并创建 **Pull Request**

**PR 规范：**

- 一个 PR 只做一件事，保持改动范围最小化
- 新功能请附带对应的测试用例
- 遵循项目现有的代码风格
- PR 描述中说明改动内容和原因

---

## 📄 开源协议

本项目基于 [MIT 协议](LICENSE) 开源。

```
MIT License

Copyright (c) 2026 WebhookForge Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

**如果 WebhookForge 对你有帮助，欢迎给个 ⭐ Star 支持一下！**

[GitHub](https://github.com/gitstq/WebhookForge) | [问题反馈](https://github.com/gitstq/WebhookForge/issues)

</div>
