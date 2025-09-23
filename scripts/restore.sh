#!/bin/bash
set -e

echo "Installing backend dependencies..."
cd "$PWD"
poetry install

echo "✅ All dependencies installed!"