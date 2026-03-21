# Contributing to OLX Vehicle Scraper

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Report inappropriate behavior

## How to Contribute

### Reporting Bugs

1. **Check existing issues** first to avoid duplicates
2. **Use the bug report template** (if available)
3. **Include:**
   - Python version
   - Operating system
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages/screenshots

### Suggesting Features

1. **Open a GitHub Discussion** or Issue with label `enhancement`
2. **Describe the feature** and why it would be useful
3. **Provide examples** of how you'd use it
4. **Check if similar features** exist

### Submitting Code

#### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/PoopStainOnMyShirt/olx-vehicle-scraper.git
cd olx-vehicle-scraper

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install playwright
python -m playwright install chromium
```

#### Making Changes

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/issue-number
   ```

2. **Make your changes**
   - Follow PEP 8 style guide
   - Keep functions focused and documented
   - Add comments for complex logic

3. **Test your changes**
   ```bash
   python gui_olx.py  # Test GUI functionality
   python direct_url.py  # Test CLI functionality
   ```

4. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: description of changes"
   git commit -m "Fix: resolve issue #123"
   ```

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**
   - Provide a clear title and description
   - Reference any related issues (#123)
   - Describe what changed and why

#### Pull Request Guidelines

- **One feature per PR** (keep them focused)
- **Update documentation** if needed
- **Add tests** if applicable
- **Keep commits clean** (rebase if needed)
- **Be responsive** to review comments

## Coding Standards

### Python Style
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use meaningful variable/function names
- Add docstrings to functions
- Maximum line length: 120 characters

### Example Function Documentation
```python
def filter_listings(search_id, filters=None, sort_by=None, sort_order='ASC'):
    """
    Get listings with optional filtering and sorting.
    
    Args:
        search_id (int): The search ID to filter
        filters (dict): Optional filter parameters
        sort_by (str): Column to sort by
        sort_order (str): 'ASC' or 'DESC'
    
    Returns:
        list: Filtered and sorted listings
    """
```

## Areas for Contribution

### 🐛 Bug Fixes
- Known issues in GitHub Issues
- Edge cases and error handling
- Performance improvements

### ✨ Features to Build
- Export to CSV/Excel
- Email notifications for price drops
- Advanced analytics dashboard
- Multi-location support
- Web API interface
- REST endpoint wrapper

### 📚 Documentation
- Improve README clarity
- Add usage examples
- Create troubleshooting guide
- Video tutorials

### 🧪 Testing
- Write unit tests
- Create integration tests
- Test on different platforms
- Report compatibility issues

## Development Tips

### Useful Commands

```bash
# Check for Python syntax errors
python -m py_compile gui_olx.py

# Run with verbose output
python gui_olx.py -v

# View git status
git status

# View your changes before committing
git diff
```

### Project Structure Understanding

```
gui_olx.py      → Main UI logic and event handlers
direct_url.py   → Playwright-based web scraper
db_manager.py   → SQLite database operations
url_generator.py → OLX API URL construction
constants.py    → Configuration values
```

## Questions?

- **Open a Discussion**: GitHub Discussions tab
- **Ask in Issues**: Use the question label
- **Email**: Check project maintainer info

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

Thank you for contributing! 🎉
