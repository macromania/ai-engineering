#!/bin/bash

set -e  # Exit on any error

# Get the script directory and source utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/util.sh"

# Check if required tools are installed
if ! check_required_tools "az" "terraform"; then
    exit 1
fi

# Check Azure login status
if ! check_azure_login; then
    exit 1
fi

print_status "Setting Subscription ID for terraform..."
export ARM_SUBSCRIPTION_ID=$(az account show --query id --output tsv)

# Change to the infra directory
INFRA_DIR="${SCRIPT_DIR}/../infra"

if [ ! -d "$INFRA_DIR" ]; then
    print_error "Infrastructure directory not found: $INFRA_DIR"
    exit 1
fi

cd "$INFRA_DIR"
print_status "Working in directory: $(pwd)"

# Initialize Terraform
print_status "Initializing Terraform..."
if terraform init; then
    print_success "Terraform initialization completed"
else
    print_error "Terraform initialization failed"
    exit 1
fi

# Validate Terraform configuration
print_status "Validating Terraform configuration..."
if terraform validate; then
    print_success "Terraform configuration is valid"
else
    print_error "Terraform configuration validation failed"
    exit 1
fi

# Format check (optional, doesn't fail the script)
print_status "Checking Terraform formatting..."
if terraform fmt -check; then
    print_success "Terraform files are properly formatted"
else
    print_warning "Some Terraform files need formatting. Run 'terraform fmt' to fix."
fi

# Run Terraform plan
print_status "Running Terraform plan..."
if terraform plan -out=tfplan; then
    print_success "Terraform plan completed successfully"
else
    print_error "Terraform plan failed"
    exit 1
fi

# Ask for confirmation before applying
echo
print_warning "About to apply the Terraform plan. This will create/modify/destroy Azure resources."
read -p "Do you want to continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_status "Operation cancelled by user"
    # Clean up the plan file
    rm -f tfplan
    exit 0
fi

# Apply Terraform configuration
print_status "Applying Terraform configuration..."
if terraform apply tfplan; then
    print_success "Terraform apply completed successfully!"
    
    # Clean up the plan file
    rm -f tfplan
    
    # Show outputs if any
    print_status "Terraform outputs:"
    terraform output
else
    print_error "Terraform apply failed"
    # Clean up the plan file
    rm -f tfplan
    exit 1
fi

print_success "Infrastructure provisioning completed successfully!"