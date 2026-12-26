# CA Japan dashboard hub

One page for every live CA Japan Salesforce and Claude × Snowflake dashboard.

Live URL after merge: https://jakeburrows.github.io/ca-japan/hub/

The flagship Forecast Explorer is the Claude artifact linked from the catalog: https://claude.ai/artifact/GnmjczxwrRup632E8gsKhF. The previous GitHub Pages forecast at https://jakeburrows.github.io/ca-japan/ remains published at the site root.

## Add or update a link

Edit `hub/dashboards.json`. Each dashboard needs:

- `id`, `category`, `title`, `description`
- `status`: `live`, `building`, or `queued`
- `statusLabel`: the badge text
- `links`: `{ "label", "url", "primary": true }` — leave `links` empty when the page is not published yet

Categories are listed at the top of the same file. Push to `main` and GitHub Pages republishes `/hub/`.

## Local preview

From the repository root, assemble the same tree Pages will publish:

```bash
mkdir -p /tmp/ca-japan-site/hub
cp -a pipeline-dashboard/. /tmp/ca-japan-site/
cp -a hub/. /tmp/ca-japan-site/hub/
python3 -m http.server 8765 --directory /tmp/ca-japan-site
```

Then open http://localhost:8765/hub/ and confirm http://localhost:8765/ is still the forecast explorer.
