
#!/bin/bash

set -e

# 1. Update Ubuntu packages
apt-get update -y

# 2. Install required system packages
apt-get install -y python3 python3-pip python3-venv unzip curl

# 3. Install AWS CLI version 2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" \
  -o "/tmp/awscliv2.zip"

unzip -q /tmp/awscliv2.zip -d /tmp
/tmp/aws/install

# 4. Create application directory
mkdir -p /opt/aniguard

# 5. Download AniGuard application ZIP from S3
aws s3 cp "s3://${bucket_name}/AniGuard-EC2.zip" \
  /tmp/AniGuard-EC2.zip \
  --region ap-south-1

# 6. Extract application files
unzip -o /tmp/AniGuard-EC2.zip -d /opt/aniguard

# 7. Create Python virtual environment
python3 -m venv /opt/aniguard/venv

# 8. Upgrade pip
/opt/aniguard/venv/bin/pip install --upgrade pip

# 9. Install Python dependencies
/opt/aniguard/venv/bin/pip install \
  -r /opt/aniguard/requirements.txt

# 10. Create Streamlit systemd service
cat > /etc/systemd/system/aniguard.service <<'EOF'
[Unit]
Description=AniGuard Streamlit Application
After=network.target

[Service]
User=root
WorkingDirectory=/opt/aniguard
ExecStart=/opt/aniguard/venv/bin/streamlit run /opt/aniguard/app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 11. Enable and start application
systemctl daemon-reload
systemctl enable aniguard
systemctl start aniguard
