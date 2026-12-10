# Local-only URL schemes

➡️ **[Open the demo](https://microsoftedge.github.io/Demos/local-plus-protocol/)** ⬅️

Supporting browsers offer two ways to block websites from launching a desktop app's URL scheme while still allowing native app-to-app calls through the OS:

- **`local+` scheme prefix** (Windows and macOS): register a scheme starting with `local+` (for example, `local+myapp:`).
- **Windows `LocalOnly` registry value** (Windows): add a `LocalOnly` value to an existing protocol's Windows registry registration without renaming the scheme.

The demo page provides a tabbed walkthrough and interactive test links for both approaches, with no app installation or administrator privileges required.

## What's in the demo

- **`local+` prefix tab (`#local-plus`)**: adoption steps, Canary launch commands (`--enable-features=LocalOnlyAppProtocolPrefix`), ordinary vs. `local+` comparison links, and an example DevTools Console screenshot.
- **Windows `LocalOnly` registry tab (`#windows-registry`)**: adoption steps, Canary launch commands (`--enable-features=LocalOnlyAppProtocolWindows`), copyable non-admin `HKCU` `reg add` / `reg delete` commands, comparison links, and an interactive custom scheme tester.

## Requirements

Use a recent Microsoft Edge Canary or Chrome Canary on Windows or macOS. Both features are experimental and disabled by default:

- `LocalOnlyAppProtocolPrefix` (Windows and macOS)
- `LocalOnlyAppProtocolWindows` (Windows; works independently of `LocalOnlyAppProtocolPrefix`)

Full launch commands and copy buttons are included in the demo's browser setup sections.

## Scope

This demo shows website launch blocking in DevTools Console, not a successful app launch. Testing app-to-app calls requires registering a handler in a native app. Both mechanisms are browser restrictions, not OS access control. Apps still need to validate incoming URLs.

## Working on the demo

To change the page, edit [index.html](index.html). No build step is required.

Keep [the console screenshot](assets/protocol-console-example.png) in the `assets` directory alongside the page. The HTML, CSS, and JavaScript are self-contained; no packages or backend service are needed.

## Learn more and provide feedback

- [Initial explainer by Chris Guzak](https://github.com/ChrisGuzak/UriLaunchingSaftey)
- [Chromium issue: local+ prefix](https://issues.chromium.org/issues/539667062)
- [Chromium issue: Windows registry support](https://issues.chromium.org/issues/539654408)
