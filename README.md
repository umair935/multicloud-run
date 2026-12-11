# multicloud-run

One container image, deployed unchanged to **Google Cloud Run** and **Azure Container Apps** with Terraform, and shipped to both by GitHub Actions using OIDC federation instead of stored cloud keys.

[![CI](https://github.com/umair935/multicloud-run/actions/workflows/ci.yml/badge.svg)](https://github.com/umair935/multicloud-run/actions/workflows/ci.yml)
![Terraform](https://img.shields.io/badge/Terraform-844FBA?style=flat&logo=terraform&logoColor=white)
![Google Cloud](https://img.shields.io/badge/Google%20Cloud-Cloud%20Run-4285F4?style=flat&logo=googlecloud&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-Container%20Apps-0078D4?style=flat&logo=microsoftazure&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

The app reports which platform it is running on, so after a deploy both URLs return the same version from different clouds:

```json
{"message": "Hello from multicloud-run", "version": "3f2c1ab", "cloud": "gcp", "platform": "Cloud Run",
 "service": "multicloud-run", "revision": "multicloud-run-00004-xyz", "region": "asia-south1"}
```

<p align="center"><img src="docs/images/poster.jpg" alt="multicloud-run overview" width="460"></p>

## Screenshots

<p>
  <img src="docs/images/01-one-container-on-google-cloud-run.jpg" alt="One container on Google Cloud Run" width="49%">
  <img src="docs/images/02-and-on-azure-container-apps.jpg" alt="And on Azure Container Apps" width="49%">
</p>

## Architecture

```mermaid
flowchart LR
  gh[GitHub Actions] -->|OIDC token| wif[GCP Workload<br/>Identity Federation]
  gh -->|OIDC token| fic[Azure federated<br/>managed identity]
  wif --> ar[(Artifact Registry)]
  wif --> cr[Cloud Run<br/>asia-south1]
  fic --> acr[(Container Registry)]
  fic --> aca[Container Apps<br/>Central India]
  ar --> cr
  acr -->|managed identity pull| aca
  cr --> logs1[Cloud Logging]
  aca --> logs2[Log Analytics]
```

| | Google Cloud (`infra/gcp`) | Azure (`infra/azure`) |
|---|---|---|
| Runtime | Cloud Run v2 service, scales to zero, max 3 instances | Container App, scales to zero on HTTP, max 3 replicas |
| Registry | Artifact Registry, keeps the 10 newest images | Container Registry (Basic), admin user disabled |
| Image pull | Cloud Run service agent | User-assigned managed identity with AcrPull |
| CI identity | Workload Identity Federation, limited to `main` of this repo | Managed identity with a federated credential for `main` of this repo |
| CI permissions | push to the repository, deploy this one service | push to the registry, update this one app |
| Logs | Cloud Logging | Log Analytics workspace (30 days) |
| Health | startup probe on `/healthz` | liveness probe on `/healthz` |

Terraform owns the infrastructure and ignores the image field, so CI deploys never fight with `terraform apply`. The first apply uses Google's public hello image so the services exist before any CI run.

## Setup

Requirements: Terraform 1.6+, `gcloud` and `az` logged in with rights to create resources and IAM bindings.

**Google Cloud**

```bash
cd infra/gcp
cp terraform.tfvars.example terraform.tfvars   # project_id, github_repository
terraform init && terraform apply
```

**Azure**

```bash
cd infra/azure
cp terraform.tfvars.example terraform.tfvars   # subscription_id, registry_name, github_repository
terraform init && terraform apply
```

Then add these repository variables (Settings → Secrets and variables → Actions → Variables) from `terraform output`. None of them is a secret; access comes from the federation trust.

| Variable | From |
|---|---|
| `GCP_WORKLOAD_IDENTITY_PROVIDER`, `GCP_DEPLOY_SERVICE_ACCOUNT`, `GCP_IMAGE_REPOSITORY` | `infra/gcp` outputs |
| `GCP_REGION`, `GCP_SERVICE` | only if you changed the defaults |
| `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_REGISTRY`, `AZURE_RESOURCE_GROUP`, `AZURE_CONTAINER_APP` | `infra/azure` outputs |
| `AZURE_SUBSCRIPTION_ID` | your subscription |

Push a change under `app/` and the deploy workflow builds the image, pushes it to both registries, rolls out a new revision on each platform and checks that the new version answers. Each cloud's job is skipped until its variables are set, so you can use only one of them.

## Cost

Both platforms bill per request and scale to zero, so a demo like this normally stays inside the free allowances:

- **Cloud Run:** 2 million requests and 180,000 vCPU-seconds free per month. Artifact Registry includes 0.5 GB of free storage.
- **Container Apps:** 2 million requests and 180,000 vCPU-seconds free per month on the Consumption plan.
- **Azure Container Registry Basic** is about $5 a month and has no free tier; it is the main fixed cost. Log Analytics charges for ingested logs beyond the free 5 GB.

`terraform destroy` in each folder removes everything.

## Local run

```bash
docker build -t multicloud-run app
docker run -p 8080:8080 multicloud-run
curl localhost:8080/
```

## CI

Every push runs the app's unit tests, builds and runs the container, and for both stacks runs `terraform fmt -check`, `terraform validate` and `tflint`.

## License

MIT
