variable "aws_region" {
  description = "AWS region where the infrastructure will be deployed"
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Project name used as prefix for all AWS resources"
  type        = string
  default     = "url-shortener"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "domain_name" {
  description = "Custom domain name routed to the ALB via Route 53"
  type        = string
  default     = "short.example.com"
}

# --- App Service ---
variable "app_cpu" {
  description = "Fargate CPU units for the app service"
  type        = number
  default     = 512
}

variable "app_memory" {
  description = "Fargate memory (MiB) for the app service"
  type        = number
  default     = 1024
}

variable "app_desired_count" {
  description = "Initial desired task count for the app service"
  type        = number
  default     = 3
}

variable "app_min_capacity" {
  description = "Minimum task count for app auto scaling"
  type        = number
  default     = 3
}

variable "app_max_capacity" {
  description = "Maximum task count for app auto scaling"
  type        = number
  default     = 10
}

# --- Analytic Service ---
variable "analytic_cpu" {
  description = "Fargate CPU units for the analytic service"
  type        = number
  default     = 256
}

variable "analytic_memory" {
  description = "Fargate memory (MiB) for the analytic service"
  type        = number
  default     = 512
}

variable "analytic_desired_count" {
  description = "Desired task count for the analytic service"
  type        = number
  default     = 1
}

# --- Databases & Redis ---
variable "db_instance_class" {
  description = "RDS PostgreSQL instance class"
  type        = string
  default     = "db.t4g.micro"
}

variable "app_db_name" {
  description = "Database name for app-db"
  type        = string
  default     = "app_db"
}

variable "app_db_user" {
  description = "Master username for app-db"
  type        = string
  default     = "app_user"
}

variable "analytic_db_name" {
  description = "Database name for analytic-db"
  type        = string
  default     = "analytic_db"
}

variable "analytic_db_user" {
  description = "Master username for analytic-db"
  type        = string
  default     = "analytic_user"
}

variable "redis_node_type" {
  description = "ElastiCache Redis node type (dev/portfolio sized)"
  type        = string
  default     = "cache.t4g.micro"
}
