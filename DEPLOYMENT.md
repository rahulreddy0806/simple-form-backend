# Deployment Guide

## Setup (One-time)

1. **Configure OIDC in AWS**:
   ```bash
   # Update GITHUB_REPO in setup-oidc.sh with your repo path
   # Example: "yourusername/RahulProject"
   ./setup-oidc.sh
   ```

2. **Bootstrap CDK** (if not done):
   ```bash
   cd simple-form-infrastructure
   cdk bootstrap aws://634250760707/us-west-2
   ```

## Deployment Flow

- **Staging**: Auto-deploys on push to `main` branch
- **Production**: Deploys when you create a GitHub release

## Manual Deployment

```bash
# Deploy staging
cd simple-form-infrastructure
cdk deploy SimpleFormStaging

# Deploy production  
cd simple-form-infrastructure
cdk deploy SimpleFormProd
```

## Environment Variables

The frontend automatically gets the API URL from the deployed infrastructure.