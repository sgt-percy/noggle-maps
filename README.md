# Noggle Maps

A pared-down map of the whole world: search, directions and spoken turn-by-turn navigation. It is one HTML file, plus one sheet of artwork for the pirate map, with no build step, no accounts and no API keys.

## Use it

Open `index.html` in a full browser, or host it on any static web host.

Live navigation needs GPS, and browsers generally share GPS only with pages opened from an `https://` address. GitHub Pages provides one: in the repository's Settings, open Pages and deploy from the `main` branch, root folder. On a free GitHub plan the repository has to be public first.

## What it does

- Search with suggestions as you type, or tap the map to see an address
- Drive, bike and walk routes with a list of steps
- Navigation that follows you, speaks each turn and reroutes when you leave the route
- Road closures in Illinois, Wisconsin and Florida: driving routes go around them, and are checked again every five minutes on the road
- A preview that plays a route without GPS
- Light and dark themes, miles or kilometers, both taken from your device
- A pirate treasure map with sea creatures and ships on open water, and a separate pirate voice, both switched on from the skull button. Left and right are always spoken

There is no live traffic, so arrival times assume clear roads.

Closures are only as good as what each state reports. Most are planned work, so a new crash may be missing. Only full closures change the route; closed ramps near the route are mentioned. The route card says which states were checked.

## Where the data comes from

All map data is © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors.

| Part | Service |
| --- | --- |
| Map | [OpenFreeMap](https://openfreemap.org), drawn with [MapLibre GL JS](https://maplibre.org) |
| Search and addresses | [Photon](https://photon.komoot.io) by komoot |
| Routes | [OSRM](https://routing.openstreetmap.de/about.html), run by FOSSGIS |
| Routes around closures | [Valhalla](https://valhalla.openstreetmap.de), run by FOSSGIS |
| Illinois closures | Illinois Department of Transportation. Gateway traffic information courtesy of the Illinois Department of Transportation ([policy](https://travelmidwest.com/About/InfoReusePolicy)) |
| Wisconsin closures | [511 Wisconsin](https://511wi.gov) work zone feed |
| Florida closures | Florida DOT work zone feed |

These are free shared services meant for light use. The routing server allows at most one request a second, which the app keeps to, and needs its attribution and "Fix the map" link left in place. For a public launch, use your own servers or a paid provider.

## Artwork

`beasts.webp` holds the engraved sea creatures, ships and treasure chest for the pirate map. They are original drawings made by the scripts in `art/`: run `python3 art/beasts.py NAME` (needs numpy, scipy, opencv-python and Pillow) to draw one again.
