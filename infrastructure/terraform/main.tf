terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    pinecone = {
      source  = "pinecone-io/pinecone"
      version = "~> 0.6"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

provider "pinecone" {
  api_key = var.pinecone_api_key
}

# ---------------- Pinecone Index ----------------
resource "pinecone_index" "rag_index" {
  name      = var.pinecone_index_name
  dimension = var.embedding_dimensions
  metric    = "cosine"

  spec = {
    serverless = {
      cloud  = var.pinecone_cloud
      region = var.pinecone_region
    }
  }
}

# ---------------- EKS Cluster ----------------
module "eks" {
  source          = "terraform-aws-modules/eks/aws"
  version         = "~> 20.0"
  cluster_name    = "${var.project_name}-cluster"
  cluster_version = "1.29"
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets

  eks_managed_node_groups = {
    default = {
      min_size       = 2
      max_size       = 10
      desired_size   = 3
      instance_types = ["m6i.large"]
    }
  }

  tags = local.tags
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "${var.project_name}-vpc"
  cidr = "10.0.0.0/16"

  azs             = var.availability_zones
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = true

  tags = local.tags
}

# ---------------- Secrets Manager for API keys ----------------
resource "aws_secretsmanager_secret" "rag_secrets" {
  name = "${var.project_name}/api-keys"
}

resource "aws_secretsmanager_secret_version" "rag_secrets_version" {
  secret_id = aws_secretsmanager_secret.rag_secrets.id
  secret_string = jsonencode({
    PINECONE_API_KEY  = var.pinecone_api_key
    OPENAI_API_KEY    = var.openai_api_key
    ANTHROPIC_API_KEY = var.anthropic_api_key
    JWT_SECRET_KEY     = var.jwt_secret_key
  })
}

# ---------------- ECR repositories (one per microservice) ----------------
locals {
  services = [
    "api-gateway", "auth-service", "ingestion-service", "chunking-service",
    "embedding-service", "retrieval-service", "llm-service",
    "notification-service", "monitoring-service"
  ]
  tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}

resource "aws_ecr_repository" "service_repos" {
  for_each             = toset(local.services)
  name                 = "${var.project_name}/${each.value}"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = local.tags
}
