# syntax=docker/dockerfile:1
# --- Compilación de React (los paquetes npm quedan en caché entre builds) ---
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --no-audit --fetch-retries=5 --fetch-retry-maxtimeout=120000
COPY . .
RUN npm run build

# --- Caddy: sirve el sitio, hace proxy a la API y gestiona HTTPS ---
FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
