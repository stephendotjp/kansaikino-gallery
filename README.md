# Kansai Kino gallery

A walkable 3D chirashi gallery. Static `index.html` using three.js from cdnjs. No build step.

Live: https://kansaikino-gallery.vercel.app

## Flyers

The wall is filled from `flyers.json`, with photos in `img/`. The room grows to fit however many flyers there are.

To refresh from the shop (needs `gh` logged in with access to the private `kansaikino-restock` repo):

```
python build_flyers.py
git add -A && git commit -m "Refresh flyers" && git push
```

It keeps every in-stock listing with "chirashi" or "flyer" in the title.

## Run locally

Serve the folder (`python -m http.server`) and open http://localhost:8000. Opening `index.html` straight from disk will not load the photos.
