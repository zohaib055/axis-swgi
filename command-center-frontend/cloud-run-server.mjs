import { createReadStream, existsSync, statSync } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";
import { createServer } from "node:http";
import { Readable } from "node:stream";

import app from "./dist/server/server.js";

const port = Number(process.env.PORT || 8080);
const clientDir = resolve("dist/client");

const contentTypes = {
  ".css": "text/css; charset=utf-8",
  ".html": "text/html; charset=utf-8",
  ".ico": "image/x-icon",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".map": "application/json; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
  ".webp": "image/webp",
};

function assetPath(pathname) {
  const decoded = decodeURIComponent(pathname);
  const normalized = normalize(decoded).replace(/^(\.\.(\/|\\|$))+/, "");
  const candidate = join(clientDir, normalized);
  return candidate.startsWith(clientDir) ? candidate : undefined;
}

function serveAsset(req, res) {
  const url = new URL(req.url ?? "/", `http://${req.headers.host ?? "localhost"}`);
  const path = assetPath(url.pathname);
  if (!path || !existsSync(path) || !statSync(path).isFile()) {
    return false;
  }

  res.statusCode = 200;
  res.setHeader("content-type", contentTypes[extname(path)] ?? "application/octet-stream");
  res.setHeader("cache-control", url.pathname.startsWith("/assets/") ? "public, max-age=31536000, immutable" : "no-cache");
  createReadStream(path).pipe(res);
  return true;
}

function requestBody(req) {
  if (req.method === "GET" || req.method === "HEAD") {
    return undefined;
  }
  return Readable.toWeb(req);
}

async function handle(req, res) {
  if (serveAsset(req, res)) return;

  const url = new URL(req.url ?? "/", `https://${req.headers.host ?? "localhost"}`);
  const request = new Request(url, {
    method: req.method,
    headers: req.headers,
    body: requestBody(req),
    duplex: "half",
  });

  const response = await app.fetch(request, process.env, {});
  res.statusCode = response.status;
  response.headers.forEach((value, key) => res.setHeader(key, value));

  if (!response.body) {
    res.end();
    return;
  }
  Readable.fromWeb(response.body).pipe(res);
}

createServer((req, res) => {
  handle(req, res).catch((error) => {
    console.error(error);
    res.statusCode = 500;
    res.setHeader("content-type", "text/plain; charset=utf-8");
    res.end("Internal Server Error");
  });
}).listen(port, "0.0.0.0", () => {
  console.log(`SWGI frontend listening on ${port}`);
});
