FROM node:22-slim AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM node:22-slim AS runtime

ENV NODE_ENV=production
WORKDIR /app

COPY --from=build /app/dist ./dist
COPY --from=build /app/node_modules ./node_modules
COPY cloud-run-server.mjs ./cloud-run-server.mjs

EXPOSE 8080

CMD ["node", "cloud-run-server.mjs"]
