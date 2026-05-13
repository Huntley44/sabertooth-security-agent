# Multi-stage build
FROM node:18-alpine as node-build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY public ./public

FROM python:3.11-slim
WORKDIR /app

# Install Node.js in Python image
RUN apt-get update && apt-get install -y nodejs npm && rm -rf /var/lib/apt/lists/*

# Copy files
COPY . .
COPY --from=node-build /app/node_modules ./node_modules

# Install Python dependencies
RUN pip install -r python_agent/requirements.txt

# Expose ports
EXPOSE 3000 5000

# Start both services
CMD [ "sh", "-c", "node server.js & python python_agent/app.py" ]
