FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# The built output in /app/dist is consumed by the nginx service
FROM scratch AS export
COPY --from=builder /app/dist /dist
