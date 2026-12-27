# TOW Terrain

3D printable bases and terrain for Warhammer: The Old World. So far there is a
[Tomb Kings set](tomb_kings/README.md).

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/tom-landy/TOW_Terrain)

The website is in `site/` and is hosted on Render. To run it on your own computer:

    bash web/build.sh && python3 -m http.server -d dist

After changing the models, run `python3 web/make_data.py`, then bundle again. After changing
`web/viewer.js`, only bundle: `npm install && npm run bundle` in `web/`.
