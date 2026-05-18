[简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

<div align="center">

# 🔗 WebhookForge

**A Lightweight CLI Tool for Webhook Testing, Debugging & Monitoring**

Capture, inspect, replay, and export webhook requests right from your terminal — no sign-up required, no cloud dependency, 100% local.

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/WebhookForge)

</div>

---

## 🎉 Introduction

Ever run into these headaches when working with webhooks?

- 😫 You have to deploy to production just to receive a callback
- 🔍 You want to inspect request payloads but end up digging through scattered, unreadable logs
- 🔄 You keep manually crafting requests over and over during testing
- 🛡️ Signature verification keeps failing, and you have no idea what was actually received

**WebhookForge** was built to make all of that painless. It's a ready-to-use command-line tool that spins up a local webhook receiver with a single command, capturing and beautifully formatting every incoming HTTP request in real time. You can replay requests, export them as code snippets in multiple formats, verify signatures, and search through your entire request history.

**What sets it apart:**

- ⚡ **Zero-config startup** — install with `pip install` and you're good to go
- 🎨 **Rich terminal output** — syntax-highlighted JSON, color-coded methods, and panel layouts powered by Rich
- 📦 **Fully local** — all data stays in a local SQLite database; nothing is sent to third-party services
- 🔧 **Highly customizable** — custom ports, paths, response codes, signature verification, and more
- 📤 **Multi-format export** — generate cURL, Python, HTTPie, or JavaScript fetch snippets in one click

---

## ✨ Core Features

### 🔗 One-Command Webhook Receiver
Spin up a local HTTP server with a custom port and path. Every incoming request is captured automatically.

### 📡 Real-Time Capture & Display
Requests are displayed in your terminal the moment they arrive — **Headers**, **Body**, **Query parameters** — with automatic JSON formatting and syntax highlighting.

### 🔄 Request Replay
Re-send any captured request as-is or with modifications. Change the target URL, HTTP method, or add custom headers on the fly.

### 📊 History Management
All requests are automatically saved to a local SQLite database. Filter by HTTP method, search by keyword, and browse your full history at any time.

### 🔍 Search & Filter
Quickly find the request you're looking for. Combine method filters (GET, POST, PUT…) with keyword searches to narrow things down.

### 📤 Multi-Format Export
Convert any captured request into a ready-to-run command or code snippet: **cURL**, **Python requests**, **HTTPie**, or **JavaScript fetch**.

### 🛡️ Signature Verification
Built-in HMAC-SHA256 signature verification lets you validate webhook authenticity in real time, so you can be confident about where your requests are coming from.

