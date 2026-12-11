# CivicSphere NG: web app

React app (TanStack Start, Vite, Tailwind) for CivicSphere NG. It was first built in Lovable and is now
maintained in this folder. It works on any phone browser and installs as an app (PWA).

## Run on your computer

Needs Node.js 20 or later.

```
cd frontend
copy .env.example .env      # Windows (macOS or Linux: cp .env.example .env)
npm install
npm run dev
```

Open the address it prints. `VITE_API_BASE_URL` in `.env` is the backend address.

## Test

```
npm test
```

On Node.js 25 or later, switch off Node's built-in browser storage first, or tests that use
`localStorage` fail (PowerShell: `$env:NODE_OPTIONS="--no-experimental-webstorage"`; if Node rejects
it, use `--no-webstorage`). Node.js 22 needs nothing extra.

## Build and deploy

The address of the backend is fixed when you build, so set `VITE_API_BASE_URL` first.

- **Cloudflare Workers** (default build): `npm run build`, then `npx wrangler deploy --config .output/server/wrangler.json --name civicsphere-ng`. Live at https://civicsphere-ng.nexus-safesphere.workers.dev.
- **Node server** (for example an Azure virtual machine): build with the environment variable
  `NITRO_PRESET=node-server`, then run `node .output/server/index.mjs` (port 3000 by default; set `PORT` to change it).

After deploying to a new address, add that address to the backend's allowed origins (CORS).

## Logos

The logos are in `public/brand/` as WebP files. `src/assets/*.asset.json` point to them.
