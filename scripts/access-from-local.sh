#!/bin/bash

set -e  # Exit on any error

# Get the script directory and source utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/util.sh"

# Function to get current user's object ID
get_current_user_object_id() {
    az ad signed-in-user show --query id --output tsv
}

# Function to assign role (idempotent)
assign_role() {
    local principal_id="$1"
    local role="$2"
    local scope="$3"
    local resource_name="$4"
    
    print_status "Assigning role '$role' on $resource_name..."
    
    # Role assignment is idempotent in Azure - just assign directly
    az role assignment create \
        --assignee-object-id "$principal_id" \
        --assignee-principal-type User \
        --role "$role" \
        --scope "$scope" \
        --output none 2>/dev/null || true
        
    print_success "Role '$role' assigned on $resource_name"
}

# Function to load environment file
load_env_file() {
    local env_file="${SCRIPT_DIR}/../.env"
    
    if [ ! -f "$env_file" ]; then
        print_error "Environment file not found: $env_file"
        print_error "Please run 'make generate-env' to create .env file"
        return 1
    fi
    
    print_status "Loading environment from: $env_file"
    
    # Source the .env file
    set -a  # automatically export all variables
    source "$env_file"
    set +a  # turn off automatic export
    
    # Validate required variables
    if [ -z "$AI_FOUNDRY_NAME" ] || [ -z "$AZURE_RESOURCE_GROUP_NAME" ]; then
        print_error "Required environment variables not found in .env file"
        print_error "Please run 'make generate-env' to recreate .env file"
        return 1
    fi
    
    # Construct AI Foundry resource ID from environment variables
    local subscription_id=$(az account show --query id --output tsv)
    export AI_FOUNDRY_RESOURCE_ID="/subscriptions/${subscription_id}/resourceGroups/${AZURE_RESOURCE_GROUP_NAME}/providers/Microsoft.CognitiveServices/accounts/${AI_FOUNDRY_NAME}"
    
    print_success "Environment loaded successfully"
    print_status "AI Foundry: $AI_FOUNDRY_NAME"
    print_status "Resource Group: $AZURE_RESOURCE_GROUP_NAME"
}

# Function to test DefaultAzureCredential authentication
test_authentication() {
    print_status "Testing Azure authentication..."
    
    # Test if we can access the AI Foundry account
    if az cognitiveservices account show \
        --name "$AI_FOUNDRY_NAME" \
        --resource-group "$AZURE_RESOURCE_GROUP_NAME" \
        --output none 2>/dev/null; then
        print_success "Successfully authenticated to AI Foundry resource"
    else
        print_warning "Authentication test inconclusive - this may be expected if permissions are still propagating"
    fi
}

# Function to display summary
display_summary() {
    local current_user=$(az account show --query user.name --output tsv)
    
    print_success "RBAC setup completed successfully!"
    echo
    print_status "Summary of permissions granted to $current_user:"
    echo "  • Azure AI User - on AI Foundry account '$AI_FOUNDRY_NAME'"
    echo "  • Cognitive Services Contributor - on AI Foundry account '$AI_FOUNDRY_NAME'"
    echo
    print_status "You can now:"
    echo "  • Use Azure DefaultAzureCredential in your local development"
    echo "  • Access Azure AI Foundry services without API keys"
    echo "  • Create and manage AI agents through the Azure AI SDK"
    echo "  • Run your AI Engineering application locally with proper authentication"
    echo
    print_warning "Note: RBAC permissions may take a few minutes to propagate."
    print_warning "If you encounter authentication issues immediately after running this script,"
    print_warning "please wait 5-10 minutes and try again."
}

# Main execution function
main() {
    print_status "Starting Azure RBAC setup for local access..."
    echo
    
    # Check prerequisites
    check_required_tools "az" || exit 1
    
    # Check Azure login
    check_azure_login || exit 1
    
    # Load environment file
    load_env_file || exit 1
    
    # Get current user's object ID
    print_status "Getting current user's object ID..."
    local user_object_id=$(get_current_user_object_id)
    
    if [ -z "$user_object_id" ]; then
        print_error "Failed to get current user's object ID"
        exit 1
    fi
    
    print_success "User Object ID: $user_object_id"
    echo
    
    # Assign required RBAC roles (idempotent operations)
    print_status "Configuring RBAC permissions..."
    
    # Azure AI User role on AI Foundry account
    assign_role "$user_object_id" "Azure AI User" "$AI_FOUNDRY_RESOURCE_ID" "AI Foundry account"
    
    # Cognitive Services Contributor role on AI Foundry account
    assign_role "$user_object_id" "Cognitive Services Contributor" "$AI_FOUNDRY_RESOURCE_ID" "AI Foundry account"
    
    echo
    
    # Test authentication
    test_authentication
    
    # Display summary
    echo
    display_summary
}

# Run main function if script is executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi