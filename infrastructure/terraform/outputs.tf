output "eks_cluster_name" {
  value = module.eks.cluster_name
}

output "eks_cluster_endpoint" {
  value = module.eks.cluster_endpoint
}

output "pinecone_index_name" {
  value = pinecone_index.rag_index.name
}

output "ecr_repository_urls" {
  value = { for k, v in aws_ecr_repository.service_repos : k => v.repository_url }
}

output "secrets_manager_arn" {
  value = aws_secretsmanager_secret.rag_secrets.arn
}
