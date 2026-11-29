FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
# rewrites are resolved at build time, so point them at the compose service names
ENV AI_URL=http://ai-service:8000 AUDIT_URL=http://audit-service:8080 NEXT_TELEMETRY_DISABLED=1
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
