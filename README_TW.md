<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<p align="center">
  <a href="README.md">简体中文</a> | <a href="README_EN.md">English</a> | <a href="README_TW.md">繁體中文</a>
</p>

<h1 align="center">🔐 SSHForge</h1>

<p align="center">
  <strong>輕量級SSH連線智慧管理引擎CLI</strong>
</p>

<p align="center">
  零依賴 · TUI介面 · 智慧分組 · 健康檢測 · 多格式匯出
</p>

---

## 🎉 專案介紹

**SSHForge** 是一款專為開發者和維運人員設計的輕量級SSH連線管理工具。它解決了管理大量伺服器時的痛點，提供了直觀的TUI介面、智慧分組、健康狀態檢測等功能。

### 💡 靈感來源

在日常開發和維運工作中，我們經常需要管理數十甚至上百台伺服器。傳統的做法是：
- 記住複雜的IP位址和使用者名稱
- 手動編輯 `~/.ssh/config` 檔案
- 使用多個終端機分頁切換

**SSHForge** 旨在簡化這一流程，提供一個統一、高效的伺服器管理入口。

### ✨ 自研差異化亮點

| 特性 | SSHForge | 傳統方案 |
|------|----------|----------|
| 零依賴 | ✅ 純Python標準庫 | ❌ 需要安裝多個依賴 |
| TUI介面 | ✅ 美觀的終端UI | ❌ 純命令列 |
| 健康檢測 | ✅ 即時狀態監控 | ❌ 無 |
| 智慧分組 | ✅ 標籤+分組系統 | ❌ 手動管理 |
| 跳板機 | ✅ 一鍵設定 | ❌ 手動編輯設定 |

---

## ✨ 核心特性

### 🔐 伺服器管理
- **快速新增** - 一條命令新增伺服器設定
- **智慧編輯** - 互動式編輯伺服器資訊
- **批次匯入** - 從 `~/.ssh/config` 一鍵匯入
- **多格式匯出** - 支援JSON和SSH設定格式

### 🖥️ TUI介面
- **直觀操作** - 鍵盤導航，無需滑鼠
- **即時搜尋** - 快速定位目標伺服器
- **狀態視覺化** - 上線/離線狀態一目瞭然
- **詳情面板** - 查看完整伺服器資訊

### 🏥 健康檢測
- **並行檢測** - 快速檢測所有伺服器狀態
- **延遲統計** - 顯示連線延遲
- **自動更新** - 定時刷新伺服器狀態

### 📁 智慧分組
- **分組管理** - 按專案/環境分類伺服器
- **標籤系統** - 彈性的標籤分類
- **快速過濾** - 按分組/標籤篩選

### 🔗 進階連線
- **跳板機支援** - 透過跳板機連線目標伺服器
- **SSH隧道** - 建立本地連接埠轉發
- **檔案傳輸** - SCP上傳/下載檔案
- **命令執行** - 遠端執行命令並取得輸出

---

## 🚀 快速開始

### 📋 環境要求

- Python 3.8+
- 無需任何外部依賴！

### 📦 安裝

```bash
# 使用 pip 安裝
pip install sshforge

# 或從原始碼安裝
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge
pip install -e .
```

### 🎮 啟動TUI

```bash
# 啟動互動式介面
sshforge

# 或直接執行模組
python -m sshforge
```

### ⌨️ 快速命令

```bash
# 新增伺服器
sshforge add myserver --host 192.168.1.100 --user admin --port 22

# 列出所有伺服器
sshforge list

# 連線伺服器
sshforge connect myserver

# 健康檢測
sshforge health

# 從SSH設定匯入
sshforge import --ssh-config

# 匯出為JSON
sshforge export --format json --output servers.json
```

---

## 📖 詳細使用指南

### 🖥️ TUI快速鍵

