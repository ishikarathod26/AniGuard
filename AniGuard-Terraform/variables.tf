variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "AniGuard"
}

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
}

variable "app_port" {
  description = "Streamlit application port"
  type        = number
  default     = 8501
}