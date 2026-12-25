# Personal website of Navid Mohammad Imran

Built with [Quarto](https://quarto.org) and published to GitHub Pages on every push to `main`.

## First-time setup

1. On GitHub, create a **public** repository named `nimran79.github.io`. Do not add a README.
2. In its **Settings > Pages**, set **Source** to **GitHub Actions**.
3. From this folder, run:

   ```bash
   git init -b main
   git add .
   git commit -m "Add website"
   git remote add origin https://github.com/nimran79/nimran79.github.io.git
   git push -u origin main
   ```

4. Follow the build in the **Actions** tab. The site appears at <https://nimran79.github.io>.

## Updating

You can edit these on github.com; the site rebuilds by itself.

| To change | Edit |
|---|---|
| Publications | Add an entry to `publications.bib`. Optional fields: `pdf`, `code`, `slides`, `video`, `arxiv`, `award` |
| News | Add a line to `news.txt` |
| CV | Replace `files/Navid_Imran_CV.pdf`, keeping the name; update `cv.qmd` |
| Photo | Replace `images/profile.jpg` with a square image |
| Any other page | The matching `.qmd` file |
| Colors and fonts | `theme.scss` |

To preview on your computer, install Quarto and Python 3, then run `quarto preview`.

## Using your own domain

1. In **Settings > Pages > Custom domain**, enter the domain and save.
2. At your registrar, add the DNS records described in
   [GitHub's custom domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site).
3. When the check passes, tick **Enforce HTTPS**.
4. Change `site-url` in `_quarto.yml` to the new address.
