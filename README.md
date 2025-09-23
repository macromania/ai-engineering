# Multi Agent Try 1

This repository contains code for experimenting with multi-agent systems using AI agents. The project is structured to facilitate the development and testing of various agent interactions and behaviors.

## 🚀 Quick Start

### Prerequisites

- [Azure CLI](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli) installed and configured
- [Terraform](https://learn.hashicorp.com/tutorials/terraform/install-cli) >= 1.0
- [Python](https://www.python.org/downloads/) >= 3.8
- [Poetry](https://python-poetry.org/docs/#installation) for dependency management

### 1. Setup Environment

First, install all dependencies:

```bash
make restore
```

### 2. Azure Authentication

Log in to Azure and set your subscription:

```bash
# Login to Azure
az login

# List available subscriptions
az account list --output table

# Set your subscription (replace with your subscription ID)
az account set --subscription "your-subscription-id"
```

### 3. Provision Infrastructure

Deploy the Azure AI Foundry infrastructure using Terraform:

```bash
# Navigate to infrastructure directory and provision resources
make provision
```

This will:

- Create an Azure Resource Group
- Deploy Azure AI Foundry resource with GPT-4o model
- Set up an AI Foundry project
- Configure necessary permissions and networking

### 4. Generate Environment Configuration

After successful provisioning, generate your `.env` file from Terraform outputs:

```bash
# Generate .env file automatically
make generate-env
```

This creates a `.env` file with all necessary configuration values:

- AI Foundry endpoint and API keys
- Resource group and location details
- GPT-4o deployment information
- Project and resource identifiers

### 5. Verify Setup

Check that your environment is properly configured:

```bash
# Check if .env file was created
cat .env

# Verify Azure resources
az cognitiveservices account list --resource-group rg-aifoundry*
```

## 📁 Project Structure

```sh
├── infra/                  # Terraform infrastructure code
│   ├── main.tf            # Main infrastructure definitions
│   ├── outputs.tf         # Output values for .env generation
│   ├── variables.tf       # Input variables
│   └── providers.tf       # Provider configurations
├── scripts/               # Utility scripts
│   ├── provision.sh       # Infrastructure provisioning
│   ├── generate-env.sh    # Environment file generation
│   ├── restore.sh         # Dependency installation
│   └── util.sh           # Common utility functions
├── src/                   # Application source code
├── Makefile              # Common tasks and commands
├── pyproject.toml        # Python project configuration
└── README.md             # This file
```

## 🛠️ Available Commands

Use the Makefile for common tasks:

```bash
make help          # Show all available commands
make restore       # Install all dependencies
make provision     # Provision Azure infrastructure
make generate-env  # Generate .env from Terraform outputs
```

## 🔧 Manual Configuration

If you need to manually configure your environment:

1. **Copy the example environment file:**

   ```bash
   cp .env.example .env
   ```

2. **Get Terraform outputs manually:**

   ```bash
   cd infra
   terraform output
   ```

3. **Update `.env` with the output values**

## 🔐 Security Notes

- The `.env` file contains sensitive information (API keys, endpoints)
- Never commit `.env` files to version control
- The `.env` file is already in `.gitignore`
- Use Azure Key Vault for production deployments

## 🧹 Cleanup

To destroy the infrastructure and clean up resources:

```bash
cd infra
terraform destroy
```

## 🐛 Troubleshooting

### Common Issues

1. **Terraform state errors:**

   ```bash
   cd infra
   terraform init
   terraform plan
   ```

2. **Azure authentication issues:**

   ```bash
   az logout
   az login
   az account show
   ```

3. **Missing dependencies:**

   ```bash
   make restore
   ```

4. **Environment file not generated:**

   ```bash
   # Check if Terraform has been applied
   ls infra/terraform.tfstate
   
   # Regenerate environment file
   make generate-env
   ```

## 📖 Additional Resources

- [Azure AI Foundry Documentation](https://docs.microsoft.com/en-us/azure/ai-foundry/)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure CLI Reference](https://docs.microsoft.com/en-us/cli/azure/reference-index)
