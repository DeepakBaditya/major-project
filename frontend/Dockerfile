# ---------- Stage 1: Build Stage ----------
FROM node:20-alpine AS builder

# Set working directory
WORKDIR /app

# Copy package files first for better caching ✨
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy all project files
COPY . .

# Build Next.js project
RUN npm run build

# ---------- Stage 2: Production Stage ----------
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy only necessary files from builder stage
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/next.config.* ./

# Expose Next.js port
EXPOSE 3000

# Start Next.js app
CMD ["npm", "start"]