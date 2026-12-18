output "application_url" {
  description = "Unified HTTPS endpoint served via Route 53 and ALB"
  value       = "https://${var.domain_name}"
}

output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = aws_lb.main.dns_name
}

output "route53_name_servers" {
  description = "Name servers for the Route 53 hosted zone"
  value       = aws_route53_zone.main.name_servers
}

output "ecr_app_repository_url" {
  description = "ECR repository URL for the app service"
  value       = aws_ecr_repository.app.repository_url
}

output "ecr_analytic_repository_url" {
  description = "ECR repository URL for the analytic service"
  value       = aws_ecr_repository.analytic.repository_url
}

output "app_db_endpoint" {
  description = "PostgreSQL endpoint for app-db"
  value       = aws_db_instance.app_db.endpoint
}

output "analytic_db_endpoint" {
  description = "PostgreSQL endpoint for analytic-db"
  value       = aws_db_instance.analytic_db.endpoint
}

output "redis_endpoint" {
  description = "Primary endpoint of the ElastiCache Redis cluster (URL cache only)"
  value       = aws_elasticache_replication_group.redis.primary_endpoint_address
}

output "sqs_user_queue_url" {
  description = "SQS queue URL for user events"
  value       = aws_sqs_queue.user_events.url
}

output "sqs_analytics_queue_url" {
  description = "SQS queue URL for analytics click events"
  value       = aws_sqs_queue.analytics_events.url
}

output "sqs_vpc_endpoint_id" {
  description = "VPC Interface Endpoint ID for private SQS access"
  value       = aws_vpc_endpoint.sqs.id
}
