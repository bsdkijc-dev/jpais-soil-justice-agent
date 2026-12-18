"""Module 2 — Agricultural Soil Health Intelligence — synthetic pilot evaluation module."""
def summarize_soil_profiles(df):
    return {
        "profile_count": int(len(df)),
        "ph_min": float(df["ph_value"].min()),
        "ph_max": float(df["ph_value"].max()),
        "soc_mean_pct": round(float(df["soc_pct"].mean()), 3),
        "som_mean_pct": round(float(df["som_pct"].mean()), 3),
        "field_proxy_count": int((df["measurement_tier"] == "FIELD_PROXY").sum()),
        "lab_simulated_count": int((df["measurement_tier"] == "ACCREDITED_LAB_SIMULATED").sum()),
    }
