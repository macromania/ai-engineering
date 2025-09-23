## Create a random string ## 
resource "random_string" "unique" {
  length      = 5
  min_numeric = 5
  numeric     = true
  special     = false
  lower       = true
  upper       = false
}

## Create a resource group for the resources to be stored in ##
resource "azurerm_resource_group" "rg" {
  name     = "rg-ai-eng-${random_string.unique.result}"
  location = var.location
}

########## Create AI Foundry resource ##########

## Create the AI Foundry resource ##
resource "azapi_resource" "ai_foundry" {
  type                      = "Microsoft.CognitiveServices/accounts@2025-06-01"
  name                      = "ai-eng-${random_string.unique.result}"
  parent_id                 = azurerm_resource_group.rg.id
  location                  = var.location
  schema_validation_enabled = false

  body = {
    kind = "AIServices"
    sku = {
      name = "S0"
    }
    identity = {
      type = "SystemAssigned"
    }

    properties = {
      # Support both Entra ID and API Key authentication for Cognitive Services account
      disableLocalAuth = false

      # Specifies that this is an AI Foundry resourceyes
      allowProjectManagement = true

      # Set custom subdomain name for DNS names created for this Foundry resource
      customSubDomainName = "ai-eng-${random_string.unique.result}"
    }
  }

  response_export_values = {
    principal_id = "identity.principalId"
    endpoint     = "properties.endpoint"
  }
}

## Create a deployment for OpenAI's GPT-4.1 in the AI Foundry resource ##
resource "azurerm_cognitive_deployment" "aifoundry_deployment_gpt_4_1" {
  depends_on = [
    azapi_resource.ai_foundry
  ]

  name                 = "gpt-4.1"
  cognitive_account_id = azapi_resource.ai_foundry.id

  sku {
    name     = "GlobalStandard"
    capacity = 1
  }

  model {
    format  = "OpenAI"
    name    = "gpt-4.1"
    version = "2025-04-14"
  }
}

## Create AI Foundry project ##
resource "azapi_resource" "ai_foundry_project" {
  type                      = "Microsoft.CognitiveServices/accounts/projects@2025-06-01"
  name                      = "ai-eng-project-${random_string.unique.result}"
  parent_id                 = azapi_resource.ai_foundry.id
  location                  = var.location
  schema_validation_enabled = false

  body = {
    sku = {
      name = "S0"
    }
    identity = {
      type = "SystemAssigned"
    }

    properties = {
      displayName = "project"
      description = "My first project"
    }
  }
}

# Data source to get the AI Foundry account keys
data "azurerm_cognitive_account" "ai_foundry" {
  depends_on          = [azapi_resource.ai_foundry]
  name                = azapi_resource.ai_foundry.name
  resource_group_name = azurerm_resource_group.rg.name
}
