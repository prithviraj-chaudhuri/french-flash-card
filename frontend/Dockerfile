FROM node:24-slim

WORKDIR /app
RUN npm install --global pnpm@10.34.10
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY . .
RUN pnpm build

EXPOSE 5173
# `vite preview` serves the build and proxies /api. It is meant for local use only.
CMD ["pnpm", "preview", "--host", "0.0.0.0", "--port", "5173"]