### 🎨 Rich Terminal Rendering
Powered by [Rich](https://github.com/Textualize/rich), WebhookForge delivers syntax-highlighted JSON, color-coded HTTP methods, and elegant panel layouts that make terminal output a pleasure to read.

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8** or later
- pip (Python package manager)

### Installation

```bash
pip install webhookforge
```

### Launch

Once installed, start the webhook receiver with a single command:

```bash
# Start on the default port 8080
webhookforge listen
```

You'll see something like this:

```
🔗 WebhookForge - Webhook Receiver Started
   Listening on:   http://0.0.0.0:8080/
   Response code:   200
   Save history:    Yes

   Press Ctrl+C to stop
```

Any HTTP request sent to `http://localhost:8080/` will now be captured and displayed in your terminal in real time. Press `Ctrl+C` to stop the server.

---

## 📖 Detailed Usage Guide

### 🎧 `webhookforge listen` — Start the Receiver Server

Launch a local HTTP server to capture and display incoming webhook requests.

```bash
# Start with default settings (port 8080, path /)
webhookforge listen

# Use a custom port
webhookforge listen -p 3000

# Custom port and path
webhookforge listen -p 3000 --path /webhook

# Custom response status code and body
webhookforge listen --status-code 201 --response-body '{"success": true}'

# Enable signature verification
webhookforge listen --signature-header X-Signature-256 --signature-secret mysecret

# Verbose mode (show full headers)
webhookforge listen --verbose

# Don't save to database
webhookforge listen --no-save

# Limit history size
webhookforge listen --max-history 50
```

**All options:**

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--port` | `-p` | `8080` | Port to listen on |
| `--host` | `-h` | `0.0.0.0` | Host to bind to |
| `--path` | — | `/` | URL path for webhooks |
| `--status-code` | — | `200` | HTTP response status code |
| `--response-body` | — | `{"status": "ok"}` | Response body to send back |
| `--save/--no-save` | — | `--save` | Whether to save requests to the database |
| `--max-history` | — | `100` | Maximum number of requests to keep |
| `--signature-header` | — | — | Header name for signature verification |
| `--signature-secret` | — | — | Secret key for HMAC signature verification |
| `--verbose/--quiet` | — | `--quiet` | Show full request/response details |

---

### 📋 `webhookforge history` — View Request History

Browse and search through previously captured webhook requests.

```bash
# Show the last 20 requests
webhookforge history

# Show the last 50 requests
webhookforge history -l 50

# Filter by POST requests only
webhookforge history -m POST

# Search for requests containing "github"
webhookforge history -s "github"

# Combine filters: POST method + keyword search
webhookforge history -m POST -s "github"

# Clear all history
webhookforge history --clear
```

**All options:**

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--limit` | `-l` | `20` | Number of records to display |
| `--method` | `-m` | — | Filter by HTTP method |
| `--search` | `-s` | — | Search keyword |
| `--clear/--keep` | — | `--keep` | Clear all history records |

---

### 🔍 `webhookforge show` — Inspect a Request

Display the full details of a specific request, including all headers, body, and metadata.

```bash
# Show details for request #1
webhookforge show 1

# Show details for request #42
webhookforge show 42
```

---

### 🔄 `webhookforge replay` — Replay a Request

Re-send a previously captured request, optionally modifying the target URL, method, or headers.

```bash
# Replay request #1 as-is
webhookforge replay 1

# Replay to a different URL
webhookforge replay 1 -u https://api.example.com/hook

# Change the method and add a custom header
webhookforge replay 1 -m PUT -H "Authorization: Bearer token"

# Delay sending by 2 seconds
webhookforge replay 1 --delay 2
```

**All options:**

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--url` | `-u` | Original URL | Target URL for replay |
| `--method` | `-m` | Original method | Override HTTP method |
| `--header` | `-H` | — | Add extra headers (can be used multiple times) |
| `--delay` | — | `0` | Delay before sending (seconds) |

---

### 📤 `webhookforge export` — Export a Request

Convert a captured request into a ready-to-use command or code snippet.

```bash
# Export as a cURL command (default)
webhookforge export 1

# Export as Python requests code
webhookforge export 1 -f python

# Export as an HTTPie command
webhookforge export 1 -f httpie

# Export as a JavaScript fetch snippet
webhookforge export 1 -f fetch
```

**Supported formats:**

| Format | Value | Description |
|--------|-------|-------------|
| cURL | `curl` | Default format; generates a cURL command |
| Python | `python` | Generates Python requests code |
| HTTPie | `httpie` | Generates an HTTPie command |
| Fetch | `fetch` | Generates a JavaScript fetch snippet |

---

### 🛡️ `webhookforge verify` — Verify a Signature

Validate the HMAC-SHA256 signature of a captured request to confirm webhook authenticity.

```bash
# Verify using the default header (X-Signature-256)
webhookforge verify 1 my_secret_key

# Specify a custom signature header
webhookforge verify 1 my_secret_key --header X-Hub-Signature-256
```

---

### 📌 Other Commands

```bash
# Print the version
webhookforge --version
webhookforge -v

# Show help
webhookforge --help
webhookforge listen --help
```

---

## 💡 Design Philosophy & Roadmap

### Technology Choices

| Technology | Why We Chose It |
|------------|-----------------|
| **Python** | Rich ecosystem, easy to learn, and one of the most familiar languages for developers |
| **aiohttp** | High-performance async HTTP framework, ideal for handling concurrent webhook requests |
| **Click** | Elegant CLI-building library with automatic help generation and argument parsing |
| **Rich** | Terminal rendering engine that transforms plain output into beautiful, readable displays |
| **SQLite** | Zero-config local database — no extra installation needed, and all data stays on your machine |

### What's Next

- [ ] 🌐 Web UI Dashboard — a browser-based management interface
- [ ] 📨 Multi-channel Notifications — support for Slack, DingTalk, email, and more
- [ ] 🔁 Auto-replay Rules — condition-based automatic request forwarding
- [ ] 📊 Analytics Dashboard — request frequency, response times, success rates
- [ ] 🔌 Plugin System — custom request processing and transformation logic
- [ ] 🐳 Docker Image — containerized deployment out of the box
- [ ] 🌍 ngrok Integration — expose your local server to the internet with one command

---

## 📦 Packaging & Deployment

### Install via pip (Recommended)

```bash
pip install webhookforge
```

### Install from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# Install dependencies and build
pip install -e .

# Verify the installation
webhookforge --version
```

### Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# Install with dev dependencies
pip install -e ".[dev]"

# Run the test suite
pytest

# Run tests with coverage report
pytest --cov=webhookforge
```

---

## 🤝 Contributing

We welcome contributions of all kinds — bug reports, feature suggestions, documentation improvements, and code.

### Filing Issues

- 🐛 **Bug Reports**: Please include steps to reproduce, expected behavior, and actual behavior
- 💡 **Feature Requests**: Describe the use case and the outcome you'd like to see
- 📝 **Documentation**: Spot a typo or something unclear? Let us know

### Submitting a Pull Request

1. **Fork** this repository to your GitHub account
2. Create a feature branch from `main`: `git checkout -b feature/your-feature`
3. Write your code and make sure all tests pass: `pytest`
4. Commit with a clear, descriptive message
5. Push to your fork and open a **Pull Request**

**PR Guidelines:**

- One PR per concern — keep the scope focused
- Include tests for any new functionality
- Follow the project's existing code style
- Describe what changed and why in the PR description

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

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

**If WebhookForge saves you time, consider giving it a ⭐ Star!**

[GitHub](https://github.com/gitstq/WebhookForge) | [Report an Issue](https://github.com/gitstq/WebhookForge/issues)

</div>
