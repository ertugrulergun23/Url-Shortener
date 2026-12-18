# Dead Letter Queues for failed event processing
resource "aws_sqs_queue" "user_events_dlq" {
  name                      = "${var.project_name}-${var.environment}-user-events-dlq"
  message_retention_seconds = 1209600 # 14 days
  sqs_managed_sse_enabled   = true
}

resource "aws_sqs_queue" "analytics_events_dlq" {
  name                      = "${var.project_name}-${var.environment}-analytics-events-dlq"
  message_retention_seconds = 1209600 # 14 days
  sqs_managed_sse_enabled   = true
}

# Primary SQS Queues
resource "aws_sqs_queue" "user_events" {
  name                       = "${var.project_name}-${var.environment}-user-events"
  visibility_timeout_seconds = 60
  message_retention_seconds  = 345600 # 4 days
  sqs_managed_sse_enabled    = true

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.user_events_dlq.arn
    maxReceiveCount     = 3
  })
}

resource "aws_sqs_queue" "analytics_events" {
  name                       = "${var.project_name}-${var.environment}-analytics-events"
  visibility_timeout_seconds = 60
  message_retention_seconds  = 345600 # 4 days
  sqs_managed_sse_enabled    = true

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.analytics_events_dlq.arn
    maxReceiveCount     = 3
  })
}
