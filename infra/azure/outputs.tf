output "url" {
  description = "Public URL of the app."
  value       = "https://${azurerm_container_app.app.ingress[0].fqdn}"
}

output "registry" {
  description = "Set as the AZURE_REGISTRY repository variable."
  value       = azurerm_container_registry.main.login_server
}

output "deploy_client_id" {
  description = "Set as the AZURE_CLIENT_ID repository variable."
  value       = azurerm_user_assigned_identity.deploy.client_id
}

output "tenant_id" {
  description = "Set as the AZURE_TENANT_ID repository variable."
  value       = data.azurerm_client_config.current.tenant_id
}

output "resource_group" {
  description = "Set as the AZURE_RESOURCE_GROUP repository variable."
  value       = azurerm_resource_group.main.name
}

output "container_app" {
  description = "Set as the AZURE_CONTAINER_APP repository variable."
  value       = azurerm_container_app.app.name
}
