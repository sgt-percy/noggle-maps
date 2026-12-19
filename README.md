# Noggle Maps

A pared-down map of the whole world: search, directions and spoken turn-by-turn navigation. It is one HTML file with no build step, no accounts and no API keys.

## Use it

Open `index.html` in a full browser, or host it on any static web host.

Live navigation needs GPS, and browsers generally share GPS only with pages opened from an `https://` address. GitHub Pages provides one: in the repository's Settings, open Pages and deploy from the `main` branch, root folder. On a free GitHub plan the repository has to be public first.

## What it does

- Search with suggestions as you type, or tap the map to see an address
- Drive, bike and walk routes with a list of steps
- Navigation that follows you, speaks each turn and reroutes when you leave the route
- A preview that plays a route without GPS
- Light and dark themes, miles or kilometers, both taken from your device

There is no live traffic, so arrival times assume clear roads.

## Where the data comes from

All map data is © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.

| Part | Service |
| --- | --- |
| Map | [OpenFreeMap](https://openfreemap.org), drawn with [MapLibre GL JS](https://maplibre.org) |
| Search and addresses | [Photon](https://photon.komoot.io) by komoot |
| Routes | [OSRM](https://routing.openstreetmap.de/about.html), run by FOSSGIS |

These are free shared services meant for light use. The routing server allows at most one request a second, which the app keeps to, and needs its attribution and "Fix the map" link left in place. For a public launch, use your own servers or a paid provider.
