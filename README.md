# Card State Flash

When you review quickly, it is easy to miss whether a card is new or one you have already studied. Anki does tell you, yet only with a small underlined number at the bottom of the window. This add-on flashes the border of the window in a color as each card appears, so you know what kind of card it is without looking away from the question.

| New | Learning | Review |
| --- | --- | --- |
| ![Blue border on a new card](screenshots/new.png) | ![Red border on a learning card](screenshots/learning.png) | ![Green border on a review card](screenshots/review.png) |

The colors match the ones Anki uses for its own card counts. The flash fades in under a second and never blocks a click. It works in dark mode too:

<img src="screenshots/review_dark.png" alt="Green border on a review card in dark mode" width="400">

## Install

The add-on is on [AnkiWeb](https://ankiweb.net/shared/info/259848707).

1. In Anki, go to Tools > Add-ons > Get Add-ons.
2. Paste the code `259848707` and click OK.
3. Restart Anki.

You can also download [card_state_flash.ankiaddon](card_state_flash.ankiaddon) and install it with Tools > Add-ons > Install from file.

The add-on works in Anki for desktop. The phone apps do not support add-ons.

## Settings

Go to Tools > Add-ons > Card State Flash > Config. Changes apply from the next card.

| Setting | Default | What it does |
| --- | --- | --- |
| `new_color` | `#3b82f6` | Color for cards you have never studied |
| `learning_color` | `#ef4444` | Color for cards still in their learning steps |
| `relearning_color` | `#ef4444` | Color for review cards you forgot and are learning again |
| `review_color` | `#22c55e` | Color for cards that have graduated to review |
| `border_width` | `28` | How far the color reaches in from the edge, in pixels |
| `duration_ms` | `800` | Length of the whole flash, in milliseconds |
| `opacity` | `0.9` | Strength of the color at its peak, from 0 to 1 |

Colors can be a hex code or a name such as `orange`.

## Compatibility

Tested on Anki 26.11 on Linux. If something looks wrong on Windows, Mac or an older version, please open an issue and include your Anki version.

## Build

```
cd card_state_flash
zip -r ../card_state_flash.ankiaddon * -x "__pycache__/*" meta.json
```
