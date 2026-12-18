# Random passwords & JWT secret keys
resource "random_password" "app_db" {
  length  = 24
  special = false
}

resource "random_password" "analytic_db" {
  length  = 24
  special = false
}

resource "random_password" "app_jwt_secret" {
  length  = 32
  special = false
}

resource "random_password" "analytic_jwt_secret" {
  length  = 32
  special = false
}

# Secrets Manager: App Service Secrets
resource "aws_secretsmanager_secret" "app" {
  name                    = "${var.project_name}/${var.environment}/app-secrets"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({
    DB_USER     = var.app_db_user
    DB_PASSWORD = random_password.app_db.result
    SECRET_KEY  = random_password.app_jwt_secret.result
  })
}

# Secrets Manager: Analytic Service Secrets
resource "aws_secretsmanager_secret" "analytic" {
  name                    = "${var.project_name}/${var.environment}/analytic-secrets"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "analytic" {
  secret_id = aws_secretsmanager_secret.analytic.id
  secret_string = jsonencode({
    DB_USER     = var.analytic_db_user
    DB_PASSWORD = random_password.analytic_db.result
    SECRET_KEY  = random_password.analytic_jwt_secret.result
  })
}
