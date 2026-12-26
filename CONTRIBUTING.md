# Add your style

You only need a GitHub account.

1. **[Open the new style form](../../new/main?filename=styles/my-style.json&value=%7B%0A%20%20%22description%22%3A%20%22One%20short%20sentence.%22%2C%0A%20%20%22author%22%3A%20%22your-github-username%22%2C%0A%20%20%22font%22%3A%20%22Inter%22%2C%0A%20%20%22size%22%3A%2056%2C%0A%20%20%22bold%22%3A%20true%2C%0A%20%20%22color%22%3A%20%22%23FFFFFF%22%2C%0A%20%20%22outline_color%22%3A%20%22%23000000%22%2C%0A%20%20%22outline%22%3A%203%2C%0A%20%20%22shadow_color%22%3A%20%22%23000000%22%2C%0A%20%20%22shadow%22%3A%200%2C%0A%20%20%22box%22%3A%20false%2C%0A%20%20%22margin%22%3A%2060%0A%7D%0A)**. GitHub offers to fork the project: accept.
2. Rename `my-style.json` (lowercase letters, digits and dashes) and change the values.
3. Click **Commit changes**, then **Create pull request**.

A check validates the file and renders the preview. Once merged, your style appears in the gallery with your name.

| Key | Meaning |
| --- | --- |
| `description` | One sentence, 120 characters at most |
| `author` | Your GitHub username |
| `font` | A family from [Google Fonts](https://fonts.google.com), exact name |
| `size` | 20 to 150, for a 1080p video |
| `bold` | `true` or `false` |
| `color` | Text color, `#RRGGBB` |
| `outline_color`, `outline` | Outline color and thickness (0 to 30) |
| `shadow_color`, `shadow` | Shadow color and distance (0 to 20) |
| `box` | `true` draws a box behind the text: `outline_color` is its color, `outline` its padding |
| `margin` | Distance from the bottom, 0 to 300 |

Colors accept two more digits for opacity: `#00000080` is half-transparent black.

## Rules

- The style must be readable, and different from the existing ones.
- No brand, series or fansub group names.
- By contributing, you agree to publish your style under the MIT license.

## Test on your computer (optional)

```
python -m unittest
python gallery.py
```

`gallery.py` needs ffmpeg and writes the gallery to `site/`.
