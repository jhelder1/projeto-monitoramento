#!/bin/bash
for service in $(docker ps --format {{.Names}}); do
    echo "Checking $service..."
    docker inspect $service | grep Status
done