"""
Frasurbane MCP Server
Consumer aesthetic enhancement system for the Frasurbane visual vocabulary.
Three-layer olog architecture: deterministic taxonomy → conflict scoring → creative synthesis.

Frasurbane: late 1980s–mid 1990s advertising/retail aesthetic targeting wealthy
suburban Baby Boomers and Gen X. Coined by CARI (Consumer Aesthetics Research Institute).
Characterized by italicized serif typography, warm sepia/B&W photography,
classical and ecological motifs, heavily staged product photography.
"""

from fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
import json
import math

mcp = FastMCP("frasurbane_mcp")

# ─────────────────────────────────────────────────────────────────────────────
# LAYER 1: DETERMINISTIC TAXONOMY
# All data structures are zero-cost lookups — no LLM calls required.
# ─────────────────────────────────────────────────────────────────────────────

# 5D coordinate axes for Frasurbane visual space:
#   Axis 1 (x): Typographic Formality    0.0 = grunge/sans  → 1.0 = heavy italic serif
#   Axis 2 (y): Tonal Temperature        0.0 = cool B&W     → 1.0 = warm sepia
#   Axis 3 (z): Classical Weight         0.0 = contemporary → 1.0 = Renaissance/classical
#   Axis 4 (w): Ecological Integration   0.0 = pure product → 1.0 = nature-forward
#   Axis 5 (v): Staging Theatricality    0.0 = candid       → 1.0 = heavily staged

VISUAL_TYPES = {
    "retail_aspirational": {
        "description": "Upscale retail and lifestyle advertising. Tasteful luxury signaling for the affluent suburb. Products positioned as timeless acquisitions.",
        "coordinates": {"x": 0.85, "y": 0.75, "z": 0.60, "w": 0.30, "v": 0.90},
        "keywords": ["aspirational", "luxury", "lifestyle", "tasteful", "suburban affluence"],
        "canonical_examples": ["Williams-Sonoma catalogs 1989–1994", "Pottery Barn early years", "Crate & Barrel print ads"],
        "typography_profile": "garamond_italic_primary",
        "photography_profile": "staged_warmth",
        "motif_profile": "classical_accent"
    },
    "editorial_cultural": {
        "description": "Magazine editorial and cultural institution advertising. Intellectual authority signaling. Art museums, symphony halls, PBS-adjacent.",
        "coordinates": {"x": 0.90, "y": 0.55, "z": 0.85, "w": 0.20, "v": 0.70},
        "keywords": ["intellectual", "cultured", "institutional", "authority", "PBS aesthetic"],
        "canonical_examples": ["Smithsonian magazine ads", "New Yorker inserts ca. 1991", "Public radio pledge drive collateral"],
        "typography_profile": "times_italic_weighted",
        "photography_profile": "classical_softfocus",
        "motif_profile": "renaissance_dominant"
    },
    "health_wellness": {
        "description": "Health, wellness, and pharmaceutical advertising filtered through Frasurbane sophistication. Natural remedies, vitamins, upscale fitness.",
        "coordinates": {"x": 0.70, "y": 0.65, "z": 0.35, "w": 0.80, "v": 0.65},
        "keywords": ["natural", "wellness", "vitality", "organic", "holistic"],
        "canonical_examples": ["Celestial Seasonings packaging 1990s", "Nature's Gate print ads", "high-end gym collateral"],
        "typography_profile": "palatino_mixed",
        "photography_profile": "nature_integrated",
        "motif_profile": "ecological_dominant"
    },
    "financial_professional": {
        "description": "Financial services, insurance, and professional consulting. Stability, heritage, and trustworthiness signaled through gravitas.",
        "coordinates": {"x": 0.80, "y": 0.45, "z": 0.75, "w": 0.10, "v": 0.55},
        "keywords": ["stability", "heritage", "trust", "gravitas", "permanence"],
        "canonical_examples": ["Merrill Lynch 1990–94 campaigns", "Northwestern Mutual print", "law firm identity systems"],
        "typography_profile": "times_roman_formal",
        "photography_profile": "bw_authoritative",
        "motif_profile": "classical_architectural"
    },
    "food_beverage_gourmet": {
        "description": "Upscale food and beverage. Artisan, imported, and gourmet product positioning. The era of specialty coffee, imported olive oil, balsamic vinegar as lifestyle.",
        "coordinates": {"x": 0.75, "y": 0.80, "z": 0.50, "w": 0.55, "v": 0.85},
        "keywords": ["artisan", "imported", "gourmet", "sensory", "provenance"],
        "canonical_examples": ["Starbucks early collateral", "Dean & DeLuca catalog", "specialty food magazine ads"],
        "typography_profile": "garamond_italic_primary",
        "photography_profile": "staged_warmth",
        "motif_profile": "mediterranean_natural"
    },
    "home_furnishing": {
        "description": "Interior design, home goods, and architectural products. The Frasier apartment as aspirational template. Nesting culture of the early 1990s.",
        "coordinates": {"x": 0.80, "y": 0.70, "z": 0.65, "w": 0.40, "v": 0.80},
        "keywords": ["nesting", "warmth", "cultivated home", "craft", "heirloom"],
        "canonical_examples": ["Restoration Hardware pre-1998", "Ethan Allen early 90s", "Pottery Barn catalog photography"],
        "typography_profile": "caslon_italic",
        "photography_profile": "interior_warmth",
        "motif_profile": "classical_accent"
    }
}

TYPOGRAPHY_PROFILES = {
    "garamond_italic_primary": {
        "primary_family": "Garamond",
        "display_treatment": "italic, tracked +5–10%",
        "body_treatment": "roman, generous leading 140–160%",
        "weight_range": "Light to Regular (no bold display)",
        "underline_usage": "selective — beneath pull quotes only",
        "case_convention": "Title Case for headlines; sentence case body",
        "size_ratio": "Display 3–4× body; caption 0.7× body",
        "color_on_light": "#2C1F0E on cream/ivory ground",
        "color_on_dark": "#F5ECD7 on deep brown",
        "tension_note": "Italic display against roman body creates aspirational motion — primary Frasurbane typographic signature."
    },
    "times_italic_weighted": {
        "primary_family": "Times New Roman / Times",
        "display_treatment": "bold italic, slightly expanded tracking",
        "body_treatment": "roman, tight leading 130%",
        "weight_range": "Regular to Bold only",
        "underline_usage": "moderate — sectional dividers",
        "case_convention": "ALL CAPS sparingly for institutional authority headers",
        "size_ratio": "Display 2.5–3× body",
        "color_on_light": "#1A1A1A near-black on off-white",
        "color_on_dark": "#E8DCC8 on charcoal",
        "tension_note": "Dense authority — scholarly weight that signals institutional permanence."
    },
    "palatino_mixed": {
        "primary_family": "Palatino / Book Antiqua",
        "display_treatment": "italic, open tracking +15%",
        "body_treatment": "roman, airy leading 155%",
        "weight_range": "Light throughout — no heavy weights",
        "underline_usage": "rare — product names only",
        "case_convention": "Sentence case throughout for approachability",
        "size_ratio": "Display 2.5× body; generous white space",
        "color_on_light": "#3D2B1F warm brown on cream",
        "color_on_dark": "#EDE0C8 on sage green",
        "tension_note": "Palatino's humanist proportions bridge classical authority and natural warmth."
    },
    "times_roman_formal": {
        "primary_family": "Times New Roman",
        "display_treatment": "roman (not italic) — gravitas over movement",
        "body_treatment": "roman, compact leading 125%",
        "weight_range": "Regular to Bold; Bold used for emphasis",
        "underline_usage": "common — rule lines as structural dividers",
        "case_convention": "Small caps for subheadings",
        "size_ratio": "Conservative 2× display ratio",
        "color_on_light": "#000000 black on white — maximum authority",
        "color_on_dark": "#FFFFFF on navy or deep burgundy",
        "tension_note": "Deliberate refusal of italic signals institutional immovability."
    },
    "caslon_italic": {
        "primary_family": "Adobe Caslon / ITC Caslon",
        "display_treatment": "swash italic capitals where available",
        "body_treatment": "roman, old-style figures preferred",
        "weight_range": "Regular only — weight variation via size",
        "underline_usage": "near-absent — white space performs separation",
        "case_convention": "Title Case with deliberate Old English capitalization flourishes",
        "size_ratio": "Display 3.5× body; extreme size contrast",
        "color_on_light": "#3B2314 deep sienna on warm white",
        "color_on_dark": "#F2E4C8 on dark walnut tone",
        "tension_note": "Caslon swash italics carry historical authenticity — crafted rather than designed."
    }
}

COLOR_PALETTES = {
    "sepia_warm_primary": {
        "description": "Core Frasurbane warm palette. Dominant mode for retail and food advertising.",
        "dominant": {"name": "Parchment Cream", "hex": "#F5ECD7", "rgb": [245, 236, 215], "role": "ground/background"},
        "secondary": {"name": "Antique Sepia", "hex": "#8B6914", "rgb": [139, 105, 20], "role": "typographic accent"},
        "tertiary": {"name": "Warm Umber", "hex": "#4A3220", "rgb": [74, 50, 32], "role": "primary type"},
        "accent": {"name": "Sage Whisper", "hex": "#8A9B7C", "rgb": [138, 155, 124], "role": "ecological motif tint"},
        "highlight": {"name": "Burnished Gold", "hex": "#C49A2A", "rgb": [196, 154, 42], "role": "luxury signifier"},
        "photography_tint": "warm_sepia_overlay",
        "tension_note": "Cream-to-umber gradient creates wealth-warmth signal without ostentation."
    },
    "bw_authoritative": {
        "description": "High-contrast B&W with warm paper tone. Financial and institutional variant.",
        "dominant": {"name": "Warm White", "hex": "#F8F4EE", "rgb": [248, 244, 238], "role": "ground"},
        "secondary": {"name": "Charcoal Authority", "hex": "#1C1C1C", "rgb": [28, 28, 28], "role": "primary type and image"},
        "tertiary": {"name": "Pewter Mid", "hex": "#6B6B6B", "rgb": [107, 107, 107], "role": "secondary type"},
        "accent": {"name": "Burgundy Signal", "hex": "#6B1F1F", "rgb": [107, 31, 31], "role": "single accent — sparingly"},
        "highlight": {"name": "Antique Rule", "hex": "#B8A882", "rgb": [184, 168, 130], "role": "dividing rules and ornaments"},
        "photography_tint": "neutral_bw_slight_warm",
        "tension_note": "Near-absence of color performs trustworthiness — restraint as signifier."
    },
    "nature_integrated": {
        "description": "Ecological variant for health and wellness. Earth tones balanced with organic greens.",
        "dominant": {"name": "Flaxen Ground", "hex": "#EDE0C0", "rgb": [237, 224, 192], "role": "ground"},
        "secondary": {"name": "Forest Depth", "hex": "#2D4A2E", "rgb": [45, 74, 46], "role": "primary structural color"},
        "tertiary": {"name": "Herb Sage", "hex": "#7A9E7E", "rgb": [122, 158, 126], "role": "secondary structural"},
        "accent": {"name": "Sienna Earth", "hex": "#8B4513", "rgb": [139, 69, 19], "role": "warm grounding accent"},
        "highlight": {"name": "Chamomile", "hex": "#D4B483", "rgb": [212, 180, 131], "role": "softening warm highlight"},
        "photography_tint": "nature_dappled_warm",
        "tension_note": "Green-sienna opposition mirrors natural ecosystem tension — organic authority."
    },
    "interior_warmth": {
        "description": "Home furnishing variant. Rich material warmth; the Frasier apartment palette.",
        "dominant": {"name": "Camel Upholstery", "hex": "#C19A6B", "rgb": [193, 154, 107], "role": "warm ground reference"},
        "secondary": {"name": "Walnut Deep", "hex": "#3D1F0D", "rgb": [61, 31, 13], "role": "woodwork dark"},
        "tertiary": {"name": "Slate Blue", "hex": "#6B7FA3", "rgb": [107, 127, 163], "role": "cultivated cool accent"},
        "accent": {"name": "Ivory Linen", "hex": "#F0E8D5", "rgb": [240, 232, 213], "role": "light relief"},
        "highlight": {"name": "Brass Fitting", "hex": "#B5922A", "rgb": [181, 146, 42], "role": "metallic accent detail"},
        "photography_tint": "warm_interior_golden",
        "tension_note": "Camel-walnut-slate triangle triangulates material sophistication — textile, wood, precision."
    }
}

