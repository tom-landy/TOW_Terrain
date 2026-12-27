# TOW Terrain

Printable terrain and basing for Warhammer: The Old World. See [tomb_kings](tomb_kings/README.md).

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/tom-landy/TOW_Terrain)

`render.yaml` publishes `site/` plus the STLs as a static page. To preview it:

    bash web/build.sh && python3 -m http.server -d dist

After changing the models, run `python3 web/make_data.py`. After changing
`web/viewer.js`, run `npm install && npm run bundle` in `web/`.
