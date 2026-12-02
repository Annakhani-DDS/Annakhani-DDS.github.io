# annakhani-dds.github.io

Personal portfolio of Farideh (Anna) Khani, DDS, a static site served by GitHub Pages.

## Files
| File | What it is | How to edit |
|---|---|---|
| `index.html` | All page content (plain HTML, no build step) | Edit the text directly. Each section starts with a `<!-- ===== NAME ===== -->` comment |
| `assets/site.css` | All styling. The colours are tokens at the top (`:root`) | Change a token to restyle the whole site |
| `assets/site.js` | Small extras: mobile menu, current-section highlight, artwork reveal | Optional. The site works without it |
| `assets/share-card.png`, `assets/favicon.svg`, `favicon.ico`, `assets/apple-touch-icon.png` | Link preview image and icons | — |
| `tools/make_artwork.py` | Regenerates the dental-arch SVG that is pasted inside `index.html` | `python3 tools/make_artwork.py` |
| `Anna_Khani_*.pdf` | Résumé, CV and self-prepared academic summary | Replace the file and keep the same name |

## Preview locally
```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Add a project
Copy one `<article class="case">…</article>` block in the "ALL WORK SAMPLES" section and change the text.
