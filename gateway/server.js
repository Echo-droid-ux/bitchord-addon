/**
 * BitChord Addon Gateway — Standalone Node.js Server (v1.5.0)
 * Zero dependencies — runs on Node.js 18+ (Linux, Windows, macOS, Android Termux, Docker)
 * Directly executes the Multi-Source Lossless engine from worker.js
 */

import http from "node:http";
import worker from "./worker.js";

const PORT = parseInt(process.env.PORT || "8080", 10);
const HOST = process.env.HOST || "0.0.0.0";

const server = http.createServer(async (req, res) => {
  try {
    const fullUrl = `http://${req.headers.host || "localhost"}${req.url}`;
    
    // Read request body for non-GET/HEAD methods
    let body = null;
    if (req.method !== "GET" && req.method !== "HEAD") {
      const chunks = [];
      for await (const chunk of req) {
        chunks.push(chunk);
      }
      body = Buffer.concat(chunks);
    }

    // Convert IncomingMessage headers to Headers
    const headers = new Headers();
    for (const [key, val] of Object.entries(req.headers)) {
      if (Array.isArray(val)) {
        for (const v of val) headers.append(key, v);
      } else if (val !== undefined) {
        headers.set(key, val);
      }
    }

    const fetchRequest = new Request(fullUrl, {
      method: req.method,
      headers,
      body,
      duplex: body ? "half" : undefined,
    });

    const env = {
      ADDON_SECRET: process.env.ADDON_SECRET,
    };

    const fetchResponse = await worker.fetch(fetchRequest, env, {});

    // Write status and headers to Node response
    res.statusCode = fetchResponse.status;
    for (const [k, v] of fetchResponse.headers.entries()) {
      res.setHeader(k, v);
    }

    const arrayBuffer = await fetchResponse.arrayBuffer();
    res.end(Buffer.from(arrayBuffer));
  } catch (err) {
    console.error("[Gateway Error]", err);
    if (!res.headersSent) {
      res.statusCode = 500;
      res.setHeader("Content-Type", "application/json");
      res.end(JSON.stringify({ error: err.message || "Internal server error" }));
    }
  }
});

server.listen(PORT, HOST, () => {
  console.log(`====================================================`);
  console.log(`  BitChord Multi-Source Lossless Gateway v1.5.0     `);
  console.log(`  Listening on http://${HOST}:${PORT}               `);
  console.log(`====================================================`);
});
