#!/bin/bash

# Utility functions for shell scripts

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if required tools are installed
check_required_tools() {
    local tools=("$@")
    print_status "Checking required tools..."
    
    for tool in "${tools[@]}"; do
        if ! command_exists "$tool"; then
            print_error "$tool is not installed or not in PATH"
            return 1
        fi
    done
    
    print_success "Required tools are available"
    return 0
}

# Function to check Azure login status
check_azure_login() {
    print_status "Checking Azure login status..."

    if ! az account show >/dev/null 2>&1; then
        print_warning "Not logged into Azure. Please log in..."
        az login
        
        # Verify login was successful
        if ! az account show >/dev/null 2>&1; then
            print_error "Azure login failed"
            return 1
        fi
    else
        print_success "Already logged into Azure"
        local current_account=$(az account show --query "name" -o tsv)
        local current_subscription=$(az account show --query "id" -o tsv)
        print_status "Current subscription: ${current_account} (${current_subscription})"
    fi
    
    return 0
}