MOTIF_TAXONOMY = {
    "classical_accent": {
        "category": "Classical / Greco-Roman",
        "elements": [
            {"name": "Ionic column fragment", "usage": "background compositional anchor", "weight": "structural"},
            {"name": "Greek key border", "usage": "frame and rule decoration", "weight": "ornamental"},
            {"name": "Laurel wreath", "usage": "brand/product endorsement halo", "weight": "symbolic"},
            {"name": "Urn / amphora silhouette", "usage": "lifestyle prop in photography", "weight": "contextual"},
            {"name": "Corinthian capital detail", "usage": "texture fill / close-up abstract", "weight": "textural"},
            {"name": "Marble surface", "usage": "product surface / background material", "weight": "material"}
        ],
        "integration_style": "Motifs used as architectural framing — present but subordinate to product.",
        "era_accuracy": "Pan-classical; not period-specific — evokes antiquity as category."
    },
    "renaissance_dominant": {
        "category": "Renaissance / Early Modern European",
        "elements": [
            {"name": "Sfumato landscape background", "usage": "full-bleed editorial backdrop", "weight": "atmospheric"},
            {"name": "Humanist figure gesture", "usage": "human subject pose reference", "weight": "compositional"},
            {"name": "Cartouche / decorative frame", "usage": "headline container", "weight": "typographic"},
            {"name": "Trompe l'oeil ledge", "usage": "product placement surface", "weight": "spatial"},
            {"name": "Manuscript illumination border", "usage": "premium product frame", "weight": "ornamental"},
            {"name": "Armillary sphere / celestial globe", "usage": "intellectual authority prop", "weight": "symbolic"}
        ],
        "integration_style": "Renaissance motifs as full compositional environment — image IS the reference.",
        "era_accuracy": "Italian Renaissance primary (1480–1560). Northern European secondary."
    },
    "ecological_dominant": {
        "category": "Natural / Ecological",
        "elements": [
            {"name": "Botanical illustration style leaf", "usage": "product surrounding / border", "weight": "ornamental"},
            {"name": "Soft-focus meadow", "usage": "full-bleed background", "weight": "atmospheric"},
            {"name": "Water surface / ripple", "usage": "purity / freshness signifier", "weight": "symbolic"},
            {"name": "Weathered wood grain", "usage": "surface texture material", "weight": "material"},
            {"name": "Stone / river rock arrangement", "usage": "product staging platform", "weight": "spatial"},
            {"name": "Dried herb bundle", "usage": "wellness product prop", "weight": "contextual"},
            {"name": "Dappled light through canopy", "usage": "lighting quality reference", "weight": "atmospheric"}
        ],
        "integration_style": "Nature as purity credential — product 'belongs to' natural world.",
        "era_accuracy": "Idealized nature — Muir-adjacent rather than documentary."
    },
    "classical_architectural": {
        "category": "Classical Architecture / Built Environment",
        "elements": [
            {"name": "Neoclassical building facade", "usage": "institutional authority backdrop", "weight": "structural"},
            {"name": "Stone relief carving detail", "usage": "close-up texture / frame", "weight": "textural"},
            {"name": "Coffered ceiling perspective", "usage": "grand scale signifier", "weight": "spatial"},
            {"name": "Iron gate / wrought detail", "usage": "boundary / prestige threshold", "weight": "symbolic"},
            {"name": "Formal garden geometry", "usage": "ordered nature as control signifier", "weight": "compositional"},
            {"name": "Limestone / travertine surface", "usage": "ground / staging material", "weight": "material"}
        ],
        "integration_style": "Architecture performs permanence — institution has always existed, will always exist.",
        "era_accuracy": "Neoclassical American (1870–1940) primary. Ancient secondary."
    },
    "mediterranean_natural": {
        "category": "Mediterranean / Provençal",
        "elements": [
            {"name": "Terracotta tile surface", "usage": "warm ground / staging", "weight": "material"},
            {"name": "Olive branch", "usage": "product proximity / provenance", "weight": "symbolic"},
            {"name": "Vineyard landscape", "usage": "atmospheric background", "weight": "atmospheric"},
            {"name": "Rough linen cloth", "usage": "product draping / texture", "weight": "material"},
            {"name": "Ceramic vessel / crock", "usage": "artisanal prop", "weight": "contextual"},
            {"name": "Faded ochre wall plaster", "usage": "aged warmth background", "weight": "atmospheric"}
        ],
        "integration_style": "Mediterranean signals authentic Old World provenance — earned quality vs manufactured.",
        "era_accuracy": "Timeless rural Mediterranean — Provence, Tuscany, Andalusia as unified imaginary."
    }
}

PHOTOGRAPHY_PROFILES = {
    "staged_warmth": {
        "description": "Core retail photography mode. Products in carefully composed lifestyle environments.",
        "focus_treatment": "Selective soft-focus: product sharp, periphery falls 20–40% soft",
        "lighting": "Warm directional — 3200K–3600K, 45° angle, soft fill",
        "background": "Controlled interior: linen, warm wood, stone surface",
        "depth_of_field": "Shallow — approximately f/2.8–f/4 equivalent",
        "color_treatment": "Warm tint overlay +10–15% amber, slight desaturation of cool tones",
        "staging_elements": ["fresh flowers (soft focus)", "aged books as props", "linen cloth draping", "wooden implements"],
        "human_presence": "Hands only, or implied — lifestyle without portraiture intrusion",
        "prompt_vocabulary": ["warm directional lighting", "shallow depth of field", "lifestyle staging", "soft-focus periphery", "amber tint", "artisanal props"]
    },
    "classical_softfocus": {
        "description": "Editorial B&W or warm-toned with classical reference. Human figures in Renaissance-influenced compositions.",
        "focus_treatment": "Overall soft-focus with diffusion filter — Vaseline lens or equivalent",
        "lighting": "Rembrandt-style: single key, strong shadow, luminous highlight",
        "background": "Classical props or architectural reference — columns, drapery, urns",
        "depth_of_field": "Moderate — f/5.6 equivalent, background remains compositionally legible",
        "color_treatment": "Warm B&W with sepia tint, or restricted warm palette",
        "staging_elements": ["classical sculpture fragments", "heavy drapery", "leather-bound volumes", "gilded frames"],
        "human_presence": "Full figure in considered pose — aspirational, not candid",
        "prompt_vocabulary": ["Rembrandt lighting", "soft diffusion filter", "classical staging", "sepia tone", "Renaissance composition", "considered pose"]
    },
    "nature_integrated": {
        "description": "Wellness and health photography. Products embedded in natural environments.",
        "focus_treatment": "Soft overall — environmental depth prioritized over product sharpness",
        "lighting": "Dappled natural — golden hour or diffused overcast",
        "background": "Actual outdoor natural environment or highly convincing studio nature",
        "depth_of_field": "Very shallow — f/1.8–f/2.8, nature dissolves into bokeh",
        "color_treatment": "Desaturated greens, enhanced warm earth tones, slight haze",
        "staging_elements": ["rough stone surfaces", "running water nearby", "botanical specimens", "bark and moss"],
        "human_presence": "Partial — hands, bare feet, back of figure in nature",
        "prompt_vocabulary": ["golden hour dappled light", "nature bokeh", "earth tones enhanced", "botanical staging", "organic textures", "environmental depth"]
    },
    "bw_authoritative": {
        "description": "High-contrast B&W for financial and institutional. Maximum gravitas.",
        "focus_treatment": "Sharp throughout — depth communicates control and precision",
        "lighting": "Hard directional — strong contrast, minimal fill",
        "background": "Architectural or neutral — institutional settings",
        "depth_of_field": "Deep — f/8–f/11, full environment in focus",
        "color_treatment": "True B&W — no warm tint. Slight grain acceptable.",
        "staging_elements": ["architectural details", "formal objects", "paper documents", "precision instruments"],
        "human_presence": "Formal portrait — direct gaze, dark suit, controlled environment",
        "prompt_vocabulary": ["high contrast black and white", "sharp throughout", "institutional setting", "formal portrait", "architectural context", "authoritative gaze"]
    },
    "interior_warmth": {
        "description": "Home furnishing photography. The aspirational domestic interior.",
        "focus_treatment": "Medium-soft: furniture sharp, room atmosphere soft",
        "lighting": "Ambient warm — fireplace-adjacent quality, table lamp supplementation",
        "background": "Complete interior scene — the room IS the product",
        "depth_of_field": "Moderate — f/4–f/5.6, room readable but not clinical",
        "color_treatment": "Deep warm tones, enhanced wood and textile richness",
        "staging_elements": ["throw pillows", "art objects", "stacked books", "cut flowers", "throw blankets", "architectural molding"],
        "human_presence": "Absent — implied by the warmth and arrangement of objects",
        "prompt_vocabulary": ["ambient warm lighting", "fireplace quality light", "rich interior", "inviting domestic space", "cultivated arrangement", "implied inhabitation"]
    }
}

# ─────────────────────────────────────────────────────────────────────────────
# LAYER 2: CONFLICT SCORING (Structural Tension Analysis)
# Measures compositional tension between paired parameters.
# High scores = structural tension — NOT failure directives.
# ─────────────────────────────────────────────────────────────────────────────

CONFLICT_MATRIX = {
    # Typography × Photography conflicts
    ("garamond_italic_primary", "bw_authoritative"): {
        "score": 0.72,
        "type": "tonal_mismatch",
        "description": "Garamond italic warmth conflicts with B&W authority coldness. Creates productive tension — luxury vs. gravitas.",
        "resolution": "Sepia-tint the B&W to bridge the temperature gap; maintain italic at reduced weight."
    },
    ("times_roman_formal", "staged_warmth"): {
        "score": 0.65,
        "type": "register_clash",
        "description": "Times Roman formality resists the sensory warmth of staged product photography. Stiff meets indulgent.",
        "resolution": "Use Times italic variant; warm the typography color to #4A3220; reduce tracking."
    },
    ("caslon_italic", "bw_authoritative"): {
        "score": 0.80,
        "type": "era_displacement",
        "description": "Caslon's 18th-century warmth against institutional B&W creates anachronistic tension.",
        "resolution": "Isolate Caslon to headline only; use clean rule separation from photography field."
    },
    # Motif × Photography conflicts
    ("renaissance_dominant", "nature_integrated"): {
        "score": 0.68,
        "type": "world_collision",
        "description": "Renaissance built environment opposes organic nature aesthetic. Court versus wilderness.",
        "resolution": "Deploy sfumato landscape — Renaissance does contain idealized nature. Bridge via botanical illustration overlay."
    },
    ("ecological_dominant", "bw_authoritative"): {
        "score": 0.75,
        "type": "vitality_suppression",
        "description": "Ecological life-force motifs drained by B&W suppression. Desaturated nature loses purity signal.",
        "resolution": "Reserve B&W for typographic field only; allow nature photography its warm color range."
    },
    ("classical_architectural", "nature_integrated"): {
        "score": 0.45,
        "type": "controlled_contrast",
        "description": "Moderate tension. Formal garden geometry bridges architecture and nature productively.",
        "resolution": "Use formal garden or architectural botanical as mediating layer — controlled nature."
    },
    # Palette × Motif conflicts
    ("bw_authoritative", "mediterranean_natural"): {
        "score": 0.83,
        "type": "chromatic_negation",
        "description": "B&W palette destroys the terracotta-ochre warmth that defines Mediterranean authenticity.",
        "resolution": "Incompatible pairing for core Frasurbane. Switch to sepia_warm_primary or nature_integrated palette."
    },
    ("sepia_warm_primary", "classical_architectural"): {
        "score": 0.30,
        "type": "harmonic_alignment",
        "description": "Low tension — warm sepia enhances aged stone and classical material. Natural affinity.",
        "resolution": "No resolution needed. Reinforce by using burnished gold accent on architectural details."
    },
    # Visual type × Typography conflicts
    ("financial_professional", "garamond_italic_primary"): {
        "score": 0.60,
        "type": "authority_softening",
        "description": "Garamond italic's warmth softens financial authority signal. Reduces gravitas.",
        "resolution": "Reserve italic for pull quotes only; use Times Roman for primary financial copy."
    },
    ("health_wellness", "times_roman_formal"): {
        "score": 0.70,
        "type": "warmth_suppression",
        "description": "Times Roman formality suppresses the approachable vitality of wellness positioning.",
        "resolution": "Switch to Palatino mixed; increase leading; reduce weight range."
    }
}

