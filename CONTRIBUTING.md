# 🤝 Contributing to WebhookForge

First off, thank you for considering contributing to WebhookForge! 🎉

## How Can I Contribute?

### 🐛 Reporting Bugs

- Use the [GitHub Issues](https://github.com/gitstq/WebhookForge/issues) page
- Include a clear title and description
- Provide steps to reproduce the issue
- Specify your OS, Python version, and WebhookForge version

### 💡 Suggesting Features

- Open a [GitHub Issue](https://github.com/gitstq/WebhookForge/issues) with the `enhancement` label
- Describe the feature and its use case
- Explain why it would benefit WebhookForge users

### 🔧 Submitting Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest tests/`)
6. Commit with conventional commit messages:
   - `feat: add new feature`
   - `fix: resolve bug in ...`
   - `docs: update README`
   - `refactor: improve ...`
7. Push to your branch
8. Open a Pull Request

### 📝 Commit Convention

We follow the [Angular Commit Convention](https://gist.github.com/brianclements/841ea7bffdb01346392c):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Build process or tooling changes

### 🧪 Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=webhookforge
```

## Code Style

- Follow PEP 8 for Python code
- Add docstrings to all public functions and classes
- Keep functions focused and concise

Thank you for your contributions! 🙏
