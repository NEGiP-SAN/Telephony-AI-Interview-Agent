# BUILD STAGE
FROM node:22-alpine AS builder

# Set working directory
WORKDIR /app

# Copy dependency files
COPY package*.json ./

# Install exact dependencies from package-lock.json
RUN npm ci

# Copy application files
COPY . .

# Accept the API URL as a build-time argument
ARG VITE_API_URL

# Set the API URL as an environment variable for Vite during the build
ENV VITE_API_URL=$VITE_API_URL

# Build optimized production assets
RUN npm run build


# PRODUCTION STAGE
FROM nginx:alpine

# Copy production build from builder to Nginx's default document root
COPY --from=builder /app/dist /usr/share/nginx/html

# Document the Nginx HTTP port
EXPOSE 80