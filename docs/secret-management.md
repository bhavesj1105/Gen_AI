# Secret Management

## Local Development

For local development, use the `.env` file in the `backend/` directory:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/visaguard
JWT_SECRET="localdevsecret"
S3_KEY="minio"
S3_SECRET="minio123"
S3_ENDPOINT="http://localhost:9000"
```

Copy `.env.example` to `.env` and modify as needed.

## Production

### Strategy

- **AWS Secrets Manager** for sensitive credentials
- **GitHub Secrets** for CI/CD pipeline
- **No secrets in code** - all secrets loaded from secure stores

### Implementation Plan

1. Store secrets in AWS Secrets Manager
2. Use IAM roles for AWS access (no hardcoded keys)
3. CI/CD pipelines pull secrets from GitHub Secrets
4. Application retrieves secrets at runtime from AWS Secrets Manager

### Secret Rotation

- Enable automatic rotation in AWS Secrets Manager
- Use versioning for safe updates
- Update GitHub Secrets when rotating production credentials

## Best Practices

✓ Never commit `.env` files to Git (already in `.gitignore`)  
✓ Use different secrets for each environment  
✓ Rotate secrets regularly  
✓ Use least-privilege access patterns  
✓ Audit secret access logs
