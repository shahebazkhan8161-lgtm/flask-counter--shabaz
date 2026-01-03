#!/bin/bash

# Start the Flask application
systemctl start flask-app
systemctl enable flask-app

# Wait for application to start
echo "Waiting for application to start..."
sleep 10

# Check if application is running
systemctl status flask-app

# Perform health check
echo "Performing health check..."
HEALTH_CHECK_URL="http://localhost:5000/health"
MAX_ATTEMPTS=30
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    echo "Health check attempt $((ATTEMPT + 1))/$MAX_ATTEMPTS..."

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $HEALTH_CHECK_URL)

    if [ "$HTTP_CODE" = "200" ]; then
        echo "Health check passed! Application is healthy."
        RESPONSE=$(curl -s $HEALTH_CHECK_URL)
        echo "Health check response: $RESPONSE"

        # Verify database connection
        if echo "$RESPONSE" | grep -q '"database":"connected"'; then
            echo "Database connection verified successfully!"
            exit 0
        else
            echo "Warning: Database connection not confirmed in health check"
            exit 1
        fi
    fi

    ATTEMPT=$((ATTEMPT + 1))
    sleep 2
done

echo "Health check failed after $MAX_ATTEMPTS attempts"
echo "Application logs:"
journalctl -u flask-app -n 50 --no-pager
exit 1