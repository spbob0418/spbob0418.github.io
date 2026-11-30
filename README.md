# Seunghyeon Kim — Portfolio

Source for the GitHub Pages portfolio. Project descriptions live in `projects/*.md`.

Each push to `main` renders all four Markdown files and deploys the public site through `.github/workflows/pages.yml`.

## Local build

```sh
python -m pip install -r requirements.txt
python tools/build.py
python -m http.server 8000 --directory _site
```

In the repository's Settings → Pages, select **GitHub Actions** as the publishing source.
