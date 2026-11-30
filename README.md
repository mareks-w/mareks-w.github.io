# Mareks Woodside

Personal academic website, published at [mareks-w.github.io](https://mareks-w.github.io).

## Update the site

- Edit `content/site.json` for the bio, contact links, news, and publications. News entries can link directly to a LinkedIn post or other announcement. Set `cv` to a full URL or to the filename of a PDF in `docs/`.
- Put a new portrait in `docs/assets/` and update `photo` in `content/site.json`.
- For a new post, copy an example in `content/posts/`, rename it, update its title, topic, summary, and date, and remove the `sample` line. Write the post under the second `---`. The builder supports paragraphs, headings, lists, links, emphasis, and inline code.

Run `python3 build.py`, then open `docs/index.html` to preview. Commit both the content files and any generated changes under `docs/` and push to `main`. GitHub Pages publishes from `main` → `/docs`.

Update content files for copy changes. Edit `templates/` for markup and `docs/assets/` for styles and scripts.
