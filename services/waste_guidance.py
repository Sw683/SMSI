"""Cautious, general waste sorting guidance for scanner results."""

GUIDANCE = {
    "Wet Waste": {
        "description": "Organic or food-contaminated material that may be accepted in a local organics stream.",
        "disposal": "Keep organics separate. Compost suitable material where available, and follow your local collection rules.",
    },
    "Dry Waste": {
        "description": "Commonly recyclable dry materials such as clean paper, glass, metal, or accepted plastics.",
        "disposal": "Separate material types, keep recyclables clean and dry, and check local acceptance rules.",
    },
    "Hazardous Waste": {
        "description": "Material that may require special handling, including some chemicals, sharps, or contaminated items.",
        "disposal": "Keep separate and contained. Do not mix or pour into drains; seek local authority guidance or an appropriate collection service.",
    },
    "E-Waste": {
        "description": "Discarded electrical or electronic equipment and components.",
        "disposal": "Use an authorized collection or recycling channel. Keep batteries separate when local guidance requires it.",
    },
}

DISCLAIMER = "Image results are preliminary. Do not use them as a final safety decision; inspect labels and follow local guidance."


def get_guidance(category: str) -> dict:
    """Return guidance for a supported category."""
    if category not in GUIDANCE:
        raise ValueError("Unsupported waste category")
    return {"category": category, **GUIDANCE[category], "warning": DISCLAIMER}
