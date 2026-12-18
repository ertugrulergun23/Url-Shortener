resource "aws_ecs_cluster" "main" {
  name = "${var.project_name}-${var.environment}-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# CloudWatch Log Groups
resource "aws_cloudwatch_log_group" "app" {
  name              = "/ecs/${var.project_name}-${var.environment}/app"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "analytic" {
  name              = "/ecs/${var.project_name}-${var.environment}/analytic"
  retention_in_days = 7
}

# IAM Role: ECS Task Execution (ECR pull, CloudWatch logs, Secrets Manager read)
resource "aws_iam_role" "ecs_task_execution" {
  name = "${var.project_name}-${var.environment}-ecs-exec-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "ecs_task_execution_default" {
  role       = aws_iam_role.ecs_task_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "ecs_secrets_access" {
  name = "${var.project_name}-${var.environment}-secrets-access"
  role = aws_iam_role.ecs_task_execution.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = [
          aws_secretsmanager_secret.app.arn,
          aws_secretsmanager_secret.analytic.arn
        ]
      }
    ]
  })
}

# IAM Role: App ECS Task Role (can only send messages to SQS)
resource "aws_iam_role" "app_task" {
  name = "${var.project_name}-${var.environment}-app-task-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "app_sqs_send" {
  name = "${var.project_name}-${var.environment}-app-sqs-send"
  role = aws_iam_role.app_task.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = [
          aws_sqs_queue.user_events.arn,
          aws_sqs_queue.analytics_events.arn
        ]
      }
    ]
  })
}

# IAM Role: Analytic ECS Task Role (can consume/delete messages from SQS)
resource "aws_iam_role" "analytic_task" {
  name = "${var.project_name}-${var.environment}-analytic-task-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "analytic_sqs_consume" {
  name = "${var.project_name}-${var.environment}-analytic-sqs-consume"
  role = aws_iam_role.analytic_task.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:ChangeMessageVisibility",
          "sqs:GetQueueAttributes"
        ]
        Resource = [
          aws_sqs_queue.user_events.arn,
          aws_sqs_queue.analytics_events.arn
        ]
      }
    ]
  })
}

# --- Task Definition: App Service ---
resource "aws_ecs_task_definition" "app" {
  family                   = "${var.project_name}-${var.environment}-app"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = var.app_cpu
  memory                   = var.app_memory
  execution_role_arn       = aws_iam_role.ecs_task_execution.arn
  task_role_arn            = aws_iam_role.app_task.arn

  container_definitions = jsonencode([
    {
      name      = "app"
      image     = "${aws_ecr_repository.app.repository_url}:latest"
      essential = true

      portMappings = [
        {
          containerPort = 8000
          hostPort      = 8000
          protocol      = "tcp"
        }
      ]

      environment = [
        { name = "DB_NAME", value = var.app_db_name },
        { name = "DB_HOST", value = aws_db_instance.app_db.address },
        { name = "REDIS_HOST", value = aws_elasticache_replication_group.redis.primary_endpoint_address },
        { name = "SQS_USER_QUEUE_URL", value = aws_sqs_queue.user_events.url },
        { name = "SQS_ANALYTICS_QUEUE_URL", value = aws_sqs_queue.analytics_events.url }
      ]

      secrets = [
        { name = "DB_USER", valueFrom = "${aws_secretsmanager_secret.app.arn}:DB_USER::" },
        { name = "DB_PASSWORD", valueFrom = "${aws_secretsmanager_secret.app.arn}:DB_PASSWORD::" },
        { name = "SECRET_KEY", valueFrom = "${aws_secretsmanager_secret.app.arn}:SECRET_KEY::" }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.app.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "app"
        }
      }
    }
  ])
}

# --- Task Definition: Analytic Service ---
resource "aws_ecs_task_definition" "analytic" {
  family                   = "${var.project_name}-${var.environment}-analytic"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = var.analytic_cpu
  memory                   = var.analytic_memory
  execution_role_arn       = aws_iam_role.ecs_task_execution.arn
  task_role_arn            = aws_iam_role.analytic_task.arn

  container_definitions = jsonencode([
    {
      name      = "analytic"
      image     = "${aws_ecr_repository.analytic.repository_url}:latest"
      essential = true

      portMappings = [
        {
          containerPort = 8000
          hostPort      = 8000
          protocol      = "tcp"
        }
      ]

      environment = [
        { name = "DB_NAME", value = var.analytic_db_name },
        { name = "DB_HOST", value = aws_db_instance.analytic_db.address },
        { name = "SQS_USER_QUEUE_URL", value = aws_sqs_queue.user_events.url },
        { name = "SQS_ANALYTICS_QUEUE_URL", value = aws_sqs_queue.analytics_events.url }
      ]

      secrets = [
        { name = "DB_USER", valueFrom = "${aws_secretsmanager_secret.analytic.arn}:DB_USER::" },
        { name = "DB_PASSWORD", valueFrom = "${aws_secretsmanager_secret.analytic.arn}:DB_PASSWORD::" },
        { name = "SECRET_KEY", valueFrom = "${aws_secretsmanager_secret.analytic.arn}:SECRET_KEY::" }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.analytic.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "analytic"
        }
      }
    }
  ])
}

# --- ECS Service: App ---
resource "aws_ecs_service" "app" {
  name            = "${var.project_name}-${var.environment}-app"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = var.app_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.app_ecs_tasks.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.app.arn
    container_name   = "app"
    container_port   = 8000
  }

  lifecycle {
    ignore_changes = [desired_count]
  }

  depends_on = [aws_lb_listener.https]
}

# --- ECS Service: Analytic ---
resource "aws_ecs_service" "analytic" {
  name            = "${var.project_name}-${var.environment}-analytic"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.analytic.arn
  desired_count   = var.analytic_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.analytic_ecs_tasks.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.analytic.arn
    container_name   = "analytic"
    container_port   = 8000
  }

  depends_on = [aws_lb_listener.https]
}

# --- Auto Scaling for App Service ---
resource "aws_appautoscaling_target" "app" {
  max_capacity       = var.app_max_capacity
  min_capacity       = var.app_min_capacity
  resource_id        = "service/${aws_ecs_cluster.main.name}/${aws_ecs_service.app.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

resource "aws_appautoscaling_policy" "app_cpu" {
  name               = "${var.project_name}-${var.environment}-app-cpu-scaling"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.app.resource_id
  scalable_dimension = aws_appautoscaling_target.app.scalable_dimension
  service_namespace  = aws_appautoscaling_target.app.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
    target_value       = 70.0
    scale_in_cooldown  = 300
    scale_out_cooldown = 60
  }
}
