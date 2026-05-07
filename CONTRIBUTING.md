# 🤝 Contributing to SSHForge

感谢您有兴趣为 SSHForge 做出贡献！本文档将帮助您了解如何参与项目开发。

## 📋 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境设置](#开发环境设置)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [Pull Request 流程](#pull-request-流程)
- [问题反馈](#问题反馈)

---

## 行为准则

本项目采用贡献者公约作为行为准则。参与本项目即表示您同意遵守其条款。请阅读 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) 了解详情。

---

## 如何贡献

### 报告 Bug

如果您发现了 bug，请通过 [GitHub Issues](https://github.com/gitstq/SSHForge/issues) 提交报告。提交前请：

1. 搜索现有 issues，确认该问题尚未被报告
2. 使用 issue 模板填写详细信息
3. 提供可复现的步骤

### 建议新功能

我们欢迎新功能建议！请：

1. 通过 Issues 提交功能请求
2. 清晰描述功能及其使用场景
3. 说明该功能如何使项目受益

### 提交代码

1. Fork 本仓库
2. 创建特性分支
3. 编写代码和测试
4. 提交 Pull Request

---

## 开发环境设置

### 系统要求

- Python 3.8+
- Git

### 设置步骤

```bash
# 1. Fork 并克隆仓库
git clone https://github.com/YOUR_USERNAME/SSHForge.git
cd SSHForge

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 3. 安装开发依赖
pip install -e ".[dev]"

# 4. 运行测试
pytest

# 5. 代码格式化
black sshforge tests
isort sshforge tests

# 6. 类型检查
mypy sshforge
```

---

## 代码规范

### Python 代码风格

- 遵循 [PEP 8](https://pep8.org/) 编码规范
- 使用 [Black](https://black.readthedocs.io/) 格式化代码
- 使用 [isort](https://pycqa.github.io/isort/) 整理导入
- 最大行长度：100 字符

### 文档字符串

使用 Google 风格的文档字符串：

```python
def function_name(param1: str, param2: int) -> bool:
    """简短描述函数功能。

    更详细的描述（如果需要）。

    Args:
        param1: 第一个参数的描述。
        param2: 第二个参数的描述。

    Returns:
        返回值的描述。

    Raises:
        ValueError: 可能抛出的异常描述。

    Example:
        >>> function_name("test", 42)
        True
    """
    pass
```

### 类型注解

所有公共函数都应包含类型注解：

```python
def add_server(self, server: Server) -> bool:
    """添加服务器。"""
    pass
```

### 测试

- 为新功能编写单元测试
- 确保所有测试通过：`pytest`
- 保持测试覆盖率

---

## 提交规范

我们使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

### 提交格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### 类型 (type)

| 类型 | 描述 |
|------|------|
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `docs` | 文档更新 |
| `style` | 代码格式（不影响功能） |
| `refactor` | 代码重构 |
| `perf` | 性能优化 |
| `test` | 测试相关 |
| `chore` | 构建/工具相关 |
| `ci` | CI/CD 相关 |

### 示例

```bash
# 新功能
git commit -m "feat: add SSH tunnel support"

# Bug 修复
git commit -m "fix: resolve connection timeout issue"

# 文档更新
git commit -m "docs: update installation guide"

# 带范围的提交
git commit -m "feat(health): add parallel health check"
```

---

## Pull Request 流程

### 提交前检查

- [ ] 代码通过所有测试
- [ ] 代码已格式化（black, isort）
- [ ] 添加了必要的测试
- [ ] 更新了相关文档
- [ ] 提交信息符合规范

### PR 标题

PR 标题应遵循与提交信息相同的规范：

```
feat: add new feature
fix: resolve bug
docs: update documentation
```

### PR 描述

请使用 PR 模板，包含：

1. **变更描述** - 您做了什么更改
2. **相关 Issue** - 关联的 issue 编号
3. **测试方法** - 如何测试这些变更
4. **截图** - 如适用，添加截图

### 审核流程

1. 维护者会审核您的 PR
2. 可能会提出修改建议
3. 通过审核后会被合并

---

## 问题反馈

### 安全问题

如果您发现安全漏洞，请**不要**通过公开 issue 报告。请发送邮件至 security@example.com。

### 一般问题

- 使用 [GitHub Issues](https://github.com/gitstq/SSHForge/issues)
- 使用 [GitHub Discussions](https://github.com/gitstq/SSHForge/discussions)

---

## 🙏 感谢

感谢所有贡献者的付出！您的参与让 SSHForge 变得更好。

<a href="https://github.com/gitstq/SSHForge/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=gitstq/SSHForge" />
</a>
