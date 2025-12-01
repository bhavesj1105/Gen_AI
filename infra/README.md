# Infrastructure

This directory contains infrastructure configuration and deployment files.

## Contents

- `docker-compose.yml` - Local development environment setup
- `terraform/` - Infrastructure as Code for cloud deployment

## Getting Started

### Local Development

```bash
docker-compose up -d
```

### Cloud Deployment

```bash
cd terraform
terraform init
terraform plan
terraform apply
```
