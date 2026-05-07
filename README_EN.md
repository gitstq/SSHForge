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
  <strong>Lightweight SSH Connection Intelligent Management Engine CLI</strong>
</p>

<p align="center">
  Zero Dependencies · TUI Interface · Smart Grouping · Health Checks · Multi-format Export
</p>

---

## 🎉 Introduction

**SSHForge** is a lightweight SSH connection management tool designed for developers and system administrators. It solves the pain points of managing large numbers of servers, providing an intuitive TUI interface, smart grouping, health status detection, and more.

### 💡 Inspiration

In daily development and operations work, we often need to manage dozens or even hundreds of servers. Traditional approaches include:
- Memorizing complex IP addresses and usernames
- Manually editing `~/.ssh/config` files
- Using multiple terminal tabs to switch between servers

**SSHForge** aims to simplify this workflow by providing a unified, efficient server management entry point.

### ✨ Unique Features

| Feature | SSHForge | Traditional Solutions |
|---------|----------|----------------------|
| Zero Dependencies | ✅ Pure Python stdlib | ❌ Multiple dependencies required |
| TUI Interface | ✅ Beautiful terminal UI | ❌ Pure command line |
| Health Checks | ✅ Real-time status monitoring | ❌ None |
| Smart Grouping | ✅ Tags + Groups system | ❌ Manual management |
| Jump Hosts | ✅ One-click configuration | ❌ Manual config editing |

---

## ✨ Core Features

### 🔐 Server Management
- **Quick Add** - Add server configuration with one command
- **Smart Edit** - Interactive server information editing
- **Batch Import** - One-click import from `~/.ssh/config`
- **Multi-format Export** - Support JSON and SSH config formats

### 🖥️ TUI Interface
- **Intuitive Operation** - Keyboard navigation, no mouse needed
- **Real-time Search** - Quickly locate target servers
- **Status Visualization** - Online/offline status at a glance
- **Details Panel** - View complete server information

### 🏥 Health Checks
- **Parallel Detection** - Quickly check all server statuses
- **Latency Statistics** - Display connection latency
- **Auto Update** - Periodic server status refresh

### 📁 Smart Grouping
- **Group Management** - Categorize servers by project/environment
- **Tag System** - Flexible tag classification
- **Quick Filter** - Filter by group/tag

### 🔗 Advanced Connections
- **Jump Host Support** - Connect through jump hosts
- **SSH Tunneling** - Create local port forwarding
- **File Transfer** - SCP upload/download files
- **Command Execution** - Execute commands remotely and get output

---

## 🚀 Quick Start

### 📋 Requirements

- Python 3.8+
- No external dependencies required!

### 📦 Installation

```bash
# Install with pip
pip install sshforge

# Or install from source
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge
pip install -e .
```

### 🎮 Launch TUI

```bash
# Launch interactive interface
sshforge

# Or run as module
python -m sshforge
```

### ⌨️ Quick Commands

```bash
# Add server
sshforge add myserver --host 192.168.1.100 --user admin --port 22

# List all servers
sshforge list

# Connect to server
sshforge connect myserver

# Health check
sshforge health

# Import from SSH config
sshforge import --ssh-config

# Export to JSON
sshforge export --format json --output servers.json
```

---

## 📖 Detailed Usage Guide

### 🖥️ TUI Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑/k` | Move up |
| `↓/j` | Move down |
| `Enter/c` | Connect to server |
| `a` | Add new server |
| `e` | Edit server |
| `d` | Delete server |
| `/` | Search servers |
| `g` | Filter by group |
| `h` | Health check |
| `i` | Import SSH config |
| `x` | Export servers |
| `r` | Refresh list |
| `?` | Show help |
| `q` | Quit |

### 📝 Command Reference

#### Add Server

```bash
sshforge add <alias> --host <host> [options]

Options:
  --host, -H     Server address (required)
  --user, -u     SSH username (default: current user)
  --port, -p     SSH port (default: 22)
  --key, -k      SSH private key path
  --group, -g    Group name
  --tags, -t     Tags (comma-separated)
  --jump, -J     Jump host alias
```

#### Connect to Server

```bash
# Basic connection
sshforge connect myserver

# Connect through jump host
sshforge connect myserver --jump jumphost

# Execute remote command
sshforge connect myserver --cmd "ls -la"
```

#### File Transfer

```bash
# Upload file
sshforge copy myserver ./local/file.txt /remote/path/

# Download file
sshforge copy myserver /remote/file.txt ./local/ --download
```

#### Remote Execution

```bash
sshforge exec myserver "uptime"
sshforge exec myserver "docker ps" --timeout 60
```

#### SSH Tunnel

```bash
# Create local port forwarding
sshforge tunnel myserver -L 8080 -R 80
# Access localhost:8080 to reach remote port 80
```

### 📂 Configuration Files

SSHForge stores configuration in `~/.sshforge/` directory:

```
~/.sshforge/
├── config.json      # Application config
├── servers.json     # Server list
├── groups.json      # Group info
└── history.json     # Connection history
```

### 🔄 Import/Export

```bash
# Import from SSH config
sshforge import --ssh-config

# Import from JSON
sshforge import --file servers.json

# Export to JSON
sshforge export --format json --output backup.json

# Export to SSH config format
sshforge export --format ssh --output ~/.ssh/config.sshforge
```

---

## 💡 Design Philosophy & Roadmap

### 🎯 Design Principles

1. **Zero Dependencies First** - Use Python standard library to reduce installation complexity
2. **Terminal First** - Designed for terminal users, no GUI required
3. **Simple & Intuitive** - Straightforward commands and TUI interface
4. **Secure & Reliable** - No plaintext password storage, uses system SSH

### 🔮 Roadmap

#### v1.1 (Planned)
- [ ] Encrypted password storage
- [ ] SFTP integration
- [ ] Server group color themes
- [ ] Connection script/hook support

#### v1.2 (Planned)
- [ ] Web interface support
- [ ] Multi-terminal session management
- [ ] Batch server operations
- [ ] Custom command templates

#### v2.0 (Future)
- [ ] Plugin system
- [ ] Cloud sync
- [ ] Team collaboration features

---

## 📦 Build & Deployment

### Development Environment

```bash
# Clone repository
git clone https://github.com/gitstq/SSHForge.git
cd SSHForge

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black sshforge tests
isort sshforge tests
```

### Build for Release

```bash
# Build package
python -m build

# Upload to PyPI
twine upload dist/*
```

---

## 🤝 Contributing

We welcome all forms of contributions!

### How to Contribute

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: add some amazing feature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Submit a Pull Request

### Code Standards

- Follow PEP 8 coding conventions
- Format code with Black
- Add necessary unit tests
- Update relevant documentation

### Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tool related

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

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
  If this project helps you, please give it a ⭐️ Star!
</p>
