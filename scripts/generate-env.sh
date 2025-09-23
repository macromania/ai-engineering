#!/bin/bash

# generate-env.sh - Generate .env file from Terraform outputs
# Usage: ./generate-env.sh [path-to-terraform-directory]

set -e

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source utility functions
# shellcheck source=./util.sh
source "${SCRIPT_DIR}/util.sh"

# Set default terraform directory
TERRAFORM_DIR="${1:-./infra}"
ENV_FILE=".env"

print_status "🚀 Generating .env file from Terraform outputs..."

# Check if terraform directory exists
if [ ! -d "$TERRAFORM_DIR" ]; then
    print_error "Terraform directory '$TERRAFORM_DIR' not found"
    exit 1
fi

# Check if terraform state exists
if [ ! -f "$TERRAFORM_DIR/terraform.tfstate" ]; then
    print_error "No terraform state found. Run 'terraform apply' first."
    exit 1
fi

# Check required tools
if ! check_required_tools "terraform"; then
    exit 1
fi

# Change to terraform directory
cd "$TERRAFORM_DIR"

# Function to get terraform output safely
get_output() {
    local output_name="$1"
    if terraform output "$output_name" >/dev/null 2>&1; then
        terraform output -raw "$output_name" 2>/dev/null
    else
        echo ""
    fi
}

# Generate .env file
ENV_CONTENT=$(cat << EOF
# Azure AI Foundry Configuration
# Generated on $(date)
# From Terraform state in: $TERRAFORM_DIR

# Azure Resource Group
AZURE_RESOURCE_GROUP_NAME=$(get_output "resource_group_name")
AZURE_LOCATION=$(get_output "resource_group_location")

# AI Foundry Resource
AI_FOUNDRY_NAME=$(get_output "ai_foundry_name")
AI_FOUNDRY_ENDPOINT=$(get_output "ai_foundry_endpoint")
AI_FOUNDRY_PRIMARY_KEY=$(get_output "ai_foundry_primary_key")

# AI Foundry Project
AI_FOUNDRY_PROJECT_NAME=$(get_output "ai_foundry_project_name")
AI_FOUNDRY_PROJECT_ID=$(get_output "ai_foundry_project_id")

# GPT-4.1 Deployment
GPT_4_1_DEPLOYMENT_NAME=$(get_output "gpt_4_1_deployment_name")
GPT_4_1_DEPLOYMENT_ID=$(get_output "gpt_4_1_deployment_id")

# Unique Suffix (for reference)
UNIQUE_SUFFIX=$(get_output "unique_suffix")

# Additional environment variables (set manually if needed)
# AZURE_SUBSCRIPTION_ID=
# AZURE_TENANT_ID=
# AZURE_CLIENT_ID=
# AZURE_CLIENT_SECRET=
EOF
)

# Go back to original directory
cd - > /dev/null

# Write to .env file
echo "$ENV_CONTENT" > "$ENV_FILE"

print_success "✅ .env file generated successfully!"
print_status "📍 Location: $(pwd)/$ENV_FILE"

# Show what was generated
print_status "📋 Generated environment variables:"
echo "----------------------------------------"
grep -E "^[A-Z_]+" "$ENV_FILE" | grep -v "^#" | while read -r line; do
    var_name=$(echo "$line" | cut -d'=' -f1)
    var_value=$(echo "$line" | cut -d'=' -f2-)
    if [ -n "$var_value" ]; then
        print_success "✓ $var_name"
    else
        print_warning "⚠ $var_name (empty - may need manual configuration)"
    fi
done

print_warning "⚠️  Important Notes:"
echo "1. The .env file contains sensitive information - do not commit it to version control"
echo "2. Add .env to your .gitignore file if not already present"
echo "3. Verify that AI_FOUNDRY_PRIMARY_KEY contains the correct API key"
echo "4. Set additional Azure credentials manually if needed for your application"

# Check if .gitignore exists and .env is ignored
if [ -f ".gitignore" ]; then
    if ! grep -q "^\.env$" .gitignore; then
        print_status "💡 Consider adding '.env' to your .gitignore file:"
        echo "echo '.env' >> .gitignore"
    fi
else
    print_status "💡 Consider creating a .gitignore file with:"
    echo "echo '.env' > .gitignore"
fi

print_success "🎉 Done! Your .env file is ready to use."