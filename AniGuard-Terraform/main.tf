
data "aws_vpc" "default" {
  default = true
}

resource "aws_security_group" "aniguard_sg" {
  name        = "${var.project_name}-security-group"
  description = "Allow access to AniGuard Streamlit application"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "Streamlit Web Application"
    from_port   = var.app_port
    to_port     = var.app_port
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
    Name    = "${var.project_name}-SG"
    Project = var.project_name
  }
}

# AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# S3 configuration
data "aws_caller_identity" "current" {}

resource "aws_s3_bucket" "aniguard_bucket" {
  bucket = "aniguard-${data.aws_caller_identity.current.account_id}-ap-south-1"

  tags = {
    Name    = "AniGuard deployment Bucket"
    Project = var.project_name
  }
}

# Block all public access
resource "aws_s3_bucket_public_access_block" "aniguard_bucket_security" {
  bucket = aws_s3_bucket.aniguard_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_object" "aniguard_app" {
  bucket = aws_s3_bucket.aniguard_bucket.id
  key    = "AniGuard-EC2.zip"
  source = "${path.module}/../AniGuard-EC2.zip"
  etag   = filemd5("${path.module}/../AniGuard-EC2.zip")
}

# IAM Role
resource "aws_iam_role" "aniguard_ec2_role" {
  name = "${var.project_name}-EC2-Role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "aniguard_s3_policy" {
  name = "${var.project_name}-s3-Read-Policy"
  role = aws_iam_role.aniguard_ec2_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "s3:GetObject"
      ]
      Resource = "${aws_s3_bucket.aniguard_bucket.arn}/*"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ssm_policy" {
  role       = aws_iam_role.aniguard_ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "aniuard_profile" {
  name = "${var.project_name}-Instance-Profile"
  role = aws_iam_role.aniguard_ec2_role.name
}

# EC2 Instance
resource "aws_instance" "aniguard_ec2" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type

  vpc_security_group_ids = [
    aws_security_group.aniguard_sg.id
  ]

  iam_instance_profile = aws_iam_instance_profile.aniuard_profile.name

  associate_public_ip_address = true

  user_data = templatefile("${path.module}/user_data.sh", {
    bucket_name = aws_s3_bucket.aniguard_bucket.bucket
  })

  # Recreate EC2 when user_data.sh changes
  user_data_replace_on_change = true

  root_block_device {
    volume_size = 10
    volume_type = "gp3"
  }

  tags = {
    Name    = "${var.project_name}-EC2"
    Project = var.project_name
  }
}
