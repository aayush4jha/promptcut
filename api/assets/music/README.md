# Music beds (royalty-free)

The pipeline picks one `.mp3` / `.wav` / `.m4a` at random from the mood folder
matching the EDL's music track. If a mood folder is empty, it falls back to any
non-empty folder. If the whole library is empty, the render still succeeds —
just without music.

Free sources that are safe for commercial use (CC0 or equivalent):

- https://freepd.com         (CC0, download MP3 directly)
- https://pixabay.com/music  (Pixabay license — free for commercial use)
- https://www.chosic.com/free-music (CC & royalty-free)

Example: put 2-3 upbeat Indian-pop beds at `upbeat/`, 2-3 cinematic cues at
`cinematic/`, and so on. 60-90 second beds work best; FFmpeg trims and fades
them to EDL length automatically.
