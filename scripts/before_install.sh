#!/bin/bash

# Stop and remove old application
systemctl stop flask-app || true

# Clean up old deployment
rm -rf /home/ec2-user/flask-app

# Create directory
mkdir -p /home/ec2-user/flask-app