variable "project_name" {
  description = "Project name prefix for all resources"
  type        = string
  default     = "enterprise-rag"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "production"
}

variable "aws_region" {
  description = "AWS region for infrastructure"
  type        = string
  default     = "us-east-1"
}

variable "availability_zones" {
  description = "AZs for the VPC"
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

variable "pinecone_api_key" {
  description = "Pinecone API key"
  type        = string
  sensitive   = true
}

variable "pinecone_index_name" {
  description = "Name of the Pinecone index"
  type        = string
  default     = "enterprise-rag-index"
}

variable "pinecone_cloud" {
  description = "Pinecone serverless cloud provider"
  type        = string
  default     = "aws"
}

variable "pinecone_region" {
  description = "Pinecone serverless region"
  type        = string
  default     = "us-east-1"
}

variable "embedding_dimensions" {
  description = "Vector dimensionality for the embedding model in use"
  type        = number
  default     = 1536
}

variable "openai_api_key" {
  description = "OpenAI API key (for embeddings)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "anthropic_api_key" {
  description = "Anthropic API key (for RAG answer generation)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "jwt_secret_key" {
  description = "Secret key used to sign JWTs"
  type        = string
  sensitive   = true
}
