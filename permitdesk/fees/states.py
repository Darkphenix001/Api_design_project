class TariffTier:
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"

def validate_tariff_tier(tier: str) -> bool:
    """Validates if the specified tariff tier exists."""
    return tier in [TariffTier.RESIDENTIAL, TariffTier.COMMERCIAL]
