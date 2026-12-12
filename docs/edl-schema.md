# Edit Decision List (EDL) Schema

The EDL is the compiled "recipe" for one rendered video. Everything downstream — asset generation, assembly, rendering — reads from the EDL. The shot planner's job is `ParsedBrief → EDL`.

## Why it exists

- **Separation of concerns:** the LLM reasons about *what to make* (EDL). The renderer deterministically turns that into an MP4.
- **Determinism:** given the same EDL, we get the same video. No LLM calls at render time.
- **Variants are cheap:** 50 variants = 1 base EDL + 50 small diffs (hook swap, music swap, aspect-ratio swap).
- **Debuggable:** every delivered video has a persisted EDL we can replay, diff, or regenerate from.

## Top-level fields

| Field | Type | Notes |
|---|---|---|
| `edl_id` | string | UUID. Persisted in DB. |
| `campaign_name` | string | Human-readable, from ParsedBrief. |
| `duration_s` | float | Must equal `sum(shot.end_s - shot.start_s)` for the master. |
| `aspect_ratio` | string | `"9:16"`, `"1:1"`, `"16:9"` — platform-specific variants rewrite this. |
| `shots` | `Shot[]` | 1..N ordered shots. |
| `audio_tracks` | `AudioTrack[]` | 0..N music/VO/SFX layers. |
| `captions_font` | string | Default Inter, brand profile overrides. |
| `captions_color` | string | Hex. Default white. |
| `brand_colors` | `string[]` | Brand palette (used in text/background accents). |
| `logo_overlay_asset_id` | string? | If present, logo bug in corner. |

## Shot

A shot is one unit of visual content that occupies a continuous time range on the timeline.

| Field | Type | Notes |
|---|---|---|
| `shot_id` | string | Unique in EDL. Convention: `s01`, `s02`, … |
| `start_s` | float | Absolute timestamp on the master timeline. |
| `end_s` | float | Absolute timestamp. `end_s > start_s`. |
| `source` | enum | One of: `user_upload`, `ai_generated`, `stock`, `text_only`. |
| `source_ref` | string | Semantics depend on `source`. See below. |
| `caption` | string? | On-screen caption text for this shot. |
| `caption_style` | enum | `none`, `bottom_block`, `karaoke`, `pop_word`, `full_screen`. |
| `transition_in` | enum | How this shot enters. Default `cut`. |
| `voiceover` | string? | VO text spoken over this shot. ElevenLabs renders. |
| `notes` | string? | Human context, ignored by renderer. |

### `source_ref` semantics

- **`user_upload`** → asset UUID from our storage table.
- **`ai_generated`** → full generation prompt as a string. The asset router may post-fix with brand style suffixes.
- **`stock`** → semantic search query. Asset router queries Pexels/Storyblocks.
- **`text_only`** → the text to display full-screen (no video — rendered as a card).

## AudioTrack

Independent audio layer mixed into the master output.

| Field | Type | Notes |
|---|---|---|
| `kind` | string | `music` \| `vo` \| `sfx`. Multiple tracks per kind allowed. |
| `source_ref` | string | Asset UUID (music from Suno), user upload, or stock query. |
| `start_s` | float | Where this track begins on the master timeline. |
| `volume_db` | float | Relative gain. 0 = unity. Music typically `-12`, VO `0`, SFX `-6`. |

**Mixing rule:** VO tracks always duck music by 8 dB when active (handled by renderer, not EDL).

## Validation rules (enforced by renderer before accepting)

1. `shots[0].start_s == 0` — the first shot must start at zero.
2. Shot time ranges must be contiguous and non-overlapping (no gaps, no stacking).
3. `max(shot.end_s) == edl.duration_s`.
4. For every `voiceover`, estimated TTS duration (≈ `len(voiceover) / 15` seconds) must fit within `end_s - start_s`.
5. `captions_color` must be hex `#RRGGBB`.

## Example — minimal 15-sec Reel

```json
{
  "edl_id": "a1b2c3d4-...",
  "campaign_name": "Mamaearth Vitamin C Launch",
  "duration_s": 15.0,
  "aspect_ratio": "9:16",
  "captions_font": "Inter",
  "captions_color": "#FFFFFF",
  "brand_colors": ["#FFCC00", "#2B2B2B"],
  "logo_overlay_asset_id": "mamaearth-logo-v1",
  "shots": [
    {
      "shot_id": "s01",
      "start_s": 0,
      "end_s": 3,
      "source": "ai_generated",
      "source_ref": "close-up of a woman looking at her tired skin in a morning mirror, natural window light, India, 9:16",
      "caption": "Dull skin ruining your day?",
      "caption_style": "pop_word",
      "transition_in": "cut",
      "voiceover": "Dull skin, no matter what you try?"
    },
    {
      "shot_id": "s02",
      "start_s": 3,
      "end_s": 6,
      "source": "ai_generated",
      "source_ref": "golden serum dropper over a hand, warm sunrise light, overhead angle, brand yellow accents",
      "caption": "Meet Mamaearth Vitamin C.",
      "caption_style": "bottom_block",
      "transition_in": "swipe_up",
      "voiceover": "Meet our Vitamin C brightening serum."
    },
    {
      "shot_id": "s03",
      "start_s": 6,
      "end_s": 10,
      "source": "ai_generated",
      "source_ref": "montage of woman applying serum, radiant skin close-up, smiling in mirror",
      "caption": "Brighter in 7 days.",
      "caption_style": "karaoke",
      "transition_in": "fade",
      "voiceover": "Brighter, clearer skin in just 7 days."
    },
    {
      "shot_id": "s04",
      "start_s": 10,
      "end_s": 13,
      "source": "ai_generated",
      "source_ref": "bottle hero shot on marble counter with morning light, brand colors in background",
      "caption": null,
      "caption_style": "none",
      "transition_in": "cut",
      "voiceover": "Clinically tested. Dermatologist approved."
    },
    {
      "shot_id": "s05",
      "start_s": 13,
      "end_s": 15,
      "source": "text_only",
      "source_ref": "Shop now on mamaearth.in",
      "caption": "Shop now on mamaearth.in",
      "caption_style": "full_screen",
      "transition_in": "dip_to_black",
      "voiceover": "Shop now on mamaearth dot in."
    }
  ],
  "audio_tracks": [
    {
      "kind": "music",
      "source_ref": "suno://upbeat-indian-pop-warm-15s",
      "start_s": 0,
      "volume_db": -12
    }
  ]
}
```

## Versioning

The schema version is tracked in `edl.schema_version` (added when first breaking change ships). v0 implied if absent. Breaking changes require a new field and a migration script in `/scripts/migrations/`.

## What this schema does NOT cover (yet)

- 3D effects / parallax (P4)
- Multi-track video (picture-in-picture)
- Dynamic text (data-driven — "this product", "this price" etc. swapped per variant)
- Interactive end-cards

All of these are P3+ backlog items. Don't add to the schema until a concrete use case demands it.
