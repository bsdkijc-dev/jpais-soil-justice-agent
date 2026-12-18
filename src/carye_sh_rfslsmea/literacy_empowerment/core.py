"""Module 14 — Community Soil Literacy, Legal Empowerment & Farmer Education — synthetic pilot evaluation module."""
def summarize_literacy_modules(df):
    return {
        "total_scenarios": int(len(df)),
        "indonesian_plain_language_all": bool((df["language"] == "id-ID_plain_language").all()),
        "non_substitute_disclaimer_all": bool(df["not_a_legal_or_agronomy_substitute_flag"].all()),
    }
