"""Build the CSV files of data version 1.1.0 from version 1.0.0 (git commit 0ebe077).

Writes build/upload (changed CSV files, change log) and build/review/changes.csv.
"""
import csv, io, subprocess, zlib
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data/synthetic/csv'; OUT = ROOT / 'build/upload'; REV = ROOT / 'build/review'
for d in (OUT, REV): d.mkdir(parents=True, exist_ok=True)
RAW = {p.stem: subprocess.run(['git', '-C', str(ROOT), 'show', '0ebe077:data/synthetic/csv/' + p.name], capture_output=True, check=True).stdout for p in sorted(SRC.glob('*.csv'))}
def parse(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8'), newline='')))
def dump(rows, like):
    eol = '\r\n' if b'\r\n' in like else '\n'
    s = io.StringIO(newline=''); w = csv.DictWriter(s, list(rows[0]), lineterminator=eol)
    w.writeheader(); w.writerows(rows)
    t = s.getvalue()
    if not like.endswith(b'\n'): t = t[:-len(eol)]
    return t.encode('utf-8')
OLD = {k: parse(v) for k, v in RAW.items()}
T = {k: parse(v) for k, v in RAW.items()}
roundtrip = all(dump(T[k], RAW[k]) == RAW[k] for k in T)
print(len(T), 'roundtrip', roundtrip)
WHY = {}
def put(table, row, col, val, rule):
    val = str(val)
    assert col in row, (table, col)
    if row[col] != val:
        row[col] = val; WHY[(table, row['record_id'], col)] = rule
def pick(row, options, salt):
    return options[zlib.crc32(f"{row['record_id']}|{salt}".encode()) % len(options)]
def frac(row, salt):
    return (zlib.crc32(f"{row['record_id']}|{salt}".encode()) % 10000) / 10000
def scale(x, a, b, lo, hi):
    return lo + (min(max(x, a), b) - a) / (b - a) * (hi - lo)
def index(t, key): return {r[key]: r for r in T[t]}
law = index('regulatory_instruments', 'instrument_id'); t = 'regulatory_instruments'
for r in T[t]:
    if r['synthetic_flag'] == 'True': put(t, r, 'retrieval_date', '', 'R01 no retrieval date for placeholders')
r = law['LAW-00010']
for c, v in {'publication_date': '2004-05-13', 'official_url': 'https://muspera.kehutanan.go.id/perpusadikusumo/index.php?p=show_detail&id=21206', 'retrieval_date': '2027-01-01',
             'data_origin': 'PUBLIC_LIBRARY_AND_BSN_CATALOGUE_20270101', 'provenance_status': 'SECONDARY_SOURCE_DATE_FROM_BSN_CATALOGUE_COPY',
             'verification_status': 'DATE_FROM_BSN_CATALOGUE_COPY'}.items(): put(t, r, c, v, 'R02 SNI date from a copy of the BSN catalogue, link to a ministry library')
r = law['LAW-00007']
for c, v in {'publication_date': '', 'data_origin': 'SECONDARY_PUBLIC_SOURCE_20261218', 'provenance_status': 'SECONDARY_SOURCE_DATE_NOT_CONFIRMED',
             'verification_status': 'DATE_NOT_CONFIRMED'}.items(): put(t, r, c, v, 'R03 Kepmentan 261/2019 date not confirmed')
TOPIC = {1: ['soil_conservation', 'soil_conservation'], 2: ['land_tenure', 'soil_conservation'], 3: ['soil_conservation', 'extension'], 4: ['environmental_liability', 'environmental_liability'],
         5: ['environmental_liability', 'environmental_liability'], 6: ['compost_quality', 'compost_quality'], 7: ['compost_quality', 'compost_quality'], 8: ['extension', 'extension'],
         9: ['data_privacy', 'data_privacy'], 10: ['compost_quality', 'compost_quality']}
seen = Counter()
for r in T['regulatory_provisions']:
    n = int(r['instrument_id'][-5:])
    if n <= 10:
        put('regulatory_provisions', r, 'topic_tag', TOPIC[n][seen[n]], 'R04 topic fits the real rule'); seen[n] += 1
for r in T['evidence_records']:
    if r['confidence_band'] == 'high_verified_only': put('evidence_records', r, 'confidence_band', 'unverified_placeholder', 'R05 no verified label on placeholders')
UNITS = {'household_cost_debt': ['pct', 'idr_ha'], 'soil_health': ['score_0_1', 'pct', 't_ha_yr'], 'enterprise_viability': ['pct', 'idr_ha'], 'environmental_safeguard': ['score_0_1', 'pct', 't_ha_yr'],
         'fpic_inclusion': ['score_0_1', 'pct'], 'grievance_accountability': ['days', 'pct', 'score_0_1'], 'decent_youth_employment': ['job_count', 'pct']}
t = 'evaluation_indicators'
for r in T[t]:
    if r['unit'] not in UNITS[r['dimension']]: put(t, r, 'unit', pick(r, UNITS[r['dimension']], 'unit'), 'R06 unit fits the dimension')
    x = float(r['target_model_value']); u = r['unit']
    v = {'score_0_1': f'{x/100:.2f}', 'pct': r['target_model_value'], 'days': str(max(1, round(x * .9))), 'job_count': str(max(1, round(x))), 'idr_ha': str(round(x) * 50000 or 50000), 't_ha_yr': f'{max(x/4, .2):.2f}'}[u]
    put(t, r, 'target_model_value', v, 'R07 target fits the unit')
    if u in ('days', 't_ha_yr', 'idr_ha'): put(t, r, 'direction', 'lower_is_better', 'R08 direction fits the unit') if not (u == 'idr_ha' and r['dimension'] == 'enterprise_viability') else put(t, r, 'direction', 'higher_is_better', 'R08 direction fits the unit')
    if u == 'job_count': put(t, r, 'direction', 'higher_is_better', 'R08 direction fits the unit')
com = index('rural_communities', 'community_id'); adat = lambda cid: com[cid]['adat_community_flag'] == 'True'
ADAT = sorted(c for c in com if adat(c)); NON = ['SMALLHOLDER_OWNED', 'TENANT_SHARECROPPER', 'LEASEHOLD', 'VILLAGE_COMMONS']
for r in T['rural_communities']:
    if r['dominant_tenure_type'] == 'ADAT_COMMUNAL' and not adat(r['community_id']): put('rural_communities', r, 'dominant_tenure_type', 'SMALLHOLDER_OWNED', 'R09 adat tenure only in adat villages')
for r in T['aggregate_producer_segments']:
    if r['tenure_type'] == 'ADAT_COMMUNAL' and not adat(r['community_id']): put('aggregate_producer_segments', r, 'tenure_type', pick(r, NON, 'tenure'), 'R09 adat tenure only in adat villages')
for r in T['agroforestry_scenarios']:
    if r['tenure_security_status'] == 'ADAT_GOVERNED' and not adat(r['community_id']): put('agroforestry_scenarios', r, 'tenure_security_status', pick(r, ['SECURE_LONG_TERM', 'SHORT_LEASE_RISK'], 'sec'), 'R09 adat tenure only in adat villages')
t = 'inclusion_scenarios'
for r in T[t]:
    if r['priority_group'] == 'adat_communities':
        if not adat(r['community_id']):
            c = pick(r, ADAT, 'com'); put(t, r, 'community_id', c, 'R10 adat groups live in adat villages'); put(t, r, 'grievance_channel_id', 'GRV-COM-' + c[-3:], 'R10 adat groups live in adat villages')
        if r['fpic_status'] == 'NOT_APPLICABLE_SYNTHETIC': put(t, r, 'fpic_status', 'REQUIRED_LOCKED', 'R11 consent always applies to adat groups')
    if r['priority_group'] == 'persons_with_disabilities': put(t, r, 'accessibility_accommodation_flag', 'True', 'R12 accessibility support for persons with disabilities')
BANDS = {'4.5-5.5_acidic': (4.5, 5.5), '5.5-6.5_slightly_acidic': (5.5, 6.5), '6.5-7.5_neutral': (6.5, 7.5), '7.5-8.2_alkaline': (7.5, 8.2)}; B = list(BANDS)
FIT = {'Oxisol': B[:2], 'Ultisol': B[:2], 'Andisol': B[:3], 'Alfisol': B[1:3], 'Vertisol': B[2:], 'Entisol': B, 'Inceptisol': B}
t = 'agricultural_soil_categories'
for r in T[t]:
    if r['typical_ph_band'] not in FIT[r['soil_order']]: put(t, r, 'typical_ph_band', pick(r, FIT[r['soil_order']], 'ph'), 'R13 pH band fits the soil order')
    if r['soil_order'] == 'Vertisol' and r['texture_class'] not in ('clay', 'silty_clay', 'clay_loam'): put(t, r, 'texture_class', pick(r, ['clay', 'silty_clay'], 'tex'), 'R14 Vertisols are clay soils')
cat = index(t, 'soil_category_id'); inband = lambda p, c: BANDS[cat[c]['typical_ph_band']][0] <= p <= BANDS[cat[c]['typical_ph_band']][1]
t = 'soil_health_profiles'
for r in T[t]:
    if float(r['ph_value']) < 4.5: put(t, r, 'ph_value', '4.5', 'R15 lowest pH is the lowest band limit')
    p = float(r['ph_value'])
    if not inband(p, r['soil_category_id']): put(t, r, 'soil_category_id', pick(r, [c for c in sorted(cat) if inband(p, c)], 'cat'), 'R16 profile linked to a category with a fitting pH band')
shp = index(t, 'soil_profile_id'); S = lambda r, c: float(shp[r['soil_profile_id']][c])
t = 'nutrient_management_scenarios'
for r in T[t]:
    bad = (r['primary_constraint'] == 'low_ph_lime_needed' and S(r, 'ph_value') >= 5.5) or (r['primary_constraint'] == 'low_som' and S(r, 'som_pct') >= 3.4)
    if bad: put(t, r, 'primary_constraint', pick(r, ['low_n', 'low_k', 'micronutrient_zn_b'], 'con'), 'R17 soil limit fits the soil values')
t = 'soil_degradation_scenarios'
for r in T[t]:
    d = r['degradation_driver']
    bad = (d == 'acidification' and S(r, 'ph_value') >= 6.0) or (d == 'salinization' and S(r, 'ec_salinity_ds_m') < 1.5) or (d == 'som_depletion' and S(r, 'som_pct') >= 3.4) or (d == 'compaction' and S(r, 'bulk_density_g_cm3') < 1.2)
    if bad: put(t, r, 'degradation_driver', pick(r, ['nutrient_mining', 'sheet_erosion'], 'drv'), 'R18 driver fits the soil values')
    x = float(r['estimated_topsoil_loss_t_ha_yr']); s = 'low' if x < 10 else 'moderate' if x < 20 else 'high' if x < 30 else 'severe'
    put(t, r, 'severity_band', s, 'R19 severity follows topsoil loss')
    put(t, r, 'remediation_priority', {'low': 'preventive', 'moderate': 'medium'}.get(s, 'urgent'), 'R20 priority follows severity')
t = 'erosion_land_degradation_scenarios'
for r in T[t]:
    slope = cat[shp[r['soil_profile_id']]['soil_category_id']]['slope_class_pct']
    if slope == '0-3' and r['erosion_type'] in ('gully', 'slope_slump'): put(t, r, 'erosion_type', 'sheet', 'R21 no gullies or slumps on flat land')
    if r['erosion_type'] == 'wind' and r['measure_type'] not in ('ground_cover', 'vegetative_barrier'): put(t, r, 'measure_type', pick(r, ['ground_cover', 'vegetative_barrier'], 'mea'), 'R22 measure fits wind erosion')
    put(t, r, 'qualified_engineering_review_required', str(r['measure_type'] == 'engineered_terrace' or r['erosion_type'] in ('gully', 'slope_slump')), 'R23 engineering review for terraces, gullies and slumps')
t = 'regenerative_farming_scenarios'
for r in T[t]:
    if r['tenure_type'] == 'ADAT_COMMUNAL' and not adat(shp[r['soil_profile_id']]['community_id']): put(t, r, 'tenure_type', pick(r, NON, 'tenure'), 'R09 adat tenure only in adat villages')
    put(t, r, 'tenure_security_fit', 'LOW_NEEDS_LEASE_PROTECTION' if r['tenure_type'] == 'TENANT_SHARECROPPER' else 'MODERATE_TO_HIGH', 'R24 tenure fit follows tenure')
for r in T['soil_water_resilience_scenarios']:
    if r['intervention_type'] == 'riparia_buffer': put('soil_water_resilience_scenarios', r, 'intervention_type', 'riparian_buffer', 'R25 spelling')
CN = {'rice_straw': (50, 80), 'rice_husk': (70, 110), 'maize_stover': (45, 70), 'cattle_manure': (15, 25), 'poultry_litter': (8, 15), 'market_organics': (12, 25), 'pruning_green_waste': (25, 60)}
MO = {'rice_straw': (10, 20), 'rice_husk': (8, 12), 'maize_stover': (12, 30), 'cattle_manure': (60, 80), 'poultry_litter': (20, 40), 'market_organics': (70, 88), 'pruning_green_waste': (35, 60)}
t = 'organic_biomass_resource_scenarios'
for r in T[t]:
    f = r['feedstock_type']
    put(t, r, 'cn_ratio_est', f"{scale(float(r['cn_ratio_est']), 12.1, 84.9, *CN[f]):.1f}", 'R26 C/N range fits the feedstock')
    put(t, r, 'moisture_pct', f"{scale(float(r['moisture_pct']), 12.1, 77.8, *MO[f]):.1f}", 'R27 moisture range fits the feedstock')
bio = index(t, 'biomass_scenario_id'); CLEAN = sorted(b for b, r in bio.items() if r['contamination_screening_status'] == 'CLEAN_SCREENED')
t = 'compost_production_scenarios'
for r in T[t]:
    if bio[r['biomass_scenario_id']]['contamination_screening_status'] == 'REJECTED_CONTAMINATED': put(t, r, 'biomass_scenario_id', pick(r, CLEAN, 'bio'), 'R28 no compost from rejected biomass')
cmp = index(t, 'compost_prod_id'); t = 'compost_quality_scenarios'
for r in T[t]:
    c0 = float(cmp[r['compost_prod_id']]['initial_cn_ratio'])
    if float(r['cn_ratio_final']) >= c0: put(t, r, 'cn_ratio_final', f"{max(11, c0 * (.5 + .3 * frac(r, 'cn'))):.1f}", 'R29 C/N falls during composting')
    cn, ph = float(r['cn_ratio_final']), float(r['ph_final'])
    m = r['heavy_metals_within_limit'] == r['pathogen_screen_pass'] == 'True' and cn <= 25
    put(t, r, 'maturity_status', 'MATURE_TESTED' if m else 'HOLD_RETEST_REQUIRED', 'R30 maturity recalculated')
    put(t, r, 'sni_19_7030_2004_match', str(m and 10 <= cn <= 20 and 6.80 <= ph <= 7.49), 'R31 SNI match recalculated')
t = 'organic_amendment_product_scenarios'; LEVELS = [800, 1200, 1800, 2500, 3500]
for r in T[t]:
    k = int(r['unit_cost_idr_per_kg'])
    if int(r['unit_price_idr_per_kg']) <= k: put(t, r, 'unit_price_idr_per_kg', min(x for x in LEVELS if x > k), 'R32 price above unit cost')
COST = {'basic_field_screening': [25000, 65000], 'community_sample_admin': [65000, 150000], 'independent_advisory': [150000, 275000], 'accredited_lab_analysis': [275000, 420000]}
t = 'soil_testing_access_scenarios'
for r in T[t]:
    if int(r['estimated_cost_idr_per_sample']) not in COST[r['pathway_tier']]: put(t, r, 'estimated_cost_idr_per_sample', pick(r, COST[r['pathway_tier']], 'cost'), 'R33 cost fits the test route')
    k = int(r['estimated_cost_idr_per_sample']); put(t, r, 'affordability_band', 'affordable_shared' if k <= 65000 else 'subsidy_assisted' if k == 150000 else 'barrier_high_cost', 'R34 affordability follows cost')
t = 'crop_livestock_nutrient_cycle_scenarios'
for r in T[t]:
    if r['treatment_verified_flag'] == 'False': put(t, r, 'food_safety_risk_band', 'high_requires_hold', 'R35 unverified treatment is held')
AUTH = {'machinery_hazard': 'DISNAKER_K3', 'manual_handling_ergonomics': 'DISNAKER_K3', 'biohazard_dust': 'DISNAKER_K3', 'heavy_metals': 'DLH_LOCAL', 'chemical_residue': 'DLH_LOCAL', 'unknown_industrial_waste': 'DLH_LOCAL', 'pathogens': 'DINAS_PERTANIAN', 'salinity': 'DINAS_PERTANIAN'}
t = 'contamination_safety_scenarios'
for r in T[t]: put(t, r, 'liability_referral_authority', AUTH[r['hazard_category']], 'R36 referral fits the hazard (model assumption)')
changes = []
for k in T:
    for o, n in zip(OLD[k], T[k]):
        for c in n:
            if o[c] != n[c]: changes.append([k, n['record_id'], c, o[c], n[c], WHY[(k, n['record_id'], c)]])
with open(REV / 'changes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['table', 'record_id', 'column', 'old', 'new', 'rule']); w.writerows(changes)
files = sorted({c[0] for c in changes}); by = Counter(c[5] for c in changes)
for k in files: (OUT / f'{k}.csv').write_bytes(dump(T[k], RAW[k]))
log = ['# CARYE-63 version 1.1.0', '', f"{len(changes):,} cells changed in {len(files)} tables. Rows, columns and record IDs are unchanged. All values stay synthetic, except the 10 legal rows LAW-00001 to LAW-00010.", '', 'The rules are modelling choices that make the values fit together. They are not measurements.', ''] + [f'- {r}: {n:,} cells' for r, n in sorted(by.items())]
log += ['', 'Not changed: placeholder instruments, provisions, evidence and indicator names; pay (not compared with minimum wages); compost peak temperature (not linked to the pathogen screen); other independent random columns.', '']
(OUT / 'CHANGELOG.md').write_text('\n'.join(log), encoding='utf-8')
print(log[2])
