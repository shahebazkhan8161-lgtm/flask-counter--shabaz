#!/bin/bash

# Navigate to application directory
cd /home/ec2-user/flask-app || exit

# Install Python and pip if not installed
yum install -y python3 python3-pip

# Install application dependencies
pip3 install -r requirements.txt
# Initialize Database
python3 init_db.py
# Set proper permissions
chown -R ec2-user:ec2-user /home/ec2-user/flask-app
chmod +x scripts/*.sh

# Create systemd service file
cat > /etc/systemd/system/flask-app.service << 'EOF'
[Unit]
Description=Flask Counter Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/flask-app
Environment="DB_HOST=database-1.cnsw2kco66nr.ap-northeast-2.rds.amazonaws.com"
Environment="DB_USER=admin"
Environment="DB_PASSWORD=yahoo223"
Environment="DB_NAME=counterdb_test"
Environment="DB_PORT=3306"
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload