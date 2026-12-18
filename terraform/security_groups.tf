# 1. ALB Security Group: Accepts HTTP/HTTPS from the internet
resource "aws_security_group" "alb" {
  name        = "${var.project_name}-${var.environment}-alb-sg"
  description = "Allow HTTP and HTTPS inbound traffic to ALB"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "HTTP from internet"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS from internet"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-alb-sg"
  }
}

# 2. App ECS Tasks Security Group: Accepts port 8000 only from ALB
resource "aws_security_group" "app_ecs_tasks" {
  name        = "${var.project_name}-${var.environment}-app-ecs-sg"
  description = "Allow inbound traffic to App ECS tasks from ALB only"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "FastAPI port from ALB"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-app-ecs-sg"
  }
}

# 3. Analytic ECS Tasks Security Group: Accepts port 8000 only from ALB
resource "aws_security_group" "analytic_ecs_tasks" {
  name        = "${var.project_name}-${var.environment}-analytic-ecs-sg"
  description = "Allow inbound traffic to Analytic ECS tasks from ALB only"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "FastAPI port from ALB"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-analytic-ecs-sg"
  }
}

# 4. App DB Security Group: Accepts PostgreSQL (5432) only from App ECS tasks
resource "aws_security_group" "app_db" {
  name        = "${var.project_name}-${var.environment}-app-db-sg"
  description = "Allow PostgreSQL inbound traffic from App ECS tasks"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "PostgreSQL from App ECS tasks"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.app_ecs_tasks.id]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-app-db-sg"
  }
}

# 5. Analytic DB Security Group: Accepts PostgreSQL (5432) only from Analytic ECS tasks
resource "aws_security_group" "analytic_db" {
  name        = "${var.project_name}-${var.environment}-analytic-db-sg"
  description = "Allow PostgreSQL inbound traffic from Analytic ECS tasks"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "PostgreSQL from Analytic ECS tasks"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.analytic_ecs_tasks.id]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-analytic-db-sg"
  }
}

# 6. Redis Security Group: Accepts Redis (6379) only from App ECS tasks (cache only)
resource "aws_security_group" "redis" {
  name        = "${var.project_name}-${var.environment}-redis-sg"
  description = "Allow Redis inbound traffic from App ECS tasks for caching"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "Redis from App ECS tasks"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.app_ecs_tasks.id]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-redis-sg"
  }
}

# 7. VPC Endpoints Security Group: Accepts HTTPS (443) from ECS tasks for SQS
resource "aws_security_group" "vpc_endpoints" {
  name        = "${var.project_name}-${var.environment}-vpce-sg"
  description = "Allow HTTPS inbound traffic from ECS tasks to AWS VPC endpoints"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "HTTPS from App and Analytic ECS tasks"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    security_groups = [
      aws_security_group.app_ecs_tasks.id,
      aws_security_group.analytic_ecs_tasks.id
    ]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-vpce-sg"
  }
}
