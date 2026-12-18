#!/bin/bash
docker build   --pull=false   --network=none   -f Dockerfile.offline   -t openvas-dashboard-openvas-dashboard:latest   .