| 快速鍵 | 功能 |
|--------|------|
| `↑/k` | 上移選擇 |
| `↓/j` | 下移選擇 |
| `Enter/c` | 連線伺服器 |
| `a` | 新增新伺服器 |
| `e` | 編輯伺服器 |
| `d` | 刪除伺服器 |
| `/` | 搜尋伺服器 |
| `g` | 按分組過濾 |
| `h` | 健康檢測 |
| `i` | 匯入SSH設定 |
| `x` | 匯出伺服器 |
| `r` | 刷新列表 |
| `?` | 顯示說明 |
| `q` | 離開 |

### 📝 命令詳解

#### 新增伺服器

```bash
sshforge add <alias> --host <host> [options]

選項:
  --host, -H     伺服器位址 (必填)
  --user, -u     SSH使用者名稱 (預設: 當前使用者)
  --port, -p     SSH連接埠 (預設: 22)
  --key, -k      SSH私鑰路徑
  --group, -g    所屬分組
  --tags, -t     標籤 (逗號分隔)
  --jump, -J     跳板機別名
```

#### 連線伺服器

```bash
# 基本連線
sshforge connect myserver

# 透過跳板機連線
sshforge connect myserver --jump jumphost

# 執行遠端命令
sshforge connect myserver --cmd "ls -la"
```

#### 檔案傳輸

```bash
# 上傳檔案
sshforge copy myserver ./local/file.txt /remote/path/

# 下載檔案
sshforge copy myserver /remote/file.txt ./local/ --download
```

#### 遠端執行

```bash
sshforge exec myserver "uptime"
sshforge exec myserver "docker ps" --timeout 60
```

#### SSH隧道

```bash
# 建立本地連接埠轉發
sshforge tunnel myserver -L 8080 -R 80
# 存取 localhost:8080 即可存取遠端80連接埠
```

### 📂 設定檔案

SSHForge 的設定存儲在 `~/.sshforge/` 目錄：

```
~/.sshforge/
├── config.json      # 應用程式設定
├── servers.json     # 伺服器列表
├── groups.json      # 分組資訊
└── history.json     # 連線歷史
```

### 🔄 匯入/匯出

```bash
# 從SSH設定匯入
sshforge import --ssh-config

# 從JSON匯入
sshforge import --file servers.json

# 匯出為JSON
sshforge export --format json --output backup.json

# 匯出為SSH設定格式
sshforge export --format ssh --output ~/.ssh/config.sshforge
```

---

## 💡 設計思路與迭代規劃

### 🎯 設計理念

1. **零依賴優先** - 使用Python標準庫，減少安裝複雜度
2. **終端優先** - 專為終端使用者設計，無需GUI
3. **簡單易用** - 直觀的命令和TUI介面
4. **安全可靠** - 不存儲明文密碼，使用系統SSH

### 🔮 迭代規劃

#### v1.1 (計劃中)
- [ ] 密碼加密存儲
- [ ] SFTP整合
- [ ] 伺服器分組顏色主題
- [ ] 連線腳本/鉤子支援

#### v1.2 (計劃中)
- [ ] Web介面支援
- [ ] 多終端會話管理
- [ ] 伺服器批次操作
- [ ] 自訂命令模板

#### v2.0 (遠期)
- [ ] 插件系統
- [ ] 雲端同步
- [ ] 團隊協作功能

---

## 📦 打包與部署指南

### 開發環境

```bash
# 複製儲存庫
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 程式碼格式化
black sshforge tests
isort sshforge tests
```

### 建構發布

```bash
# 建構套件
python -m build

# 上傳到PyPI
twine upload dist/*
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 如何貢獻

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: 新增某個很棒的功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

### 程式碼規範

- 遵循 PEP 8 編碼規範
- 使用 Black 格式化程式碼
- 新增必要的單元測試
- 更新相關文件

### 提交規範

使用 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關
- `chore:` 建構/工具相關

---

## 📄 開源協議說明

本專案採用 [MIT License](LICENSE) 開源協議。

```
MIT License

Copyright (c) 2024 SSHForge Team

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

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">SSHForge Team</a>
</p>

<p align="center">
  如果這個專案對你有幫助，請給一個 ⭐️ Star！
</p>
