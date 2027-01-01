# Changelog

## Data 1.1.0 — 2027-01-01

2,772 cells changed in 22 tables. Rows, columns and record IDs are unchanged. All values stay synthetic, except the 10 legal rows LAW-00001 to LAW-00010.

The rules are modelling choices that make the values fit together. They are not measurements.

- R01 no retrieval date for placeholders: 140 cells
- R02 SNI date from a copy of the BSN catalogue, link to a ministry library: 6 cells
- R03 Kepmentan 261/2019 date not confirmed: 4 cells
- R04 topic fits the real rule: 18 cells
- R05 no verified label on placeholders: 107 cells
- R06 unit fits the dimension: 89 cells
- R07 target fits the unit: 84 cells
- R08 direction fits the unit: 39 cells
- R09 adat tenure only in adat villages: 153 cells
- R10 adat groups live in adat villages: 56 cells
- R11 consent always applies to adat groups: 10 cells
- R12 accessibility support for persons with disabilities: 5 cells
- R13 pH band fits the soil order: 39 cells
- R14 Vertisols are clay soils: 12 cells
- R15 lowest pH is the lowest band limit: 6 cells
- R16 profile linked to a category with a fitting pH band: 215 cells
- R17 soil limit fits the soil values: 47 cells
- R18 driver fits the soil values: 80 cells
- R19 severity follows topsoil loss: 188 cells
- R20 priority follows severity: 175 cells
- R21 no gullies or slumps on flat land: 17 cells
- R22 measure fits wind erosion: 35 cells
- R23 engineering review for terraces, gullies and slumps: 98 cells
- R24 tenure fit follows tenure: 16 cells
- R25 spelling: 38 cells
- R26 C/N range fits the feedstock: 250 cells
- R27 moisture range fits the feedstock: 249 cells
- R28 no compost from rejected biomass: 79 cells
- R29 C/N falls during composting: 21 cells
- R30 maturity recalculated: 13 cells
- R31 SNI match recalculated: 5 cells
- R32 price above unit cost: 53 cells
- R33 cost fits the test route: 126 cells
- R34 affordability follows cost: 132 cells
- R35 unverified treatment is held: 17 cells
- R36 referral fits the hazard (model assumption): 150 cells

Not changed: placeholder instruments, provisions, evidence and indicator names; pay (not compared with minimum wages); compost peak temperature (not linked to the pathogen screen); other independent random columns.

Parquet, SQLite, DuckDB, the manifest and the reports were rebuilt from the new CSV files. Every changed cell is in `reports/audit/changes_v1.1.0.csv`. Script: `scripts/build_v1_1_0.py`. Dataset on Kaggle: DOI 10.34740/kaggle/dsv/25600273.

## 1.0.0 — 2026-12-18
- Phase 1 read-only environment & legal-anchor audit completed.
- Phase 2 scaffold, 29 normalized schemas, governance registers, SHA-256 manifest, and deterministic synthetic pilot (seed `20261218`) built.
