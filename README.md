# BitChord Multi-Source Lossless Addon Gateway

> Stream bit-perfect Hi-Res Lossless FLAC (16/24-bit) audio in **[BitChord](https://github.com/kushagrasinghx/BitChord)** with comprehensive Indian & global music coverage.

---

## ⚡ What This Solves

BitChord is a modern YouTube Music client for Android with Apple Music aesthetics that natively supports lossless audio substitution through its HTTP Addon engine (`/manifest.json`, `/search`, `/stream`).

Previously, Indian songs (Bollywood, Punjabi, South Indian, Indipop) often fell back to or prioritized standard lossy AAC 320kbps streams.

This gateway implements a **Multi-Source Lossless FLAC Engine**:
1. **FLAC-First Priority**: Every song query ranks true 16-bit / 24-bit Lossless FLAC at index 0, so BitChord automatically locks into bit-perfect FLAC playback.
2. **Smart Indian Song Query Optimization**: Strips noisy YouTube metadata (`Official Video`, `Full Song`, `From "..."`, delimiters `|`, `-`, `:`) and generates multi-tier fallback variants (Title + Artist, Core Title, Movie Signature) to maximize lossless hits across Indian catalogs.
3. **Accelerated Edge Audio Proxy**: Built-in `/audio/mono_{id}.flac` byte-range streaming proxy with `audio/flac` MIME headers, enabling instant playback and seekability without ExoPlayer buffer underruns.
4. **High-Quality CD Fallback**: High-speed Akamai CDN streams (320kbps) with in-memory DES decryption serve as a secondary fallback for rare or unreleased regional tracks.
5. **Zero App Modifications**: Works out of the box with standard BitChord releases on GitHub and F-Droid. When BitChord updates, your gateway keeps working without needing app recompilation.

---

## 🚀 Quick Setup: Cloudflare Worker (1-Minute, 100% Free)

Deploying as a Cloudflare Worker gives you a global, low-latency, HTTPS-secured endpoint without managing any servers.

### Step 1: Deploy with Wrangler (CLI) or Cloudflare Dashboard

#### Option A: Using Wrangler CLI
```bash
cd gateway
npm install -g wrangler
wrangler login
wrangler deploy
```
This gives you a URL like: `https://bitchord-addon-gateway.<your-subdomain>.workers.dev`

#### Option B: Using Cloudflare Web Dashboard
1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com/) &rarr; **Workers & Pages** &rarr; **Create Worker**.
2. Click **Deploy**, then **Edit Code**.
3. Copy the entire contents of [`gateway/worker.js`](gateway/worker.js) into `worker.js`.
4. Click **Deploy**.

---

## 🐳 Self-Hosted Setup (Docker / Node.js)

### Using Docker Compose
```bash
docker compose up -d
```
The gateway will listen on `http://localhost:8080` (or `http://<your-vps-ip>:8080`).

> [!NOTE]
> BitChord requires HTTPS for addon URLs. If self-hosting, place the gateway behind a reverse proxy with SSL (such as Caddy, Nginx, or a Cloudflare Tunnel).

### Using Node.js directly
```bash
cd gateway
node server.js
```

---

## 📱 How to Configure BitChord

1. **Form your Gateway Addon URL**:
   - For Cloudflare Workers:
     ```
     https://bitchord-addon-gateway.<your-subdomain>.workers.dev/a/lossless
     ```
   - For your self-hosted HTTPS domain:
     ```
     https://your-domain.com/a/lossless
     ```
   *(Any string can be used as the token segment, e.g. `/a/lossless` or `/a/flac`)*.

2. **Add to BitChord**:
   - Open **BitChord** on your phone.
   - Go to **Settings** &rarr; **Sources** &rarr; **Add Source**.
   - Select **Addon**.
   - Paste your Gateway URL.
   - Tap **Test**. BitChord will query `/manifest.json`, probe the search endpoint, and display:
     ```
     BitChord Multi-Source Lossless Engine (Hi-Res FLAC) v1.5.0 · Ok
     ```
   - Save the source.

3. **Enjoy Bit-Perfect Lossless FLAC Playback**:
   - When you play any song in BitChord, it automatically queries the gateway for matching lossless FLAC streams.
   - Indian songs (Hindi, Punjabi, Tamil, Telugu, Malayalam, Bengali) and international tracks stream in bit-perfect FLAC with the **LOSSLESS** or **HI-RES LOSSLESS** badge!

---

## 🔧 Optional: Native BitChord Patch (For Custom Builds)

If you compile BitChord yourself from source and want to customize internal addon headers:

1. Clone BitChord:
   ```bash
   git clone https://github.com/kushagrasinghx/BitChord.git
   cd BitChord
   ```
2. Apply the patch:
   ```bash
   git apply /path/to/patches/bitchord-lossless-addon.patch
   ```
3. Build your APK:
   ```bash
   ./gradlew assembleRelease
   ```

---

## 🧪 Automated Testing

Run the included verification suite:
```bash
python test/test_gateway.py
```

This verifies:
- Local server startup and `/health` probe
- Upstream `/manifest.json` resolution
- Indian song FLAC search query prioritization (confirming `codec: flac` at position 0)
- Stream resolution returning verified bit-exact lossless FLAC
