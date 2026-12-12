"""Variant generator: given a base EDL, produce N variants cheaply.

Variants are small diffs on the master so rendering is fast + cheap:
  - hook swap: replace shot 0's source_ref + caption + voiceover
  - cta swap: replace last shot's text
  - music swap: swap audio_tracks
  - aspect swap: change aspect_ratio + crop at render time (no regen)
"""

import copy
from typing import Literal

from models.edl import EditDecisionList

VariantKind = Literal["hook", "cta", "music", "aspect"]

HOOK_TEMPLATES = {
    "pain_point": "Tired of {benefit}?",
    "question": "Ever wonder why {benefit}?",
    "bold_claim": "The only {category} that actually {benefit}.",
    "social_proof": "Why {count}+ women switched to this.",
    "curiosity": "What dermatologists don't tell you about {benefit}.",
}

CTA_TEMPLATES = [
    "Shop now at {domain}",
    "Order today — free shipping",
    "Try risk-free for 30 days",
    "Tap to grab yours",
    "Limited launch price — shop now",
]

ASPECT_RATIOS = ["9:16", "1:1", "16:9", "4:5"]


def generate_hook_variants(base: EditDecisionList, n: int = 5) -> list[EditDecisionList]:
    variants: list[EditDecisionList] = []
    for i, (name, template) in enumerate(list(HOOK_TEMPLATES.items())[:n]):
        v = copy.deepcopy(base)
        v.edl_id = f"{base.edl_id}-hook-{name}"
        if v.shots:
            new_hook = template.replace("{benefit}", "dull skin").replace(
                "{category}", "serum"
            ).replace("{count}", "50,000").replace(
                "{domain}", ""
            )
            v.shots[0].caption = new_hook
            v.shots[0].voiceover = new_hook
        variants.append(v)
    return variants


def generate_cta_variants(base: EditDecisionList, domain: str = "", n: int = 5) -> list[EditDecisionList]:
    variants: list[EditDecisionList] = []
    for i, template in enumerate(CTA_TEMPLATES[:n]):
        v = copy.deepcopy(base)
        v.edl_id = f"{base.edl_id}-cta-{i}"
        if v.shots:
            new_cta = template.replace("{domain}", domain or "our site")
            v.shots[-1].caption = new_cta
            v.shots[-1].voiceover = new_cta
            if v.shots[-1].source.value == "text_only":
                v.shots[-1].source_ref = new_cta
        variants.append(v)
    return variants


def generate_aspect_variants(base: EditDecisionList) -> list[EditDecisionList]:
    variants: list[EditDecisionList] = []
    for aspect in ASPECT_RATIOS:
        if aspect == base.aspect_ratio:
            continue
        v = copy.deepcopy(base)
        v.edl_id = f"{base.edl_id}-aspect-{aspect.replace(':', 'x')}"
        v.aspect_ratio = aspect
        variants.append(v)
    return variants


def generate_full_variant_set(
    base: EditDecisionList,
    domain: str = "",
    num_hooks: int = 5,
    num_ctas: int = 5,
    include_aspects: bool = True,
) -> list[EditDecisionList]:
    """Convenience: produce a canonical set of ~15 variants."""

    out: list[EditDecisionList] = [base]
    out.extend(generate_hook_variants(base, n=num_hooks))
    out.extend(generate_cta_variants(base, domain=domain, n=num_ctas))
    if include_aspects:
        out.extend(generate_aspect_variants(base))
    return out
