# SubStyles

Subtitle styles made by the community, and a small tool to apply them to your `.ass` and `.srt` files.

**[See all the styles in the gallery](https://trikieytb-crypto.github.io/substyles/)**

![Preview of the readable style](https://trikieytb-crypto.github.io/substyles/readable.png)

## Use a style

Requires Python 3.9+, nothing else. [Download the project](../../archive/refs/heads/main.zip), then:

```
python substyles.py clean episode.ass
```

This writes `episode.clean.ass` next to the original, which is not changed. You can pass several files. Run `python substyles.py -h` to list the styles.

Install the font the tool prints at the end, otherwise your player will use another one.

The result is a standard `.ass` file, for players such as mpv, VLC and Jellyfin. Only dialogue is restyled: signs and typesetting keep their look.

For subtitles inside an `.mkv`, extract them first:

```
ffmpeg -i episode.mkv -map 0:s:0 episode.ass
```

## Add your style

One small JSON file, no coding needed, straight from your browser: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Limitations

- Dialogue is detected as the most used style, plus the styles sharing its font and size. Unusual files may be only partly restyled.
- Old `.ssa` files are not supported.

## License

MIT, styles included.
