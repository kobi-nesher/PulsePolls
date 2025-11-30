# polls-infra

Terraform configuration that provisions the shared AWS infrastructure for the
polls platform: VPC networking, the EKS cluster, and the supporting Helm
deployments (Argo CD, ingress-nginx, etc.).

## Prerequisites

- Terraform **1.5+**
- AWS credentials with permissions to create networking, EKS, IAM, and
  load-balancing resources
- kubectl (optional) for post-provisioning validation

## Repository layout

- `main.tf` – orchestrates the VPC and EKS modules and wires the Helm
  releases.
- `helm-releases.tf` – Argo CD and ingress Helm deployments.
- `modules/` – local modules for the VPC and EKS stacks.
- `variables.tf` – declares required input variables (no defaults).
- `defaults.auto.tfvars` – default values loaded automatically by Terraform.
- `example.tfvars` – reference file other operators can copy/edit.

## Variable management

All variables must be provided explicitly. The recommended flow is:

1. Keep shared defaults in `defaults.auto.tfvars` (already versioned).
2. For environment-specific overrides copy `example.tfvars`:

   ```bash
   cp example.tfvars dev.tfvars
   # edit dev.tfvars with the desired overrides
   terraform plan -var-file=dev.tfvars
   terraform apply -var-file=dev.tfvars
   ```

3. Sensitive values (e.g., `argocd_admin_password_hash`) should be replaced
   before running `apply`.

You can still override individual values via `-var` flags if needed.

## Usage

```bash
cd polls-infra
terraform init
terraform plan             # uses defaults.auto.tfvars
terraform apply             # or -var-file=<env>.tfvars
```

To tear down everything:

```bash
terraform destroy          # uses the same tfvars inputs
```

## Helpful commands

- `terraform fmt` – format configuration files.
- `terraform validate` – static validation before planning.
- `terraform state list` – inspect managed resources.
- `terraform output` – view exported values (cluster name, VPC ID, etc.).

## Notes

- `defaults.auto.tfvars` is tracked in git to preserve the previous defaults.
- `example.tfvars` is a documented template for other DevOps engineers.
- Adjust the VPC CIDRs, node instance types, and Helm chart versions to suit
  new environments.
- Additional tags can be provided via the `additional_tags` map variable.
