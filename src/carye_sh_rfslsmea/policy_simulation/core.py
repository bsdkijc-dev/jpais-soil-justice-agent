"""Module 20 — Policy Simulation, Remedy Evaluation & JPAIS Integration — synthetic pilot evaluation module."""
def run_20_scenario_simulation(interventions_df):
    grouped = (
        interventions_df.groupby("scenario_family", as_index=False)
        .agg(
            scenario_instances=("intervention_id", "count"),
            mean_cost_idr_ha=("estimated_cost_idr_ha", "mean"),
            total_decent_paid_jobs_est=("decent_paid_jobs_est", "sum"),
            equity_safeguard_coverage=("equity_safeguard_flag", "mean"),
            env_safeguard_coverage=("environmental_safeguard_flag", "mean"),
        )
        .sort_values("total_decent_paid_jobs_est", ascending=False)
    )
    grouped["mean_cost_idr_ha"] = grouped["mean_cost_idr_ha"].round(0).astype(int)
    grouped["equity_safeguard_coverage"] = (grouped["equity_safeguard_coverage"] * 100).round(1)
    grouped["env_safeguard_coverage"] = (grouped["env_safeguard_coverage"] * 100).round(1)
    grouped["data_origin"] = "SYNTHETIC_SIMULATION_SEED_20261218"
    grouped["is_field_evidence"] = False
    return grouped
