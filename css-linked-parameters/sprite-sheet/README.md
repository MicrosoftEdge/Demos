# SVG sprite sheet with CSS Linked Parameters

➡️ **[Open the demo](https://microsoftedge.github.io/Demos/css-linked-parameters/sprite-sheet/)** ⬅️

This demo uses [CSS Linked Parameters](https://drafts.csswg.org/css-link-params/)
to pass an icon index and color from an HTML page into a single SVG image.
The SVG uses the index to translate a sheet of 54 Fluent UI System Icons,
arranged in ten columns, beneath a one-icon viewport.

## Running locally

Open `index.html` directly in a browser. No server, installation, or build step
is needed. Opening `sprite.svg` shows the entire sheet; `sprite.svg#icon`
selects the single-icon viewport.

In Edge or Chrome, enable **Experimental Web Platform features** in
`edge://flags` or `chrome://flags` and restart, or launch the browser with
`--enable-blink-features=CSSLinkParametersProperty`.

In Firefox, set `layout.css.link-parameters.enabled` to `true` in `about:config`.

## Rebuilding the artwork

Run `python build-sprite.py` from this directory. Python 3.9 or later and
internet access to `raw.githubusercontent.com` are required; no third-party
Python packages are needed.

The generator pins Fluent UI System Icons to commit
`6c2c9075cf8952ef48369b2475233b6e9761efed`. Its explicit list selects 24px
filled icons, offsets their paths into 24-unit cells, and removes primary
path fills so the group's parameterized fill controls their color. It writes
`sprite.svg` and `icons.js`. There are no per-icon groups or transforms.

## Attribution

Artwork is from [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons),
MIT licensed, copyright (c) 2020 Microsoft Corporation. See [NOTICE.txt](NOTICE.txt)
for the license and modifications. The SVG also embeds that notice so it can
be distributed on its own. `icons.js` records each icon's pinned source URL.
