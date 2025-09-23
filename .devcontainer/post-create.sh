#!/bin/bash
set -e

echo "🚀 Setting up development environment..."

# Add Poetry to PATH for current session
export PATH="$HOME/.local/bin:$PATH"

# Check if Poetry is already installed
if command -v poetry &> /dev/null; then
    echo "✅ Poetry is already installed: $(poetry --version)"
else
    echo "📦 Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    
    # Add Poetry to PATH permanently for the vscode user
    echo "export PATH='$HOME/.local/bin:$PATH'" >> ~/.bashrc
    echo "export PATH='$HOME/.local/bin:$PATH'" >> ~/.zshrc
    
    echo "✅ Poetry installed: $(poetry --version)"
fi

# Configure Poetry to create virtual environments in project directory
poetry config virtualenvs.in-project true

# Install all dependencies
echo "📦 Installing all dependencies..."
make restore
echo "✅ Development environment setup complete!"