def compute_conflict_score(param_a: str, param_b: str) -> dict:
    """Look up conflict between two taxonomy parameters. Order-independent."""
    key = (param_a, param_b)
    reverse_key = (param_b, param_a)
    entry = CONFLICT_MATRIX.get(key) or CONFLICT_MATRIX.get(reverse_key)
    if entry:
        return {
            "param_a": param_a,
            "param_b": param_b,
            "conflict_score": entry["score"],
            "conflict_type": entry["type"],
            "structural_tension": entry["description"],
            "compositional_resolution": entry["resolution"],
            "interpretation_note": "Conflict score indicates structural tension — high scores signal compositional complexity, not failure."
        }
    return {
        "param_a": param_a,
        "param_b": param_b,
        "conflict_score": 0.0,
        "conflict_type": "undocumented_pairing",
        "structural_tension": "No documented tension between these parameters.",
        "compositional_resolution": "Combine freely. Observe results empirically.",
        "interpretation_note": "No entry in conflict matrix does not guarantee harmonic alignment — only absence of documented tension."
    }

# ─────────────────────────────────────────────────────────────────────────────
# TOOLS: LAYER 1 — Deterministic Taxonomy Retrieval
# ─────────────────────────────────────────────────────────────────────────────

@mcp.tool(
    name="get_frasurbane_visual_types",
    annotations={
        "title": "Get Frasurbane Visual Types",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_visual_types(visual_type: Optional[str] = None) -> str:
    """List all Frasurbane visual subtypes with 5D coordinates and compositional profiles.

    Returns canonical visual categories within the core advertising/retail Frasurbane domain.
    Each type includes 5D coordinate mapping across: typographic formality, tonal temperature,
    classical weight, ecological integration, and staging theatricality.

    Args:
        visual_type (Optional[str]): Specific type key to retrieve detail for.
            One of: retail_aspirational, editorial_cultural, health_wellness,
            financial_professional, food_beverage_gourmet, home_furnishing.
            If None, returns all types with coordinates.

    Returns:
        str: JSON with visual type definitions, 5D coordinates, and profile references.

    Schema:
        {
            "axis_definitions": {
                "x": str,  # Typographic Formality
                "y": str,  # Tonal Temperature
                "z": str,  # Classical Weight
                "w": str,  # Ecological Integration
                "v": str   # Staging Theatricality
            },
            "visual_types": {
                [type_key]: {
                    "description": str,
                    "coordinates": {"x": float, "y": float, "z": float, "w": float, "v": float},
                    "keywords": [str],
                    "canonical_examples": [str],
                    "typography_profile": str,
                    "photography_profile": str,
                    "motif_profile": str
                }
            }
        }
    """
    axis_definitions = {
        "x": "Typographic Formality: 0.0 = grunge/sans-serif → 1.0 = heavy italic serif",
        "y": "Tonal Temperature: 0.0 = cool B&W → 1.0 = warm sepia",
        "z": "Classical Weight: 0.0 = contemporary → 1.0 = Renaissance/classical",
        "w": "Ecological Integration: 0.0 = pure product → 1.0 = nature-forward",
        "v": "Staging Theatricality: 0.0 = candid → 1.0 = heavily staged"
    }

    if visual_type:
        entry = VISUAL_TYPES.get(visual_type)
        if not entry:
            return json.dumps({
                "error": f"Unknown visual type: '{visual_type}'",
                "available_types": list(VISUAL_TYPES.keys())
            }, indent=2)
        return json.dumps({
            "axis_definitions": axis_definitions,
            "visual_types": {visual_type: entry}
        }, indent=2)

    return json.dumps({
        "axis_definitions": axis_definitions,
        "visual_types": VISUAL_TYPES
    }, indent=2)


@mcp.tool(
    name="get_frasurbane_typography",
    annotations={
        "title": "Get Frasurbane Typography System",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_typography(profile_key: Optional[str] = None) -> str:
    """Retrieve Frasurbane typography profiles: serif families, treatments, weights, and color values.

    Frasurbane typography is defined by italicized serif display fonts (Garamond, Caslon,
    Palatino, Times) with deliberate weight contrast, selective underlining, and warm
    chromatic values. Each profile maps to specific visual type contexts.

    Args:
        profile_key (Optional[str]): Specific profile to retrieve.
            One of: garamond_italic_primary, times_italic_weighted, palatino_mixed,
            times_roman_formal, caslon_italic.
            If None, returns all profiles.

    Returns:
        str: JSON with complete typography specifications including prompt vocabulary.

    Schema:
        {
            "profiles": {
                [profile_key]: {
                    "primary_family": str,
                    "display_treatment": str,
                    "body_treatment": str,
                    "weight_range": str,
                    "underline_usage": str,
                    "case_convention": str,
                    "size_ratio": str,
                    "color_on_light": str,   # hex
                    "color_on_dark": str,    # hex
                    "tension_note": str
                }
            }
        }
    """
    if profile_key:
        entry = TYPOGRAPHY_PROFILES.get(profile_key)
        if not entry:
            return json.dumps({
                "error": f"Unknown profile: '{profile_key}'",
                "available_profiles": list(TYPOGRAPHY_PROFILES.keys())
            }, indent=2)
        return json.dumps({"profiles": {profile_key: entry}}, indent=2)

    return json.dumps({"profiles": TYPOGRAPHY_PROFILES}, indent=2)


@mcp.tool(
    name="get_frasurbane_color_palette",
    annotations={
        "title": "Get Frasurbane Color Palette",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_color_palette(palette_key: Optional[str] = None) -> str:
    """Retrieve Frasurbane color palettes: sepia grades, warm neutrals, B&W ratios, and tint overlays.

    Color in Frasurbane operates through restraint — warmth rather than saturation,
    antiquity rather than freshness. Palettes map to visual type contexts and carry
    structural tension notes for compositional guidance.

    Args:
        palette_key (Optional[str]): Specific palette to retrieve.
            One of: sepia_warm_primary, bw_authoritative, nature_integrated, interior_warmth.
            If None, returns all palettes.

    Returns:
        str: JSON with full palette specifications including hex, RGB, roles, and tension notes.

    Schema:
        {
            "palettes": {
                [palette_key]: {
                    "description": str,
                    "dominant": {"name": str, "hex": str, "rgb": [int,int,int], "role": str},
                    "secondary": {...},
                    "tertiary": {...},
                    "accent": {...},
                    "highlight": {...},
                    "photography_tint": str,
                    "tension_note": str
                }
            }
        }
    """
    if palette_key:
        entry = COLOR_PALETTES.get(palette_key)
        if not entry:
            return json.dumps({
                "error": f"Unknown palette: '{palette_key}'",
                "available_palettes": list(COLOR_PALETTES.keys())
            }, indent=2)
        return json.dumps({"palettes": {palette_key: entry}}, indent=2)

    return json.dumps({"palettes": COLOR_PALETTES}, indent=2)


@mcp.tool(
    name="get_frasurbane_motif_taxonomy",
    annotations={
        "title": "Get Frasurbane Motif Taxonomy",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_motif_taxonomy(motif_key: Optional[str] = None) -> str:
    """Retrieve the Frasurbane motif library: classical, Renaissance, ecological, and architectural elements.

    Frasurbane integrates historical and natural motifs as authority and authenticity signals.
    Each motif category contains named elements with usage specifications, structural weights,
    and integration style guidance.

    Args:
        motif_key (Optional[str]): Specific motif category to retrieve.
            One of: classical_accent, renaissance_dominant, ecological_dominant,
            classical_architectural, mediterranean_natural.
            If None, returns all motif categories.

    Returns:
        str: JSON with motif elements, usage specifications, and integration guidance.

    Schema:
        {
            "motif_categories": {
                [motif_key]: {
                    "category": str,
                    "elements": [
                        {
                            "name": str,
                            "usage": str,
                            "weight": str   # structural | ornamental | symbolic | contextual | atmospheric | textural | material | spatial | compositional
                        }
                    ],
                    "integration_style": str,
                    "era_accuracy": str
                }
            }
        }
    """
    if motif_key:
        entry = MOTIF_TAXONOMY.get(motif_key)
        if not entry:
            return json.dumps({
                "error": f"Unknown motif category: '{motif_key}'",
                "available_categories": list(MOTIF_TAXONOMY.keys())
            }, indent=2)
        return json.dumps({"motif_categories": {motif_key: entry}}, indent=2)

    return json.dumps({"motif_categories": MOTIF_TAXONOMY}, indent=2)


@mcp.tool(
    name="get_frasurbane_photography_params",
    annotations={
        "title": "Get Frasurbane Photography Parameters",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_photography_params(profile_key: Optional[str] = None) -> str:
    """Retrieve Frasurbane photography profiles: focus treatment, lighting, staging, and prompt vocabulary.

    Frasurbane photography is heavily staged product photography characterized by selective
    soft-focus, warm directional lighting, and deliberate prop arrangements that signal
    aspiration. Each profile includes image-generation-ready prompt vocabulary.

    Args:
        profile_key (Optional[str]): Specific photography profile to retrieve.
            One of: staged_warmth, classical_softfocus, nature_integrated,
            bw_authoritative, interior_warmth.
            If None, returns all profiles.

    Returns:
        str: JSON with photography specifications and prompt vocabulary lists.

    Schema:
        {
            "photography_profiles": {
                [profile_key]: {
                    "description": str,
                    "focus_treatment": str,
                    "lighting": str,
                    "background": str,
                    "depth_of_field": str,
                    "color_treatment": str,
                    "staging_elements": [str],
                    "human_presence": str,
                    "prompt_vocabulary": [str]
                }
            }
        }
    """
    if profile_key:
        entry = PHOTOGRAPHY_PROFILES.get(profile_key)
        if not entry:
            return json.dumps({
                "error": f"Unknown photography profile: '{profile_key}'",
                "available_profiles": list(PHOTOGRAPHY_PROFILES.keys())
            }, indent=2)
        return json.dumps({"photography_profiles": {profile_key: entry}}, indent=2)

    return json.dumps({"photography_profiles": PHOTOGRAPHY_PROFILES}, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# TOOLS: LAYER 2 — Conflict Scoring
# ─────────────────────────────────────────────────────────────────────────────

@mcp.tool(
    name="compute_frasurbane_conflict_score",
    annotations={
        "title": "Compute Frasurbane Conflict Score",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def compute_frasurbane_conflict_score(param_a: str, param_b: str) -> str:
    """Compute structural tension score between two Frasurbane taxonomy parameters.

    Analyzes compositional conflict between paired parameters from the typography,
    photography, motif, color palette, and visual type taxonomies. Returns a conflict
    score (0.0–1.0) with tension type classification and compositional resolution guidance.

    IMPORTANT: Conflict scores indicate structural tension — not success or failure.
    High scores signal compositional complexity that image generators can resolve naturally.
    This tool informs composition; it does not prescribe outcomes.

    Args:
        param_a (str): First taxonomy parameter key (typography, motif, palette, photography, or visual type).
        param_b (str): Second taxonomy parameter key.

    Returns:
        str: JSON with conflict score, tension type, structural description, and resolution.

    Schema:
        {
            "param_a": str,
            "param_b": str,
            "conflict_score": float,         # 0.0 = harmonic → 1.0 = maximum tension
            "conflict_type": str,
            "structural_tension": str,       # Description of compositional tension
            "compositional_resolution": str, # Guidance — not a directive
            "interpretation_note": str
        }
    """
    result = compute_conflict_score(param_a, param_b)
    return json.dumps(result, indent=2)


@mcp.tool(
    name="analyze_frasurbane_composition",
    annotations={
        "title": "Analyze Full Frasurbane Composition",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def analyze_frasurbane_composition(
    visual_type: str,
    typography_profile: str,
    photography_profile: str,
    motif_category: str,
    palette_key: str
) -> str:
    """Analyze structural tension across a full Frasurbane parameter composition (five-way conflict matrix).

    Computes pairwise conflict scores across all parameter pairs in a complete composition.
    Returns aggregate tension profile with dominant conflicts, harmonic pairings, and
    overall compositional character assessment.

    Args:
        visual_type (str): Visual type key (e.g., retail_aspirational, financial_professional).
        typography_profile (str): Typography profile key (e.g., garamond_italic_primary).
        photography_profile (str): Photography profile key (e.g., staged_warmth).
        motif_category (str): Motif category key (e.g., classical_accent).
        palette_key (str): Color palette key (e.g., sepia_warm_primary).

    Returns:
        str: JSON with pairwise conflict scores, aggregate tension level, and compositional character.

    Schema:
        {
            "composition": {
                "visual_type": str,
                "typography_profile": str,
                "photography_profile": str,
                "motif_category": str,
                "palette_key": str
            },
            "pairwise_conflicts": [
                {
                    "pair": [str, str],
                    "conflict_score": float,
                    "conflict_type": str,
                    "structural_tension": str
                }
            ],
            "aggregate_tension": float,       # Mean of all pairwise scores
            "peak_tension": float,            # Highest single pair score
            "peak_pair": [str, str],
            "harmonic_pairings": [[str, str]],# Pairs scoring < 0.35
            "compositional_character": str,   # Narrative assessment
            "interpretation_note": str
        }
    """
    params = {
        "visual_type": visual_type,
        "typography_profile": typography_profile,
        "photography_profile": photography_profile,
        "motif_category": motif_category,
        "palette_key": palette_key
    }

    # Validate inputs
    errors = []
    if visual_type not in VISUAL_TYPES:
        errors.append(f"Unknown visual_type: '{visual_type}'. Options: {list(VISUAL_TYPES.keys())}")
    if typography_profile not in TYPOGRAPHY_PROFILES:
        errors.append(f"Unknown typography_profile: '{typography_profile}'. Options: {list(TYPOGRAPHY_PROFILES.keys())}")
    if photography_profile not in PHOTOGRAPHY_PROFILES:
        errors.append(f"Unknown photography_profile: '{photography_profile}'. Options: {list(PHOTOGRAPHY_PROFILES.keys())}")
    if motif_category not in MOTIF_TAXONOMY:
        errors.append(f"Unknown motif_category: '{motif_category}'. Options: {list(MOTIF_TAXONOMY.keys())}")
    if palette_key not in COLOR_PALETTES:
        errors.append(f"Unknown palette_key: '{palette_key}'. Options: {list(COLOR_PALETTES.keys())}")
    if errors:
        return json.dumps({"errors": errors}, indent=2)

    # Compute all pairwise conflicts (10 pairs from 5 params)
    param_list = list(params.items())  # [(label, key), ...]
    pairwise = []
    for i in range(len(param_list)):
        for j in range(i + 1, len(param_list)):
            label_a, key_a = param_list[i]
            label_b, key_b = param_list[j]
            conflict = compute_conflict_score(key_a, key_b)
            pairwise.append({
                "pair": [f"{label_a}:{key_a}", f"{label_b}:{key_b}"],
                "conflict_score": conflict["conflict_score"],
                "conflict_type": conflict["conflict_type"],
                "structural_tension": conflict["structural_tension"]
            })

    scores = [p["conflict_score"] for p in pairwise]
    aggregate = round(sum(scores) / len(scores), 3) if scores else 0.0
    peak = max(scores) if scores else 0.0
    peak_pair = next(p["pair"] for p in pairwise if p["conflict_score"] == peak)
    harmonic = [p["pair"] for p in pairwise if p["conflict_score"] < 0.35]

    # Compositional character narrative
    if aggregate < 0.25:
        character = "Highly coherent composition. Parameters reinforce one another — unified, resolved aesthetic signal."
    elif aggregate < 0.45:
        character = "Balanced composition with productive structural tension. Classical Frasurbane range — sophisticated without dissonance."
    elif aggregate < 0.65:
        character = "Elevated tension composition. Multiple competing registers create complexity. Rich source material for image synthesis."
    else:
        character = "High structural tension throughout. Competing aesthetic registers produce maximum compositional complexity. Visually dynamic — requires strong compositional anchor."

    return json.dumps({
        "composition": params,
        "pairwise_conflicts": pairwise,
        "aggregate_tension": aggregate,
        "peak_tension": peak,
        "peak_pair": peak_pair,
        "harmonic_pairings": harmonic,
        "compositional_character": character,
        "interpretation_note": "Tension scores describe structural relationships, not quality judgments. High tension = compositional complexity, not failure."
    }, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# TOOLS: LAYER 3 — Prompt Enhancement (Synthesis)
# ─────────────────────────────────────────────────────────────────────────────

@mcp.tool(
    name="enhance_prompt_with_frasurbane",
    annotations={
        "title": "Enhance Prompt with Frasurbane Aesthetic",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": False
    }
)
async def enhance_prompt_with_frasurbane(
    base_prompt: str,
    visual_type: str,
    typography_profile: Optional[str] = None,
    photography_profile: Optional[str] = None,
    motif_category: Optional[str] = None,
    palette_key: Optional[str] = None,
    intensity: float = 0.75
) -> str:
    """Enhance an image generation prompt with Frasurbane aesthetic parameters.

    Assembles a Frasurbane-enhanced prompt by compositing taxonomy parameters into
    explicit image-generation vocabulary. Typography, photography, motif, and palette
    parameters are auto-resolved from visual_type if not specified.

    Compositional parameters are described neutrally — geometric specifications and
    structural vocabulary — allowing the image generator to optimize naturally.

    Args:
        base_prompt (str): Source prompt describing the subject or scene to enhance.
        visual_type (str): Primary visual type context. Drives auto-resolution of unspecified parameters.
            One of: retail_aspirational, editorial_cultural, health_wellness,
            financial_professional, food_beverage_gourmet, home_furnishing.
        typography_profile (Optional[str]): Override typography profile. If None, resolved from visual_type.
        photography_profile (Optional[str]): Override photography profile. If None, resolved from visual_type.
        motif_category (Optional[str]): Override motif category. If None, resolved from visual_type.
        palette_key (Optional[str]): Override color palette. If None, resolved from visual_type.
        intensity (float): Aesthetic intensity 0.0–1.0. Controls how many parameters are included.
            0.0–0.4 = subtle Frasurbane inflection; 0.5–0.75 = standard; 0.76–1.0 = full saturation.
            Default: 0.75.

    Returns:
        str: JSON with enhanced prompt, parameter summary, conflict analysis, and component breakdown.

    Schema:
        {
            "enhanced_prompt": str,
            "base_prompt": str,
            "resolved_parameters": {
                "visual_type": str,
                "typography_profile": str,
                "photography_profile": str,
                "motif_category": str,
                "palette_key": str,
                "intensity": float
            },
            "conflict_summary": {
                "aggregate_tension": float,
                "compositional_character": str
            },
            "prompt_components": {
                "photography": [str],
                "typography_color": str,
                "palette_ground": str,
                "motif_elements": [str],
                "period_anchors": [str]
            }
        }
    """
    # Validate visual_type
    if visual_type not in VISUAL_TYPES:
        return json.dumps({
            "error": f"Unknown visual_type: '{visual_type}'",
            "available_types": list(VISUAL_TYPES.keys())
        }, indent=2)

    vt = VISUAL_TYPES[visual_type]

    # Auto-resolve unspecified parameters from visual_type defaults
    resolved_typography = typography_profile or vt["typography_profile"]
    resolved_photography = photography_profile or vt["photography_profile"]
    resolved_motif = motif_category or vt["motif_profile"]
    resolved_palette = palette_key or (
        "sepia_warm_primary" if vt["coordinates"]["y"] > 0.6 else
        "bw_authoritative" if vt["coordinates"]["y"] < 0.35 else
        "nature_integrated"
    )

    # Validate overrides
    for key, store, label in [
        (resolved_typography, TYPOGRAPHY_PROFILES, "typography_profile"),
        (resolved_photography, PHOTOGRAPHY_PROFILES, "photography_profile"),
        (resolved_motif, MOTIF_TAXONOMY, "motif_category"),
        (resolved_palette, COLOR_PALETTES, "palette_key")
    ]:
        if key not in store:
            return json.dumps({"error": f"Unknown {label}: '{key}'"}, indent=2)

    typo = TYPOGRAPHY_PROFILES[resolved_typography]
    photo = PHOTOGRAPHY_PROFILES[resolved_photography]
    motif = MOTIF_TAXONOMY[resolved_motif]
    palette = COLOR_PALETTES[resolved_palette]

    # Build prompt components based on intensity
    photo_terms = photo["prompt_vocabulary"]
    if intensity < 0.5:
        photo_terms = photo_terms[:3]
    elif intensity < 0.75:
        photo_terms = photo_terms[:5]

    # Select motif elements by structural weight
    weight_priority = ["structural", "atmospheric", "symbolic", "compositional", "material", "ornamental", "contextual", "textural", "spatial"]
    sorted_elements = sorted(
        motif["elements"],
        key=lambda e: weight_priority.index(e["weight"]) if e["weight"] in weight_priority else 99
    )
    motif_count = 2 if intensity < 0.5 else (3 if intensity < 0.75 else 4)
    selected_elements = [e["name"] for e in sorted_elements[:motif_count]]

    # Typography color term
    typo_color = f"typography in {typo['color_on_light']}"
    typo_treatment = f"{typo['primary_family']} {typo['display_treatment']}"

    # Palette ground
    palette_ground = f"{palette['dominant']['name']} ({palette['dominant']['hex']}) ground, {palette['secondary']['name']} accent"
    if intensity >= 0.75:
        palette_ground += f", {palette['highlight']['name']} ({palette['highlight']['hex']}) highlight detail"

    # Period anchors
    period_anchors = [
        "late 1980s to mid-1990s advertising aesthetic",
        "Frasurbane editorial sensibility",
        vt["keywords"][0] if vt["keywords"] else ""
    ]
    if intensity >= 0.6:
        period_anchors.append("adult contemporary luxury register")
    if intensity >= 0.75:
        period_anchors += vt["keywords"][1:3]

    # Assemble enhanced prompt
    photo_str = ", ".join(photo_terms)
    motif_str = ", ".join(selected_elements)
    anchor_str = ", ".join(a for a in period_anchors if a)

    enhanced = (
        f"{base_prompt}. "
        f"{photo_str}. "
        f"{motif_str} as compositional elements. "
        f"{palette_ground}. "
        f"{typo_color}. "
        f"{anchor_str}."
    )

    if intensity >= 0.75:
        enhanced += f" Photography: {photo['focus_treatment']}. {photo['lighting']}."

    # Quick conflict summary for top pairings
    top_conflict = compute_conflict_score(resolved_typography, resolved_photography)
    motif_photo_conflict = compute_conflict_score(resolved_motif, resolved_photography)
    palette_motif_conflict = compute_conflict_score(resolved_palette, resolved_motif)

    all_scores = [
        top_conflict["conflict_score"],
        motif_photo_conflict["conflict_score"],
        palette_motif_conflict["conflict_score"]
    ]
    aggregate = round(sum(all_scores) / len(all_scores), 3)

    if aggregate < 0.25:
        char = "Unified, resolved aesthetic signal."
    elif aggregate < 0.45:
        char = "Balanced — productive structural tension within Frasurbane range."
    elif aggregate < 0.65:
        char = "Elevated tension — competing registers enrich compositional complexity."
    else:
        char = "High structural tension — maximum compositional complexity."

    return json.dumps({
        "enhanced_prompt": enhanced,
        "base_prompt": base_prompt,
        "resolved_parameters": {
            "visual_type": visual_type,
            "typography_profile": resolved_typography,
            "photography_profile": resolved_photography,
            "motif_category": resolved_motif,
            "palette_key": resolved_palette,
            "intensity": intensity
        },
        "conflict_summary": {
            "aggregate_tension": aggregate,
            "compositional_character": char
        },
        "prompt_components": {
            "photography": photo_terms,
            "typography_color": typo_color,
            "typography_treatment": typo_treatment,
            "palette_ground": palette_ground,
            "motif_elements": selected_elements,
            "period_anchors": period_anchors
        }
    }, indent=2)


@mcp.tool(
    name="get_server_info",
    annotations={
        "title": "Get Frasurbane MCP Server Info",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_server_info() -> str:
    """Return Frasurbane MCP server metadata, capability summary, and tool index.

    Returns:
        str: JSON with server description, aesthetic overview, tool list, and architecture notes.
    """
    return json.dumps({
        "server": "frasurbane_mcp",
        "version": "2.6.0",
        "aesthetic": {
            "name": "Frasurbane",
            "coined_by": "CARI — Consumer Aesthetics Research Institute",
            "era": "Late 1980s to mid-1990s",
            "target_audience": "Affluent suburban Baby Boomers and Gen X",
            "core_domain": "Advertising, retail, editorial, interior design",
            "defining_characteristics": [
                "Italicized serif typography (Garamond, Caslon, Palatino, Times)",
                "Warm sepia and B&W photography, soft-focus and staged",
                "Classical and Renaissance motifs as authority signals",
                "Ecological and natural elements for wellness credentialing",
                "Subdued postmodern sophistication — Memphis Design lineage, restrained",
                "Adult contemporary register — grunge filtered through affluence"
            ],
            "postmodern_position": "Most subdued and sophisticated aesthetic from the Memphis Design postmodern explosion"
        },
        "architecture": {
            "layer_1": "Deterministic taxonomy — zero-cost lookups (visual types, typography, palettes, motifs, photography)",
            "layer_2": "Conflict scoring — structural tension analysis across parameter pairs (olog pattern)",
            "layer_3": "Prompt enhancement — compositional assembly with image-generation vocabulary",
            "phase_2_6": "Rhythmic presets — forced orbit integration in 5D morphospace (guaranteed periodic closure)",
            "phase_2_7": "Attractor visualization — nearest-neighbor vocabulary matching + image-gen prompt assembly"
        },
        "phase_2_6_enhancements": {
            "rhythmic_presets": True,
            "forced_orbit_integration": True,
            "preset_count": 7,
            "periods": [12, 14, 18, 20, 22, 26, 30],
            "period_strategy": {
                "12": "syncs with diatom, heraldic",
                "14": "novel gap-filler (12–15)",
                "18": "syncs with nuclear, catastrophe, diatom",
                "20": "syncs with microscopy, catastrophe, diatom",
                "22": "syncs with catastrophe, heraldic; fills gap 20–24",
                "26": "novel gap-filler (25–30)",
                "30": "universal hub — microscopy, diatom, heraldic"
            },
            "presets": {
                "warmth_ascension": {"period": 22, "arc": "aspiration → cultivation"},
                "staging_cycle": {"period": 18, "arc": "nature → nesting"},
                "authority_pulse": {"period": 14, "arc": "institutional ↔ scholarly"},
                "sepia_drift": {"period": 26, "arc": "provenance → aspiration"},
                "classical_emergence": {"period": 20, "arc": "organic → canonical"},
                "nesting_wave": {"period": 30, "arc": "nesting → aspiration"},
                "provenance_toggle": {"period": 12, "arc": "artisan ↔ institution"}
            }
        },
        "phase_2_7_enhancements": {
            "attractor_visualization": True,
            "nearest_neighbor_matching": "euclidean_5d",
            "prompt_modes": ["composite", "split_view", "sequence"],
            "visual_vocabulary_types": list(FRASURBANE_VISUAL_VOCABULARY.keys()),
            "image_gen_targets": ["ComfyUI", "Stable Diffusion", "DALL-E"]
        },
        "tier_4d_integration": {
            "domain_registry_ready": True,
            "domain_id": "frasurbane",
            "predicted_emergent_attractors": [14, 22, 26, 30],
            "novel_gap_fillers": [14, 26],
            "hub_reinforcement": 30
        },
        "tools": {
            "get_frasurbane_visual_types": "6 visual subtypes with 5D coordinates and profile references",
            "get_frasurbane_typography": "5 typography profiles with families, treatments, weights, hex colors",
            "get_frasurbane_color_palette": "4 color palettes with full hex/RGB specifications",
            "get_frasurbane_motif_taxonomy": "5 motif categories with named elements and integration guidance",
            "get_frasurbane_photography_params": "5 photography profiles with staging specs and prompt vocabulary",
            "compute_frasurbane_conflict_score": "Pairwise structural tension score between any two parameters",
            "analyze_frasurbane_composition": "Full five-parameter composition analysis with aggregate tension profile",
            "enhance_prompt_with_frasurbane": "Complete prompt enhancement from base prompt to Frasurbane-enhanced output",
            "list_frasurbane_rhythmic_presets": "[Phase 2.6] 7 rhythmic presets with period catalog and LCM notes",
            "apply_frasurbane_rhythmic_preset": "[Phase 2.6] Generate forced orbit trajectory for any preset",
            "get_frasurbane_visual_vocabulary": "[Phase 2.7] Image-gen keyword sets per visual type for prompt assembly",
            "generate_frasurbane_attractor_prompt": "[Phase 2.7] Composite/split_view/sequence prompts from attractor state",
            "get_frasurbane_domain_registry_config": "[Tier 4D] Export domain config for emergent attractor discovery",
            "get_server_info": "This tool — server metadata and capability index"
        },
        "5d_coordinate_axes": {
            "x": "Typographic Formality: 0.0 grunge/sans → 1.0 heavy italic serif",
            "y": "Tonal Temperature: 0.0 cool B&W → 1.0 warm sepia",
            "z": "Classical Weight: 0.0 contemporary → 1.0 Renaissance/classical",
            "w": "Ecological Integration: 0.0 pure product → 1.0 nature-forward",
            "v": "Staging Theatricality: 0.0 candid → 1.0 heavily staged"
        }
    }, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2.6: RHYTHMIC PRESETS — FORCED ORBIT INTEGRATION
# Layer 2 deterministic computation — zero LLM cost, guaranteed periodicity.
# All oscillation is pure math; no gradient fields, no convergence detection.
# ─────────────────────────────────────────────────────────────────────────────

FRASURBANE_PARAMETER_NAMES = ["x", "y", "z", "w", "v"]

# Canonical state coordinates derived from VISUAL_TYPES for Phase 2.6 integration.
# These are the anchor points in the 5D Frasurbane morphospace:
#   x: Typographic Formality    (0.0 grunge/sans → 1.0 heavy italic serif)
#   y: Tonal Temperature        (0.0 cool B&W   → 1.0 warm sepia)
#   z: Classical Weight         (0.0 contemporary → 1.0 Renaissance/classical)
#   w: Ecological Integration   (0.0 pure product → 1.0 nature-forward)
#   v: Staging Theatricality    (0.0 candid       → 1.0 heavily staged)
FRASURBANE_STATE_COORDINATES = {
    vt_key: {axis: VISUAL_TYPES[vt_key]["coordinates"][axis]
             for axis in FRASURBANE_PARAMETER_NAMES}
    for vt_key in VISUAL_TYPES
}

# Phase 2.6 Rhythmic Presets
# Period strategy for cross-domain LCM resonance and gap-filling:
#   Period 12 — syncs with diatom, heraldic
#   Period 14 — novel gap-filler (12–15); LCM(14,22)=154 for composite beat
#   Period 18 — syncs with nuclear, catastrophe, diatom
#   Period 20 — syncs with microscopy, catastrophe, diatom
#   Period 22 — syncs with catastrophe, heraldic; fills gap 20–24
#   Period 26 — novel gap-filler (25–30); LCM(26,14)=182 for harmonic
#   Period 30 — universal hub; syncs with microscopy, diatom, heraldic (3+ domains)
FRASURBANE_RHYTHMIC_PRESETS = {
    "warmth_ascension": {
        "name": "warmth_ascension",
        "state_a": "retail_aspirational",
        "state_b": "editorial_cultural",
        "pattern": "sinusoidal",
        "num_cycles": 3,
        "steps_per_cycle": 22,
        "period": 22,
        "description": (
            "Warm retail aspiration rising into intellectual cultural authority. "
            "Tonal temperature descends (warm sepia → near-monochrome), "
            "classical weight ascends (accent → Renaissance dominant)."
        ),
        "semantic_arc": "aspiration → cultivation",
        "lcm_note": "Period 22 syncs with catastrophe, heraldic; fills gap 20–24",
        "image_gen_arc": (
            "Opens with Pottery Barn warmth and Garamond italic staging. "
            "Transitions through sfumato atmosphere into Smithsonian editorial gravity."
        )
    },
    "staging_cycle": {
        "name": "staging_cycle",
        "state_a": "health_wellness",
        "state_b": "home_furnishing",
        "pattern": "sinusoidal",
        "num_cycles": 4,
        "steps_per_cycle": 18,
        "period": 18,
        "description": (
            "Ecological wellness staging oscillating into cultivated interior warmth. "
            "Ecological integration descends (nature-forward → product-in-interior), "
            "staging theatricality rises (dappled outdoor → controlled domestic)."
        ),
        "semantic_arc": "nature → nesting",
        "lcm_note": "Period 18 syncs with nuclear, catastrophe, diatom",
        "image_gen_arc": (
            "From golden-hour botanical staging through camel upholstery and walnut woodwork "
            "into the Frasier apartment — implied inhabitation."
        )
    },
    "authority_pulse": {
        "name": "authority_pulse",
        "state_a": "financial_professional",
        "state_b": "editorial_cultural",
        "pattern": "triangular",
        "num_cycles": 4,
        "steps_per_cycle": 14,
        "period": 14,
        "description": (
            "Institutional authority pulsing against cultural authority — "
            "B&W financial gravitas to classical editorial warmth, triangular rhythm. "
            "Tonal temperature oscillates sharply; classical weight remains elevated throughout."
        ),
        "semantic_arc": "institutional ↔ scholarly",
        "lcm_note": "Period 14 fills gap 12–15; novel gap-filler attractor candidate",
        "image_gen_arc": (
            "Rapid triangular pulse between Merrill Lynch B&W precision and "
            "Smithsonian sfumato — the authority spectrum of Frasurbane at its sharpest."
        )
    },
    "sepia_drift": {
        "name": "sepia_drift",
        "state_a": "food_beverage_gourmet",
        "state_b": "retail_aspirational",
        "pattern": "sinusoidal",
        "num_cycles": 3,
        "steps_per_cycle": 26,
        "period": 26,
        "description": (
            "Mediterranean gourmet warmth drifting slowly into aspirational retail staging. "
            "Both states hold high tonal warmth and staging theatricality; "
            "the oscillation moves ecological integration (Mediterranean provenance → "
            "suburban product) and classical weight (earthen → accent)."
        ),
        "semantic_arc": "provenance → aspiration",
        "lcm_note": "Period 26 fills gap 25–30; novel gap-filler attractor candidate",
        "image_gen_arc": (
            "Dean & DeLuca terracotta warmth slowly dissolving into Williams-Sonoma "
            "cream and burnished gold — Old World provenance arriving in the suburb."
        )
    },
    "classical_emergence": {
        "name": "classical_emergence",
        "state_a": "health_wellness",
        "state_b": "editorial_cultural",
        "pattern": "sinusoidal",
        "num_cycles": 4,
        "steps_per_cycle": 20,
        "period": 20,
        "description": (
            "Ecological wellness ascending into classical cultural authority. "
            "The largest axis displacement of any Frasurbane preset: "
            "ecological integration drops 0.80→0.20, classical weight rises 0.35→0.85, "
            "creating an institutional reclamation of nature."
        ),
        "semantic_arc": "organic → canonical",
        "lcm_note": "Period 20 syncs with microscopy, catastrophe, diatom",
        "image_gen_arc": (
            "Palatino italic softness rising through Rembrandt light, botanical illustration "
            "borders hardening into sfumato cartouche — nature classified, institutionalized."
        )
    },
    "nesting_wave": {
        "name": "nesting_wave",
        "state_a": "home_furnishing",
        "state_b": "retail_aspirational",
        "pattern": "sinusoidal",
        "num_cycles": 2,
        "steps_per_cycle": 30,
        "period": 30,
        "description": (
            "Cultivated interior warmth expanding slowly into aspirational lifestyle staging. "
            "The Frasier-to-Williams-Sonoma arc: domestic nesting culture meeting "
            "retail aspiration in long, slow, sinusoidal convergence."
        ),
        "semantic_arc": "nesting → aspiration",
        "lcm_note": "Period 30 is universal hub — syncs with microscopy, diatom, heraldic (3+ domains)",
        "image_gen_arc": (
            "Fireplace-quality ambient light slowly brightening to warm directional product lighting, "
            "Caslon swash italic giving way to Garamond italic primary — "
            "the home becoming the catalog."
        )
    },
    "provenance_toggle": {
        "name": "provenance_toggle",
        "state_a": "food_beverage_gourmet",
        "state_b": "financial_professional",
        "pattern": "square",
        "num_cycles": 5,
        "steps_per_cycle": 12,
        "period": 12,
        "description": (
            "Rapid square-wave alternation between artisan warmth and institutional authority. "
            "The largest tonal temperature swing (0.80→0.45) in a square wave: "
            "no gradual transition, just hard cut between provenance and permanence."
        ),
        "semantic_arc": "artisan ↔ institution",
        "lcm_note": "Period 12 syncs with diatom, heraldic",
        "image_gen_arc": (
            "Hard-cut alternation between Dean & DeLuca amber sepia warmth and "
            "Merrill Lynch B&W formality — the dual register Frasurbane performs "
            "for the affluent professional who appreciates both."
        )
    }
}


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2.7: ATTRACTOR VISUALIZATION VOCABULARY
# Visual vocabulary types with image-generation keywords for nearest-neighbor
# prompt assembly. Euclidean distance in 5D morphospace for type matching.
# ─────────────────────────────────────────────────────────────────────────────

FRASURBANE_VISUAL_VOCABULARY = {
    "retail_aspirational": {
        "coords": {"x": 0.85, "y": 0.75, "z": 0.60, "w": 0.30, "v": 0.90},
        "image_gen_keywords": [
            "Garamond italic serif headline typography",
            "warm sepia lifestyle staging",
            "shallow depth of field product photography",
            "parchment cream and antique sepia palette",
            "artisanal prop arrangement on warm wood surface",
            "aspirational suburban luxury aesthetic",
            "amber tint overlay on warm directional light",
            "Williams-Sonoma catalog visual register",
            "burnished gold accent detail",
            "classical motif as compositional accent"
        ],
        "period_anchors": [
            "late 1980s upscale retail advertising",
            "Pottery Barn early catalog aesthetic",
            "affluent suburban aspirational lifestyle"
        ]
    },
    "editorial_cultural": {
        "coords": {"x": 0.90, "y": 0.55, "z": 0.85, "w": 0.20, "v": 0.70},
        "image_gen_keywords": [
            "Times bold italic editorial typography authority",
            "sfumato atmospheric Renaissance backdrop",
            "Rembrandt single-key lighting strong shadow",
            "warm near-monochrome sepia-tinted palette",
            "cartouche decorative headline frame",
            "intellectual cultural institution gravitas",
            "humanist figure gesture Renaissance composition",
            "soft diffusion filter editorial photography",
            "PBS Smithsonian editorial visual register",
            "armillary sphere intellectual authority prop"
        ],
        "period_anchors": [
            "New Yorker insert 1991 cultural advertising",
            "public radio pledge drive collateral",
            "museum and symphony hall institutional aesthetic"
        ]
    },
    "health_wellness": {
        "coords": {"x": 0.70, "y": 0.65, "z": 0.35, "w": 0.80, "v": 0.65},
        "image_gen_keywords": [
            "Palatino italic open tracking light weight",
            "golden hour dappled natural light bokeh",
            "botanical illustration style border element",
            "flaxen ground warm earth tones palette",
            "herb bundle prop organic product styling",
            "nature-integrated product photography",
            "soft-focus meadow atmospheric background",
            "Celestial Seasonings warm packaging aesthetic",
            "holistic wellness organic visual register",
            "forest depth green and sienna earth accent"
        ],
        "period_anchors": [
            "natural health product advertising 1992",
            "organic wellness and vitality register",
            "ecological authenticity and purity signaling"
        ]
    },
    "financial_professional": {
        "coords": {"x": 0.80, "y": 0.45, "z": 0.75, "w": 0.10, "v": 0.55},
        "image_gen_keywords": [
            "Times Roman upright non-italic gravitas typography",
            "high contrast black and white sharp throughout",
            "neoclassical architectural facade backdrop",
            "near-black on warm white maximum authority",
            "formal institutional deep-focus composition",
            "small caps subheadings structural rule lines",
            "coffered ceiling grand scale perspective",
            "deliberate restraint institutional permanence",
            "Merrill Lynch 1992 campaign visual register",
            "limestone travertine surface staging material"
        ],
        "period_anchors": [
            "financial services advertising 1991",
            "institutional heritage and trust signaling",
            "permanence and stability visual authority"
        ]
    },
    "food_beverage_gourmet": {
        "coords": {"x": 0.75, "y": 0.80, "z": 0.50, "w": 0.55, "v": 0.85},
        "image_gen_keywords": [
            "Garamond italic provenance label warm amber",
            "terracotta tile staging surface product photography",
            "Mediterranean Old World provenance aesthetic",
            "rough linen cloth artisan texture draping",
            "deep warm sepia amber food photography",
            "imported gourmet artisan product register",
            "ceramic crock vessel Old World prop styling",
            "Dean and DeLuca specialty catalog warmth",
            "olive branch provenance motif integration",
            "faded ochre wall plaster atmospheric background"
        ],
        "period_anchors": [
            "specialty food magazine advertising 1991",
            "gourmet import artisan product positioning",
            "Provençal Tuscan imaginary Old World warmth"
        ]
    },
    "home_furnishing": {
        "coords": {"x": 0.80, "y": 0.70, "z": 0.65, "w": 0.40, "v": 0.80},
        "image_gen_keywords": [
            "Caslon swash italic headline Old English capitals",
            "camel upholstery warm interior ambient light",
            "walnut deep woodwork dark rich tones",
            "fireplace-quality golden ambient light",
            "brass fitting metallic accent detail",
            "Restoration Hardware early cultivated aesthetic",
            "nesting culture heirloom craft domestic warmth",
            "Frasier apartment aspirational interior staging",
            "throw pillow stacked books art object arrangement",
            "implied inhabitation absent human presence"
        ],
        "period_anchors": [
            "home furnishing catalog 1992 interior design",
            "cultivated domestic nesting culture aesthetic",
            "Ethan Allen Pottery Barn aspirational interior"
        ]
    }
}

# Preset attractor states for dominant attractors — representative orbit positions
# used as starting coordinates for visualization prompt generation.
# Each state represents the midpoint of the preset trajectory (alpha = 0.5).
FRASURBANE_ATTRACTOR_CATALOG = {}
for _pname, _pconf in FRASURBANE_RHYTHMIC_PRESETS.items():
    _sa = FRASURBANE_STATE_COORDINATES[_pconf["state_a"]]
    _sb = FRASURBANE_STATE_COORDINATES[_pconf["state_b"]]
    FRASURBANE_ATTRACTOR_CATALOG[_pname] = {
        "preset": _pname,
        "period": _pconf["period"],
        "semantic_arc": _pconf["semantic_arc"],
        "description": _pconf["description"],
        "image_gen_arc": _pconf["image_gen_arc"],
        "midpoint_state": {
            axis: round(0.5 * _sa[axis] + 0.5 * _sb[axis], 4)
            for axis in FRASURBANE_PARAMETER_NAMES
        },
        "state_a_coords": _sa,
        "state_b_coords": _sb,
        "lcm_note": _pconf["lcm_note"]
    }


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2.6/2.7 HELPER FUNCTIONS (Layer 2 — deterministic, zero LLM cost)
# ─────────────────────────────────────────────────────────────────────────────

def _frasurbane_oscillation(num_steps: int, num_cycles: float, pattern: str) -> list:
    """Generate oscillation values in [0.0, 1.0] for forced orbit trajectory.

    Args:
        num_steps: Total integration steps (num_cycles × steps_per_cycle).
        num_cycles: Number of complete oscillation cycles.
        pattern: One of 'sinusoidal', 'triangular', 'square'.

    Returns:
        List of float values in [0.0, 1.0] of length num_steps.
        Guaranteed periodic: alpha[i] == alpha[i + steps_per_cycle] by construction.
        Uses rational phase arithmetic for square/triangular to avoid float boundary drift.
    """
    result = []
    for i in range(num_steps):
        # Rational phase avoids 2π round-trip boundary errors for square/triangular
        phase = num_cycles * i / num_steps      # Total phase (multi-cycle)
        cycle_phase = phase % 1.0               # Position within one cycle [0.0, 1.0)

        if pattern == "sinusoidal":
            val = 0.5 * (1 + math.sin(2 * math.pi * phase))
        elif pattern == "triangular":
            val = 2.0 * cycle_phase if cycle_phase < 0.5 else 2.0 * (1.0 - cycle_phase)
        elif pattern == "square":
            val = 0.0 if cycle_phase < 0.5 else 1.0
        else:
            val = 0.5 * (1 + math.sin(2 * math.pi * phase))
        result.append(round(val, 6))
    return result


def _generate_frasurbane_trajectory(
    preset_name: str,
    num_cycles_override: int = None,
    keyframe_interval: int = 1
) -> list:
    """Generate forced orbit trajectory for a Phase 2.6 preset.

    Uses np.linspace-equivalent phase arithmetic (pure Python) — zero drift,
    guaranteed periodic closure. Each point is a 5D parameter state dict.

    Args:
        preset_name: Key from FRASURBANE_RHYTHMIC_PRESETS.
        num_cycles_override: Override preset num_cycles if provided.
        keyframe_interval: Return every Nth step (1 = all steps).

    Returns:
        List of state dicts with keys x, y, z, w, v and step metadata.
    """
    preset = FRASURBANE_RHYTHMIC_PRESETS[preset_name]
    state_a = FRASURBANE_STATE_COORDINATES[preset["state_a"]]
    state_b = FRASURBANE_STATE_COORDINATES[preset["state_b"]]

    num_cycles = num_cycles_override if num_cycles_override is not None else preset["num_cycles"]
    steps_per_cycle = preset["steps_per_cycle"]
    total_steps = num_cycles * steps_per_cycle

    alpha_values = _frasurbane_oscillation(total_steps, num_cycles, preset["pattern"])

    trajectory = []
    for i, alpha in enumerate(alpha_values):
        if i % keyframe_interval != 0:
            continue
        state = {
            axis: round((1.0 - alpha) * state_a[axis] + alpha * state_b[axis], 4)
            for axis in FRASURBANE_PARAMETER_NAMES
        }
        state["_step"] = i
        state["_alpha"] = round(alpha, 4)
        state["_cycle"] = round(i / steps_per_cycle, 3)
        trajectory.append(state)

    return trajectory


def _find_nearest_visual_type(state: dict) -> tuple:
    """Nearest-neighbor lookup in 5D Frasurbane morphospace (Euclidean).

    Args:
        state: Dict with keys x, y, z, w, v in [0.0, 1.0].

    Returns:
        Tuple of (nearest_type_key: str, distance: float).
        Distance ~0.0 confirms canonical state self-match.
    """
    min_dist = float("inf")
    nearest = None
    distances = {}
    for vt_key, coords in FRASURBANE_STATE_COORDINATES.items():
        dist = math.sqrt(sum(
            (state.get(axis, 0.5) - coords[axis]) ** 2
            for axis in FRASURBANE_PARAMETER_NAMES
        ))
        distances[vt_key] = round(dist, 4)
        if dist < min_dist:
            min_dist = dist
            nearest = vt_key
    return nearest, round(min_dist, 4), distances


def _get_visual_vocab_for_state(state: dict, strength: float = 1.0) -> dict:
    """Extract image-generation vocabulary for a 5D parameter state.

    Finds nearest visual type in morphospace and returns vocabulary weighted
    by strength (allows blending in multi-domain composite prompts).

    Args:
        state: Dict with keys x, y, z, w, v.
        strength: Contribution weight [0.0, 1.0] for multi-domain blending.

    Returns:
        Dict with nearest_type, distance, keywords, period_anchors, strength.
    """
    nearest, distance, all_distances = _find_nearest_visual_type(state)
    vocab = FRASURBANE_VISUAL_VOCABULARY[nearest]
    return {
        "nearest_type": nearest,
        "distance": distance,
        "all_distances": all_distances,
        "keywords": vocab["image_gen_keywords"],
        "period_anchors": vocab["period_anchors"],
        "strength": round(strength, 3)
    }


def _assemble_attractor_prompt(
    state_a_vocab: dict,
    state_b_vocab: dict,
    preset: dict,
    phase: float,
    mode: str = "composite"
) -> dict:
    """Assemble image-generation prompt from two vocabulary endpoints and phase.

    Args:
        state_a_vocab: Vocabulary dict for state A endpoint.
        state_b_vocab: Vocabulary dict for state B endpoint.
        preset: Preset config dict.
        phase: Phase within cycle [0.0, 1.0] (0.0 = state A, 1.0 = state B, 0.5 = midpoint).
        mode: 'composite' | 'split_view' | 'sequence'.

    Returns:
        Dict with assembled prompt(s) and component breakdown.
    """
    alpha = 0.5 * (1 + math.sin(2 * math.pi * phase))  # sinusoidal phase → alpha
    beta = 1.0 - alpha

    if mode == "composite":
        # Weighted blend: high-alpha keywords dominate at phase extremes
        a_count = max(3, round(beta * len(state_a_vocab["keywords"])))
        b_count = max(3, round(alpha * len(state_b_vocab["keywords"])))
        keywords = (
            state_a_vocab["keywords"][:a_count] +
            state_b_vocab["keywords"][:b_count]
        )
        # Remove duplicates while preserving order
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)

        anchor_a = state_a_vocab["period_anchors"][0]
        anchor_b = state_b_vocab["period_anchors"][0]
        prompt = (
            f"{', '.join(unique_keywords)}. "
            f"{anchor_a}. "
            f"Frasurbane aesthetic — late 1980s to mid-1990s affluent suburban advertising. "
            f"Semantic arc: {preset['semantic_arc']}."
        )
        return {
            "mode": "composite",
            "prompt": prompt,
            "phase": round(phase, 3),
            "alpha": round(alpha, 3),
            "dominant_type": state_b_vocab["nearest_type"] if alpha > 0.5 else state_a_vocab["nearest_type"],
            "keywords_used": unique_keywords,
            "period_anchors": [anchor_a, anchor_b]
        }

    elif mode == "split_view":
        prompt_a = (
            f"[State A — {state_a_vocab['nearest_type'].replace('_', ' ')}] "
            f"{', '.join(state_a_vocab['keywords'][:6])}. "
            f"{state_a_vocab['period_anchors'][0]}."
        )
        prompt_b = (
            f"[State B — {state_b_vocab['nearest_type'].replace('_', ' ')}] "
            f"{', '.join(state_b_vocab['keywords'][:6])}. "
            f"{state_b_vocab['period_anchors'][0]}."
        )
        return {
            "mode": "split_view",
            "prompt_a": prompt_a,
            "prompt_b": prompt_b,
            "state_a_type": state_a_vocab["nearest_type"],
            "state_b_type": state_b_vocab["nearest_type"],
            "semantic_arc": preset["semantic_arc"],
            "image_gen_arc": preset["image_gen_arc"]
        }

    elif mode == "sequence":
        # Generate 5 keyframe prompts evenly distributed across one cycle
        keyframes = []
        for kf_i, kf_phase in enumerate([0.0, 0.25, 0.5, 0.75, 1.0]):
            kf_alpha = 0.5 * (1 + math.sin(2 * math.pi * kf_phase))
            kf_beta = 1.0 - kf_alpha
            a_count = max(2, round(kf_beta * 6))
            b_count = max(2, round(kf_alpha * 6))
            kf_kw = (
                state_a_vocab["keywords"][:a_count] +
                state_b_vocab["keywords"][:b_count]
            )
            kf_prompt = (
                f"Keyframe {kf_i + 1}/5 (phase {kf_phase:.2f}): "
                f"{', '.join(kf_kw)}. "
                f"Frasurbane aesthetic, {preset['semantic_arc']}."
            )
            keyframes.append({
                "keyframe": kf_i + 1,
                "phase": kf_phase,
                "alpha": round(kf_alpha, 3),
                "dominant_type": (
                    state_b_vocab["nearest_type"] if kf_alpha > 0.5
                    else state_a_vocab["nearest_type"]
                ),
                "prompt": kf_prompt
            })
        return {
            "mode": "sequence",
            "keyframes": keyframes,
            "semantic_arc": preset["semantic_arc"],
            "period": preset["period"],
            "image_gen_arc": preset["image_gen_arc"]
        }

    else:
        return {"error": f"Unknown mode: '{mode}'. Use 'composite', 'split_view', or 'sequence'."}


# ─────────────────────────────────────────────────────────────────────────────
# TOOLS: PHASE 2.6 — Rhythmic Preset Tools
# ─────────────────────────────────────────────────────────────────────────────

@mcp.tool(
    name="list_frasurbane_rhythmic_presets",
    annotations={
        "title": "List Frasurbane Rhythmic Presets (Phase 2.6)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_frasurbane_rhythmic_presets(preset_name: Optional[str] = None) -> str:
    """List all Phase 2.6 rhythmic presets for Frasurbane aesthetic composition.

    Phase 2.6 presets define forced orbit trajectories in 5D Frasurbane morphospace
    (typographic formality, tonal temperature, classical weight, ecological integration,
    staging theatricality). Each preset oscillates between two canonical visual type
    states with a specified pattern and period.

    Periods are chosen for cross-domain LCM resonance:
    - Period 12: diatom, heraldic synchronization
    - Period 14: novel gap-filler (12–15)
    - Period 18: nuclear, catastrophe, diatom synchronization
    - Period 20: microscopy, catastrophe, diatom synchronization
    - Period 22: catastrophe, heraldic sync; fills gap 20–24
    - Period 26: novel gap-filler (25–30)
    - Period 30: universal hub (microscopy, diatom, heraldic — 3+ domains)

    Args:
        preset_name (Optional[str]): Specific preset to retrieve. One of:
            warmth_ascension, staging_cycle, authority_pulse, sepia_drift,
            classical_emergence, nesting_wave, provenance_toggle.
            If None, returns all presets with summary.

    Returns:
        str: JSON with preset configurations, period metadata, and semantic arcs.

    Schema:
        {
            "phase_2_6_implementation": str,
            "period_strategy": {str: str},
            "presets": {
                [preset_name]: {
                    "period": int,
                    "pattern": str,
                    "state_a": str,
                    "state_b": str,
                    "semantic_arc": str,
                    "description": str,
                    "lcm_note": str,
                    "image_gen_arc": str,
                    "total_steps": int
                }
            }
        }
    """
    period_strategy = {
        "12": "syncs with diatom, heraldic",
        "14": "novel gap-filler between 12 and 15",
        "18": "syncs with nuclear, catastrophe, diatom",
        "20": "syncs with microscopy, catastrophe, diatom",
        "22": "syncs with catastrophe, heraldic; fills gap 20–24",
        "26": "novel gap-filler between 25 and 30",
        "30": "universal hub — syncs with microscopy, diatom, heraldic (3+ domains)"
    }

    if preset_name:
        preset = FRASURBANE_RHYTHMIC_PRESETS.get(preset_name)
        if not preset:
            return json.dumps({
                "error": f"Unknown preset: '{preset_name}'",
                "available_presets": list(FRASURBANE_RHYTHMIC_PRESETS.keys())
            }, indent=2)
        return json.dumps({
            "phase_2_6_implementation": "forced_orbit_sinusoidal_interpolation",
            "period_strategy": period_strategy,
            "preset": {
                preset_name: {
                    **{k: v for k, v in preset.items() if k != "name"},
                    "total_steps": preset["num_cycles"] * preset["steps_per_cycle"],
                    "state_a_coords": FRASURBANE_STATE_COORDINATES[preset["state_a"]],
                    "state_b_coords": FRASURBANE_STATE_COORDINATES[preset["state_b"]]
                }
            }
        }, indent=2)

    presets_summary = {}
    for pname, pconf in FRASURBANE_RHYTHMIC_PRESETS.items():
        presets_summary[pname] = {
            "period": pconf["period"],
            "pattern": pconf["pattern"],
            "state_a": pconf["state_a"],
            "state_b": pconf["state_b"],
            "semantic_arc": pconf["semantic_arc"],
            "description": pconf["description"],
            "lcm_note": pconf["lcm_note"],
            "image_gen_arc": pconf["image_gen_arc"],
            "total_steps": pconf["num_cycles"] * pconf["steps_per_cycle"]
        }

    return json.dumps({
        "phase_2_6_implementation": "forced_orbit_sinusoidal_interpolation",
        "period_strategy": period_strategy,
        "parameter_axes": {
            "x": "Typographic Formality: 0.0 grunge/sans → 1.0 heavy italic serif",
            "y": "Tonal Temperature: 0.0 cool B&W → 1.0 warm sepia",
            "z": "Classical Weight: 0.0 contemporary → 1.0 Renaissance/classical",
            "w": "Ecological Integration: 0.0 pure product → 1.0 nature-forward",
            "v": "Staging Theatricality: 0.0 candid → 1.0 heavily staged"
        },
        "presets": presets_summary
    }, indent=2)


@mcp.tool(
    name="apply_frasurbane_rhythmic_preset",
    annotations={
        "title": "Apply Frasurbane Rhythmic Preset (Phase 2.6)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def apply_frasurbane_rhythmic_preset(
    preset_name: str,
    num_cycles: Optional[int] = None,
    keyframe_interval: int = 1,
    include_full_trajectory: bool = False
) -> str:
    """Generate a forced orbit trajectory for a Phase 2.6 Frasurbane rhythmic preset.

    Applies forced orbit integration — guaranteed periodic closure with zero drift.
    Each trajectory step is a 5D parameter state (x, y, z, w, v) interpolated
    between the preset's two canonical visual type anchors.

    This is Layer 2 deterministic computation — no LLM calls, no convergence
    detection. Periodicity is guaranteed by construction: phase advances uniformly
    at 2π·N/total_steps per step, ensuring exact return to origin after N cycles.

    Args:
        preset_name (str): Preset to apply. One of:
            warmth_ascension, staging_cycle, authority_pulse, sepia_drift,
            classical_emergence, nesting_wave, provenance_toggle.
        num_cycles (Optional[int]): Override default cycle count. Default uses preset value.
        keyframe_interval (int): Return every Nth step for trajectory (default 1 = all steps).
            Use 4 or 6 for summary keyframes only.
        include_full_trajectory (bool): Include full trajectory array in response.
            Default False — returns summary + first/mid/last keyframes only.

    Returns:
        str: JSON with trajectory summary, keyframe states, and nearest visual types.

    Schema:
        {
            "preset": str,
            "period": int,
            "total_steps": int,
            "semantic_arc": str,
            "keyframes": [
                {
                    "step": int,
                    "cycle": float,
                    "alpha": float,
                    "state": {"x": float, "y": float, "z": float, "w": float, "v": float},
                    "nearest_visual_type": str,
                    "distance_to_type": float
                }
            ],
            "trajectory": [...]   # Only if include_full_trajectory=True
        }
    """
    preset = FRASURBANE_RHYTHMIC_PRESETS.get(preset_name)
    if not preset:
        return json.dumps({
            "error": f"Unknown preset: '{preset_name}'",
            "available_presets": list(FRASURBANE_RHYTHMIC_PRESETS.keys())
        }, indent=2)

    cycles = num_cycles if num_cycles is not None else preset["num_cycles"]
    trajectory = _generate_frasurbane_trajectory(
        preset_name,
        num_cycles_override=cycles,
        keyframe_interval=keyframe_interval
    )

    # Annotate each keyframe with nearest visual type
    annotated = []
    for step_state in trajectory:
        coords = {axis: step_state[axis] for axis in FRASURBANE_PARAMETER_NAMES}
        nearest, dist, _ = _find_nearest_visual_type(coords)
        annotated.append({
            "step": step_state["_step"],
            "cycle": step_state["_cycle"],
            "alpha": step_state["_alpha"],
            "state": coords,
            "nearest_visual_type": nearest,
            "distance_to_type": dist
        })

    # Summary keyframes: first, quarter, mid, three-quarter, last
    total = len(annotated)
    summary_indices = sorted({0, total // 4, total // 2, 3 * total // 4, total - 1})
    summary_keyframes = [annotated[i] for i in summary_indices if i < total]

    result = {
        "preset": preset_name,
        "period": preset["period"],
        "pattern": preset["pattern"],
        "total_steps": cycles * preset["steps_per_cycle"],
        "num_cycles": cycles,
        "semantic_arc": preset["semantic_arc"],
        "image_gen_arc": preset["image_gen_arc"],
        "lcm_note": preset["lcm_note"],
        "state_a": preset["state_a"],
        "state_b": preset["state_b"],
        "summary_keyframes": summary_keyframes,
    }

    if include_full_trajectory:
        result["full_trajectory"] = annotated

    return json.dumps(result, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# TOOLS: PHASE 2.7 — Attractor Visualization Prompt Generation
# ─────────────────────────────────────────────────────────────────────────────

@mcp.tool(
    name="get_frasurbane_visual_vocabulary",
    annotations={
        "title": "Get Frasurbane Visual Vocabulary (Phase 2.7)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_visual_vocabulary(visual_type: Optional[str] = None) -> str:
    """Retrieve Phase 2.7 image-generation vocabulary for Frasurbane visual types.

    Returns extended image-generation-ready keywords and period anchors for
    each visual type. Used for nearest-neighbor prompt assembly in attractor
    visualization. Keywords are specific to ComfyUI, Stable Diffusion, and DALL-E.

    Args:
        visual_type (Optional[str]): Specific type to retrieve. One of:
            retail_aspirational, editorial_cultural, health_wellness,
            financial_professional, food_beverage_gourmet, home_furnishing.
            If None, returns all types with coordinates and full keyword sets.

    Returns:
        str: JSON with 5D coordinates, image-gen keywords, and period anchors.

    Schema:
        {
            "phase_2_7_vocabulary": str,
            "vocabulary": {
                [type_key]: {
                    "coords": {"x": float, "y": float, "z": float, "w": float, "v": float},
                    "image_gen_keywords": [str],
                    "period_anchors": [str]
                }
            }
        }
    """
    if visual_type:
        entry = FRASURBANE_VISUAL_VOCABULARY.get(visual_type)
        if not entry:
            return json.dumps({
                "error": f"Unknown visual type: '{visual_type}'",
                "available_types": list(FRASURBANE_VISUAL_VOCABULARY.keys())
            }, indent=2)
        return json.dumps({
            "phase_2_7_vocabulary": "image_generation_ready_keyword_sets",
            "vocabulary": {visual_type: entry}
        }, indent=2)

    return json.dumps({
        "phase_2_7_vocabulary": "image_generation_ready_keyword_sets",
        "parameter_axes": {
            "x": "Typographic Formality: 0.0 grunge/sans → 1.0 heavy italic serif",
            "y": "Tonal Temperature: 0.0 cool B&W → 1.0 warm sepia",
            "z": "Classical Weight: 0.0 contemporary → 1.0 Renaissance/classical",
            "w": "Ecological Integration: 0.0 pure product → 1.0 nature-forward",
            "v": "Staging Theatricality: 0.0 candid → 1.0 heavily staged"
        },
        "vocabulary": FRASURBANE_VISUAL_VOCABULARY
    }, indent=2)


@mcp.tool(
    name="generate_frasurbane_attractor_prompt",
    annotations={
        "title": "Generate Frasurbane Attractor Visualization Prompt (Phase 2.7)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def generate_frasurbane_attractor_prompt(
    preset_name: str,
    mode: str = "composite",
    phase: float = 0.5,
    base_prompt: Optional[str] = None
) -> str:
    """Generate image-generation prompt from a Frasurbane Phase 2.6 attractor trajectory.

    Translates a position on a rhythmic preset trajectory into image-generation-ready
    visual prompts. Uses nearest-neighbor matching in 5D Frasurbane morphospace to
    find the closest canonical visual type and assembles keywords accordingly.

    Three prompt modes:
    - composite: Single blended prompt weighted by phase position along the trajectory.
      Keyword count from each endpoint scales with proximity (alpha/beta weights).
    - split_view: Two parallel prompts showing the A and B state endpoints separately.
      Useful for diptych composition or before/after staging.
    - sequence: Five evenly-spaced keyframe prompts across one full cycle.
      Useful for animation keyframing or storyboard generation.

    Args:
        preset_name (str): Phase 2.6 preset to generate prompt from. One of:
            warmth_ascension, staging_cycle, authority_pulse, sepia_drift,
            classical_emergence, nesting_wave, provenance_toggle.
        mode (str): Prompt assembly mode — 'composite', 'split_view', or 'sequence'.
            Default: 'composite'.
        phase (float): Position in the oscillation cycle [0.0, 1.0].
            0.0 = state A endpoint, 0.5 = midpoint, 1.0 = state B endpoint.
            For sinusoidal presets, midpoint is the blended state.
            Default: 0.5.
        base_prompt (Optional[str]): Subject or scene to prepend to assembled prompt.
            If provided, inserted before Frasurbane vocabulary terms.

    Returns:
        str: JSON with generated prompt(s), nearest visual types, and component breakdown.

    Schema for composite mode:
        {
            "preset": str,
            "period": int,
            "mode": "composite",
            "prompt": str,
            "phase": float,
            "alpha": float,
            "dominant_visual_type": str,
            "nearest_types": {"state_a": str, "state_b": str},
            "distances": {"state_a": float, "state_b": float},
            "image_gen_arc": str,
            "lcm_note": str
        }

    Schema for split_view mode:
        {
            "preset": str,
            "period": int,
            "mode": "split_view",
            "prompt_a": str,
            "prompt_b": str,
            "state_a_type": str,
            "state_b_type": str,
            "semantic_arc": str,
            "image_gen_arc": str
        }

    Schema for sequence mode:
        {
            "preset": str,
            "period": int,
            "mode": "sequence",
            "keyframes": [
                {
                    "keyframe": int,
                    "phase": float,
                    "alpha": float,
                    "dominant_type": str,
                    "prompt": str
                }
            ],
            "semantic_arc": str,
            "image_gen_arc": str
        }
    """
    preset = FRASURBANE_RHYTHMIC_PRESETS.get(preset_name)
    if not preset:
        return json.dumps({
            "error": f"Unknown preset: '{preset_name}'",
            "available_presets": list(FRASURBANE_RHYTHMIC_PRESETS.keys()),
            "attractor_catalog": {
                k: {"period": v["period"], "semantic_arc": v["semantic_arc"]}
                for k, v in FRASURBANE_ATTRACTOR_CATALOG.items()
            }
        }, indent=2)

    if mode not in ("composite", "split_view", "sequence"):
        return json.dumps({
            "error": f"Unknown mode: '{mode}'",
            "valid_modes": ["composite", "split_view", "sequence"]
        }, indent=2)

    phase = max(0.0, min(1.0, phase))

    # Get vocabulary for both state endpoints
    vocab_a = _get_visual_vocab_for_state(
        FRASURBANE_STATE_COORDINATES[preset["state_a"]],
        strength=1.0 - phase
    )
    vocab_b = _get_visual_vocab_for_state(
        FRASURBANE_STATE_COORDINATES[preset["state_b"]],
        strength=phase
    )

    # Optionally prepend base_prompt to all generated prompts
    result = _assemble_attractor_prompt(vocab_a, vocab_b, preset, phase, mode)

    if base_prompt and mode == "composite" and "prompt" in result:
        result["prompt"] = f"{base_prompt}. {result['prompt']}"
    elif base_prompt and mode == "split_view":
        result["prompt_a"] = f"{base_prompt}. {result['prompt_a']}"
        result["prompt_b"] = f"{base_prompt}. {result['prompt_b']}"
    elif base_prompt and mode == "sequence" and "keyframes" in result:
        for kf in result["keyframes"]:
            kf["prompt"] = f"{base_prompt}. {kf['prompt']}"

    # Add metadata
    result["preset"] = preset_name
    result["period"] = preset["period"]
    result["semantic_arc"] = preset["semantic_arc"]
    result["image_gen_arc"] = preset["image_gen_arc"]
    result["lcm_note"] = preset["lcm_note"]
    result["nearest_types"] = {
        "state_a": vocab_a["nearest_type"],
        "state_b": vocab_b["nearest_type"]
    }
    result["distances"] = {
        "state_a": vocab_a["distance"],
        "state_b": vocab_b["distance"]
    }

    return json.dumps(result, indent=2)


@mcp.tool(
    name="get_frasurbane_domain_registry_config",
    annotations={
        "title": "Get Frasurbane Domain Registry Config (Tier 4D)",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_frasurbane_domain_registry_config() -> str:
    """Export Frasurbane domain configuration for Tier 4D compositional limit cycle discovery.

    Returns the full domain registry entry for frasurbane_mcp, compatible with the
    Lushy Aesthetic Dynamics domain_registry.py plugin architecture. Used by the
    emergent attractor discovery system to include Frasurbane in multi-domain
    compositional analysis.

    Predicted emergent attractors when Frasurbane participates in multi-domain composition:
    - Period 30 hub reinforcement: Frasurbane joins microscopy, diatom, heraldic → 4-domain lock
    - Period 22 synchronization: Frasurbane + catastrophe + heraldic → LCM attractor candidate
    - Period 14 gap-filler: Novel attractor in the 12–15 gap (unique to Frasurbane)
    - Period 26 gap-filler: Novel attractor in the 25–30 gap (unique to Frasurbane)
    - LCM(14,22)=154: Novel high-period composite beat candidate
    - LCM(26,18)=234: Novel high-period harmonic candidate

    Returns:
        str: JSON domain registry config with preset catalog, predicted attractors,
             and integration instructions.
    """
    domain_config = {
        "domain_id": "frasurbane",
        "display_name": "Frasurbane Advertising Aesthetic",
        "description": (
            "Late 1980s–mid 1990s affluent suburban advertising aesthetic. "
            "Characterized by italicized serif typography, warm sepia photography, "
            "classical motifs, and heavily staged product imagery. "
            "Coined by CARI (Consumer Aesthetics Research Institute)."
        ),
        "mcp_server": "frasurbane_mcp",
        "version": "2.6.0",
        "parameter_names": FRASURBANE_PARAMETER_NAMES,
        "parameter_axes": {
            "x": "Typographic Formality: 0.0 grunge/sans → 1.0 heavy italic serif",
            "y": "Tonal Temperature: 0.0 cool B&W → 1.0 warm sepia",
            "z": "Classical Weight: 0.0 contemporary → 1.0 Renaissance/classical",
            "w": "Ecological Integration: 0.0 pure product → 1.0 nature-forward",
            "v": "Staging Theatricality: 0.0 candid → 1.0 heavily staged"
        },
        "canonical_states": FRASURBANE_STATE_COORDINATES,
        "presets": {
            name: {
                "period": conf["period"],
                "pattern": conf["pattern"],
                "state_a_id": conf["state_a"],
                "state_b_id": conf["state_b"],
                "description": conf["description"],
                "semantic_arc": conf["semantic_arc"]
            }
            for name, conf in FRASURBANE_RHYTHMIC_PRESETS.items()
        },
        "period_catalog": sorted([
            conf["period"] for conf in FRASURBANE_RHYTHMIC_PRESETS.values()
        ]),
        "visual_vocabulary": {
            vt_key: {
                "coords": vocab["coords"],
                "keyword_count": len(vocab["image_gen_keywords"]),
                "period_anchor_count": len(vocab["period_anchors"])
            }
            for vt_key, vocab in FRASURBANE_VISUAL_VOCABULARY.items()
        },
        "phase_2_6_complete": True,
        "phase_2_7_complete": True,
        "integration_instructions": {
            "domain_registry_import": (
                "from domain_registry import DomainConfig, DomainPreset, DOMAIN_REGISTRY"
            ),
            "registration_function": "register_frasurbane_domain()",
            "initialize_registry_call": (
                "Add register_frasurbane_domain() to initialize_registry() in domain_registry.py"
            ),
            "test_command": "python domain_registry.py  # Should show frasurbane in domain list"
        },
        "predicted_emergent_attractors": {
            "period_30_reinforcement": {
                "period": 30,
                "mechanism": "LCM synchronization hub reinforcement",
                "description": (
                    "Frasurbane nesting_wave (period 30) joins microscopy, diatom, heraldic "
                    "in universal hub. 4-domain lock strengthens Period 30 basin significantly."
                ),
                "predicted_basin_increase": "moderate to strong (+10–25% from 3-domain baseline)",
                "confidence": "high"
            },
            "period_22_synchronization": {
                "period": 22,
                "mechanism": "3-domain LCM attractor",
                "description": (
                    "Frasurbane warmth_ascension (period 22) + catastrophe + heraldic "
                    "create new 3-domain LCM synchronization at Period 22."
                ),
                "predicted_basin_size": "moderate (4–8%)",
                "confidence": "moderate"
            },
            "period_14_gap_filler": {
                "period": 14,
                "mechanism": "novel gap-filler (unique to Frasurbane)",
                "description": (
                    "No other current domain has Period 14. Fills gap between Period 12 "
                    "(diatom, heraldic) and Period 15 (nuclear, catastrophe, diatom). "
                    "Predicted to create novel attractor similar to Period 19 pattern."
                ),
                "predicted_basin_size": "small to moderate (2–6%)",
                "confidence": "moderate"
            },
            "period_26_gap_filler": {
                "period": 26,
                "mechanism": "novel gap-filler (unique to Frasurbane)",
                "description": (
                    "No other current domain has Period 26. Fills gap between Period 25 "
                    "(catastrophe, heraldic) and Period 30 (universal hub). "
                    "Sepia drift arc — Mediterranean provenance into aspirational staging."
                ),
                "predicted_basin_size": "small to moderate (2–5%)",
                "confidence": "moderate"
            },
            "lcm_14_22_composite": {
                "period": 154,
                "mechanism": "LCM composite beat (14 × 22 / GCD(14,22) = 154)",
                "description": (
                    "Novel high-period composite beat from authority_pulse (14) and "
                    "warmth_ascension (22). High period likely produces very subtle basin."
                ),
                "predicted_basin_size": "very small (<1%)",
                "confidence": "low"
            }
        },
        "attractor_catalog": FRASURBANE_ATTRACTOR_CATALOG
    }
    return json.dumps(domain_config, indent=2)

if __name__ == "__main__":
    mcp.run()
