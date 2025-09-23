# Resource Group outputs
output "resource_group_name" {
  description = "The name of the resource group"
  value       = azurerm_resource_group.rg.name
}

output "resource_group_location" {
  description = "The location of the resource group"
  value       = azurerm_resource_group.rg.location
}

# AI Foundry resource outputs
output "ai_foundry_name" {
  description = "The name of the AI Foundry resource"
  value       = azapi_resource.ai_foundry.name
}

output "ai_foundry_endpoint" {
  description = "The endpoint URL for the AI Foundry resource"
  value       = azapi_resource.ai_foundry.output.endpoint
}

# AI Foundry project outputs
output "ai_foundry_project_name" {
  description = "The name of the AI Foundry project"
  value       = azapi_resource.ai_foundry_project.name
}

output "ai_foundry_project_id" {
  description = "The ID of the AI Foundry project"
  value       = azapi_resource.ai_foundry_project.id
}

# GPT-4.1 deployment outputs
output "gpt_4_1_deployment_name" {
  description = "The name of the GPT-4.1 deployment"
  value       = azurerm_cognitive_deployment.aifoundry_deployment_gpt_4_1.name
}

output "gpt_4_1_deployment_id" {
  description = "The ID of the GPT-4.1 deployment"
  value       = azurerm_cognitive_deployment.aifoundry_deployment_gpt_4_1.id
}

# Random string for reference
output "unique_suffix" {
  description = "The unique suffix used in resource names"
  value       = random_string.unique.result
}
