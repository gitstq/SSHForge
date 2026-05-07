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
  <strong>轻量级SSH连接智能管理引擎CLI</strong>
</p>

<p align="center">
  零依赖 · TUI界面 · 智能分组 · 健康检测 · 多格式导出
</p>

---

## 🎉 项目介绍

**SSHForge** 是一款专为开发者和运维人员设计的轻量级SSH连接管理工具。它解决了管理大量服务器时的痛点，提供了直观的TUI界面、智能分组、健康状态检测等功能。

### 💡 灵感来源

在日常开发和运维工作中，我们经常需要管理数十甚至上百台服务器。传统的做法是：
- 记住复杂的IP地址和用户名
- 手动编辑 `~/.ssh/config` 文件
- 使用多个终端标签页切换

**SSHForge** 旨在简化这一流程，提供一个统一、高效的服务器管理入口。

### ✨ 自研差异化亮点

| 特性 | SSHForge | 传统方案 |
|------|----------|----------|
| 零依赖 | ✅ 纯Python标准库 | ❌ 需要安装多个依赖 |
| TUI界面 | ✅ 美观的终端UI | ❌ 纯命令行 |
| 健康检测 | ✅ 实时状态监控 | ❌ 无 |
| 智能分组 | ✅ 标签+分组系统 | ❌ 手动管理 |
| 跳板机 | ✅ 一键配置 | ❌ 手动编辑配置 |

---

## ✨ 核心特性

### 🔐 服务器管理
- **快速添加** - 一条命令添加服务器配置
- **智能编辑** - 交互式编辑服务器信息
- **批量导入** - 从 `~/.ssh/config` 一键导入
- **多格式导出** - 支持JSON和SSH配置格式

### 🖥️ TUI界面
- **直观操作** - 键盘导航，无需鼠标
- **实时搜索** - 快速定位目标服务器
- **状态可视化** - 在线/离线状态一目了然
- **详情面板** - 查看完整服务器信息

### 🏥 健康检测
- **并行检测** - 快速检测所有服务器状态
- **延迟统计** - 显示连接延迟
- **自动更新** - 定时刷新服务器状态

### 📁 智能分组
- **分组管理** - 按项目/环境分类服务器
- **标签系统** - 灵活的标签分类
- **快速过滤** - 按分组/标签筛选

### 🔗 高级连接
- **跳板机支持** - 通过跳板机连接目标服务器
- **SSH隧道** - 创建本地端口转发
- **文件传输** - SCP上传/下载文件
- **命令执行** - 远程执行命令并获取输出

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.8+
- 无需任何外部依赖！

### 📦 安装

```bash
# 使用 pip 安装
pip install sshforge

# 或从源码安装
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge
pip install -e .
```

### 🎮 启动TUI

```bash
# 启动交互式界面
sshforge

# 或直接运行模块
python -m sshforge
```

### ⌨️ 快速命令

```bash
# 添加服务器
sshforge add myserver --host 192.168.1.100 --user admin --port 22

# 列出所有服务器
sshforge list

# 连接服务器
sshforge connect myserver

# 健康检测
sshforge health

# 从SSH配置导入
sshforge import --ssh-config

# 导出为JSON
sshforge export --format json --output servers.json
```

---

## 📖 详细使用指南

### 🖥️ TUI快捷键

| 快捷键 | 功能 |
|--------|------|
| `↑/k` | 上移选择 |
| `↓/j` | 下移选择 |
| `Enter/c` | 连接服务器 |
| `a` | 添加新服务器 |
| `e` | 编辑服务器 |
| `d` | 删除服务器 |
| `/` | 搜索服务器 |
| `g` | 按分组过滤 |
| `h` | 健康检测 |
| `i` | 导入SSH配置 |
| `x` | 导出服务器 |
| `r` | 刷新列表 |
| `?` | 显示帮助 |
| `q` | 退出 |

### 📝 命令详解

#### 添加服务器

```bash
sshforge add <alias> --host <host> [options]

选项:
  --host, -H     服务器地址 (必填)
  --user, -u     SSH用户名 (默认: 当前用户)
  --port, -p     SSH端口 (默认: 22)
  --key, -k      SSH私钥路径
  --group, -g    所属分组
  --tags, -t     标签 (逗号分隔)
  --jump, -J     跳板机别名
```

#### 连接服务器

```bash
# 基本连接
sshforge connect myserver

# 通过跳板机连接
sshforge connect myserver --jump jumphost

# 执行远程命令
sshforge connect myserver --cmd "ls -la"
```

#### 文件传输

```bash
# 上传文件
sshforge copy myserver ./local/file.txt /remote/path/

# 下载文件
sshforge copy myserver /remote/file.txt ./local/ --download
```

#### 远程执行

```bash
sshforge exec myserver "uptime"
sshforge exec myserver "docker ps" --timeout 60
```

#### SSH隧道

```bash
# 创建本地端口转发
sshforge tunnel myserver -L 8080 -R 80
# 访问 localhost:8080 即可访问远程80端口
```

### 📂 配置文件

SSHForge 的配置存储在 `~/.sshforge/` 目录：

```
~/.sshforge/
├── config.json      # 应用配置
├── servers.json     # 服务器列表
├── groups.json      # 分组信息
└── history.json     # 连接历史
```

### 🔄 导入/导出

```bash
# 从SSH配置导入
sshforge import --ssh-config

# 从JSON导入
sshforge import --file servers.json

# 导出为JSON
sshforge export --format json --output backup.json

# 导出为SSH配置格式
sshforge export --format ssh --output ~/.ssh/config.sshforge
```

---

## 💡 设计思路与迭代规划

### 🎯 设计理念

1. **零依赖优先** - 使用Python标准库，减少安装复杂度
2. **终端优先** - 专为终端用户设计，无需GUI
3. **简单易用** - 直观的命令和TUI界面
4. **安全可靠** - 不存储明文密码，使用系统SSH

### 🔮 迭代规划

#### v1.1 (计划中)
- [ ] 密码加密存储
- [ ] SFTP集成
- [ ] 服务器分组颜色主题
- [ ] 连接脚本/钩子支持

#### v1.2 (计划中)
- [ ] Web界面支持
- [ ] 多终端会话管理
- [ ] 服务器批量操作
- [ ] 自定义命令模板

#### v2.0 (远期)
- [ ] 插件系统
- [ ] 云端同步
- [ ] 团队协作功能

---

## 📦 打包与部署指南

### 开发环境

```bash
# 克隆仓库
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black sshforge tests
isort sshforge tests
```

### 构建发布

```bash
# 构建包
python -m build

# 上传到PyPI
twine upload dist/*
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 如何贡献

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: 添加某个很棒的功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

### 代码规范

- 遵循 PEP 8 编码规范
- 使用 Black 格式化代码
- 添加必要的单元测试
- 更新相关文档

### 提交规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

---

## 📄 开源协议说明

本项目采用 [MIT License](LICENSE) 开源协议。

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
  如果这个项目对你有帮助，请给一个 ⭐️ Star！
</p>
