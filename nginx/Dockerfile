# Build context is the repository root (see docker-compose.yml).

# ---- build the React app
FROM node:24-alpine AS build
WORKDIR /src
# Optional extra root CAs (see certs/README.md) - e.g. TLS-scanning antivirus.
COPY --from=certs . /tmp/extra-ca/
RUN cat /tmp/extra-ca/*.crt > /usr/local/share/extra-ca.pem 2>/dev/null || true
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/extra-ca.pem
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
ARG VITE_KEYCLOAK_URL=http://localhost:27402/auth
ENV VITE_KEYCLOAK_URL=${VITE_KEYCLOAK_URL}
RUN npm run build

# ---- serve it
FROM nginx:1.29-alpine
RUN rm /etc/nginx/conf.d/default.conf
COPY nginx/nginx.conf /etc/nginx/conf.d/shop.conf
COPY nginx/snippets/ /etc/nginx/snippets/
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 8080 8081
