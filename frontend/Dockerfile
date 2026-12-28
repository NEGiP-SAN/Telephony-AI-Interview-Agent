# DEVELOPMENT STAGE
FROM node:22-alpine

# Set working directory
WORKDIR /app

# Copy dependency files
COPY package*.json ./

# Install exact dependencies from package-lock.json
RUN npm ci

# Copy application files
COPY . .

# Document the Vite development server port
EXPOSE 5173

# Start Vite development server and allow external connections
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]