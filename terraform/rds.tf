resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-db-subnet-group"
  subnet_ids = aws_subnet.private[*].id

  tags = {
    Name = "${var.project_name}-${var.environment}-db-subnet-group"
  }
}

# 1. App Service PostgreSQL Database (isolated from analytic-db)
resource "aws_db_instance" "app_db" {
  identifier     = "${var.project_name}-${var.environment}-app-db"
  engine         = "postgres"
  engine_version = "16"
  instance_class = var.db_instance_class

  allocated_storage     = 20
  max_allocated_storage = 50
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name  = var.app_db_name
  username = var.app_db_user
  password = random_password.app_db.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.app_db.id]

  multi_az            = false
  publicly_accessible = false
  skip_final_snapshot = true
  deletion_protection = false

  tags = {
    Name = "${var.project_name}-${var.environment}-app-db"
  }
}

# 2. Analytic Service PostgreSQL Database (isolated from app-db)
resource "aws_db_instance" "analytic_db" {
  identifier     = "${var.project_name}-${var.environment}-analytic-db"
  engine         = "postgres"
  engine_version = "16"
  instance_class = var.db_instance_class

  allocated_storage     = 20
  max_allocated_storage = 50
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name  = var.analytic_db_name
  username = var.analytic_db_user
  password = random_password.analytic_db.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.analytic_db.id]

  multi_az            = false 
  publicly_accessible = false
  skip_final_snapshot = true
  deletion_protection = false

  tags = {
    Name = "${var.project_name}-${var.environment}-analytic-db"
  }
}
