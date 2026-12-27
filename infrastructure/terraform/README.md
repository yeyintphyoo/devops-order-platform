# AWS Terraform Infrastructure

Infrastructure as Code for the DevOps Order Platform.

## Architecture

- `bootstrap/`: Terraform remote-state infrastructure.
- `modules/`: Reusable infrastructure modules.
- `environments/aws-lab/`: Cost-controlled AWS lab environment.

## Operating constraints

- Initial AWS region: eu-north-1.
- Monthly budget target: USD 20.
- Temporary role-based authentication only.
- No credentials or Terraform state committed to Git.
- All infrastructure changes require plan review.
- All repository changes require protected pull requests.
- Existing local Kubernetes infrastructure remains independent.
