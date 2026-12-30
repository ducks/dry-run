# dry run.

Jokes, technically.

A small written comedy collection, built with Zola and published at
https://dryrun.getmoist.dev. One joke per reading page. The two initial tracks
are the author's supplied material, unchanged.

## Architecture

Zola 0.23.6 builds Markdown into static HTML. Native Zola templates handle track
ordering, navigation, optional volumes, RSS and Open Graph metadata. No running
application, database, frontend build system, external fonts or CDN. Production Pages adds GPD analytics for stats.getmoist.dev.
The local browser JavaScript handles theme preference, copying permalinks, and
random selection. Reading and previous/next navigation work without JavaScript;
“Try another” falls back to a numbered list when scripts are unavailable.

The earlier Axum prototype was replaced with Zola to fit GitHub Pages. There is
no Rust application server to deploy. Zola itself is written in Rust.

## Development

```sh
nix develop
make dev
```

Open http://127.0.0.1:3077. Alternatively install Zola **0.23.6**, Python 3.11+
and Make. The flake locks the development and build dependencies. If flakes
aren't enabled, prefix Nix commands with
`nix --extra-experimental-features 'nix-command flakes'`.

```sh
make build          # validate content and generate public/
make check          # build, editorial tests and generated-site checks
make content-check  # metadata validation only
make test           # isolated content/privacy/rendering fixtures
nix build           # static site in result/
make docker         # optional static Caddy image
```

Use the Make targets rather than bare `zola build` for publishing: the content
validator rejects future non-draft tracks, bad dates, duplicate track numbers
and broken volume references before generating public files. The dev server
rebuilds on edits; rerun `make check` before publishing. Never deploy a build
made with `zola --drafts`.

## Publishing a track

Create `content/tracks/003.md` with TOML frontmatter:

```toml
+++
weight = 3
title = "Optional title"
date = 2026-12-07
draft = true
# [extra]
# volume = "one"
+++
```

Put the author's material below the closing delimiter. No sample joke is
provided. `weight` is the stable track number and controls ordering. The file
must match it, padded to at least three digits. `003.md` creates `/tracks/003/`.
Never renumber a published track, override its slug/path or reuse its number.
Changing a title does not change its URL. Titles are optional; omit the field
rather than replacing it with filler.

Use paragraphs, fenced code blocks, links and images as normal Markdown. Use a
`console` fence for terminal output. Local images live in `static/assets/` and
use `/assets/filename.png` with meaningful alt text. Markdown is trusted,
operator-authored content, not an untrusted submission pipeline. Zola permits
raw HTML. All static assets are public, including assets referenced by drafts;
keep private material outside `static/`.

Leave `draft = true` until publication. Remove it on or after the publication
date, run `make check`, then commit and push `main`. GitHub Actions builds and
deploys automatically. Dates are date-only and validated against **UTC**.
There is no automatic timed publishing; a future track must remain a draft.

The homepage starts at the first published track. Previous/next links follow
track-number order, and `/tracks/` lists titles without repeating joke bodies.
RSS uses Zola's publication-date ordering and includes published tracks only.
“Try another” chooses from published links and avoids the current track when
there is another available. Copies use canonical individual-track URLs.

## Volumes

Volumes are optional, and can publish one track at a time. Create
`content/volumes/one.md`:

```toml
+++
title = "Volume One"
[extra]
release_date = "2026-12-24"
# cover = "/assets/volume-one.jpg"
+++
```

Assign a track with `[extra]` and `volume = "one"`. Volume IDs come from their
filenames and use lowercase letters, digits and hyphens. Volume pages show
track listings, not multiple joke bodies. Release dates are descriptive, not
publication gates; a track can publish before the full volume is complete.
Use `draft = true` in a volume's top-level frontmatter to keep its metadata
unpublished. A public track cannot reference a draft volume. Covers must be
existing local assets. Track numbers remain global across volumes.

## GitHub Pages

`.github/workflows/check.yml` installs checksum-verified Zola 0.23.6, runs
`make check`, and uploads `public/`. Pushes to `main` deploy through the Pages
Actions API; pull requests build/test without deployment. Workflow dispatch is
also available. Repository Pages settings must use GitHub Actions as the source.

The custom domain is `dryrun.getmoist.dev`; its DNS CNAME points to
`ducks.github.io`. Configure the domain in repository Pages settings before
adding DNS, then enable HTTPS after certificate issuance. The canonical URL is
`base_url` in `config.toml`. Branding and the parent link also live there.

No runtime external service or API is required. Public assets are self-hosted.

## Other self-hosting options

Serve the generated `public/` directory with any static web server. The Nix
package contains those same static files in `result/`.

For Caddy on your own host, copy the files to `/srv/dry-run` and use
`deploy/Caddyfile`. Point DNS at that host; Caddy handles HTTPS. Do not combine
this DNS configuration with GitHub Pages DNS.

The optional Docker image builds and checks the site, then serves it with Caddy
as UID 10001 on port 8080. It currently builds on `linux/amd64`; Nix supports
Linux/macOS on x86_64/aarch64.

```sh
make docker
docker run --rm --name dry-run \
  --read-only --cap-drop=ALL --security-opt=no-new-privileges \
  -p 127.0.0.1:3077:8080 dry-run:local
```

Place a TLS reverse proxy in front of the container for a public deployment.
Rebuild after content changes, or mount an already-generated `public/` directory
read-only at `/srv`.

## Validation

Python standard-library tests cover metadata errors, duplicates, immutable
permalink rules, drafts absent from all public assets, future publication,
optional titles, Markdown/code/images, and partial volumes. Generated-site
checks verify exact seed wording, one-joke reading pages, navigation, local
links, RSS and fallback routes. No Python packages or Node modules are needed.

For visual changes, review both themes at desktop and phone widths, keyboard
focus, code wrapping, theme persistence, random selection and copy-link feedback.
