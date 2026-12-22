# Dockerfile for AI Content Factory Frontend
FROM node:20-alpine AS build

WORKDIR /app

# Build-time API base URL (baked into Vite bundle)
ARG VITE_API_BASE=
ENV VITE_API_BASE=$VITE_API_BASE

# Copy package files
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci

# Copy application code
COPY . .

# Build for production
RUN npm run build

# Use nginx to serve the built frontend
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]