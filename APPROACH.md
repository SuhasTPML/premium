# Live Data + Local Serving Approach

This repo renders live Deccan Herald stories while avoiding browser CORS issues by serving through a tiny local proxy.

## Why a proxy
- Direct `fetch` to `https://www.deccanherald.com/api/...` from `http://localhost` is blocked (no `Access-Control-Allow-Origin`).
- `serve.py` serves the static files and exposes `/proxy?url=<full-url>` which forwards requests and adds permissive CORS headers.

## Files
- `index - hosted with live data.html` – UI that fetches the home collection via `/proxy?url=https://www.deccanherald.com/api/v1/collections/home`, picks the `top-news-today` collection, and hydrates the story cards.
- `serve.py` – SimpleHTTPServer + proxy handler; runs on port 8000 by default.

## Quintype API usage
- Source: Quintype-powered endpoints on `https://www.deccanherald.com/api/v1`.
- Flow: load home collection (`/collections/home`) → find a story list (`top-news-today`) → fetch that collection → map `story` items (headline, subheadline, sections, hero-image s3 key, read-time/word-count, last-published-at) into the layout.
- Images: built from `hero-image-s3-key` as `https://images.assettype.com/<key>` when a direct URL is not present.
- Links: use the story `url` if provided; otherwise fall back to `https://www.deccanherald.com/<slug>`.

## Run locally
1) From the repo root: `python serve.py`
2) Open: `http://localhost:8000/index%20-%20hosted%20with%20live%20data.html`
3) Cards should populate with live headlines/images; clicking a card opens the story.

## Deploy notes
- The HTML relies on a proxy endpoint. If you host this statically, browsers will hit CORS blocks unless you also host a proxy (e.g., keep `serve.py` running on the server or provide an equivalent edge/serverless proxy).
- To point at a different proxy base, adjust `PROXY_PREFIX` in `index - Copy.html`.

## Troubleshooting
- CORS errors: ensure you are loading the page through the proxy server (via `serve.py`) and that the proxy is reachable at the same origin as the page.
- 404 `favicon.ico`: suppressed with a data URI in the `<head>`; can be replaced with a real icon if desired.
