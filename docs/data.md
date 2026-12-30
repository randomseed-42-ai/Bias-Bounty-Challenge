# Data Definitions

Central reference for the challenge datasets and their columns.

- **Source:** [Source Cooperative repository](https://source.coop/humane-intelligence/bias-bounty-mapping-equity-challenge), read on 27 December 2026.
- **Regions profiled so far:** Northern California, Eastern Oklahoma, Maricopa and South-Central Texas (9,379 scored tracts). Eastern Washington (415 tracts) still needs to be profiled.
- **Descriptions:** the package has no column-level data dictionary. The meanings below are based on column names, values, the dataset README and general knowledge of each source. Check the source's own documentation before relying on an exact unit or definition in the report. Items marked **(to confirm)** are uncertain.

## 1. Data sources

File names start with the region, for example `eastern-ok-svi-tract-table.parquet`. `GEOID` joins all the tract tables; read it as text.

### Overture map layers (`reference/`)

Release `2026-08-19.0`. One row per map feature. Row counts cover all five regions.

| Table | What it contains | Rows |
|---|---|---:|
| `overture-buildings` | Building outlines | 19,169,789 |
| `overture-roads` | Drivable roads, from motorway to residential | 3,286,536 |
| `overture-roads-unfiltered` | All roads, including service roads, tracks and paths. Not the scored layer | 7,193,153 |
| `overture-pois` | Places, such as shops, schools and fire stations | 2,001,137 |
| `overture-rail` | Rail lines | 32,270 |
| `overture-infrastructure` | Transit stops, stations and airports | 33,279 |

### Census data

| Table | Folder | What it contains |
|---|---|---|
| `census-acs-housing` | `reference/` | Housing units per tract, 2020-2024 survey |
| `census-tracts` | `strata/` | Tract shapes, land area and 2020 population |
| `census-aiannh` | `strata/` | Tribal area shapes |
| `census-tribal-tracts` | `strata/` | Tribal census tract shapes |
| `census-tribal-subdivisions` | `strata/` | Tribal subdivision shapes. Not supplied for South-Central Texas or Eastern Washington |

### Community and hazard tables (`strata/`)

One row per tract unless noted. `strata-tract-table` joins the main columns from all of these into one 227-column table, so start there. The separate tables hold more detail, such as yearly values.

| Table | Source | What it contains | Period |
|---|---|---|---|
| `strata-tract-table` | All below, plus Census | Main columns from every source | Various |
| `svi-tract-table` | CDC Social Vulnerability Index | Social vulnerability, overall and by theme | 2022 |
| `cvi-tract-table` | U.S. Climate Vulnerability Index | Community vulnerability and climate risk | 2010 tracts, converted to 2020 |
| `ruca-tract-table` | USDA | Urban/rural code by commuting, for each tract | 2020 |
| `rucc-tract-table` | USDA | Urban/rural code for each county | 2023 |
| `nchs-tract-table` | CDC (NCHS) | Urban/rural class for each county | 2013 |
| `tribal-tract-table` | Census | Overlap with tribal areas | TIGER 2025 |
| `usdm-drought-tract-table` | U.S. Drought Monitor | Summer and winter drought severity | 2015-2023 |
| `drought-gov-tract-table` | Drought.gov | Drought indices based on rainfall and moisture (SPI, PMDI) | 2015-2023 |
| `epht-heat-tract-table` | CDC (EPHT) | Extreme heat days and events | 2015-2023 |
| `nasa-heat-tract-table` | NASA (GEHE, UHE-Daily) | Days of dangerous heat stress | 1983-2016 |
| `cdc-wonder-tract-table` | CDC WONDER | Heat-wave days and trends, for each county | 1981-2010 |
| `noaa-ghcn-tract-table` | NOAA | Weather station numbers and distances | 2015-2023 |
| `noaa-ghcn-stations` | NOAA | The stations themselves, one row each | 2015-2023 |
| `usfs-wildfire-tract-table` | U.S. Forest Service | Modelled wildfire risk | 2024 edition |
| `carbonplan-tract-table` | CarbonPlan | Modelled fire risk to buildings, current and future climate | Version 1.1.0 |
| `mtbs-tract-table` | MTBS | Area burned by large fires | 1984-2023 |
| `nifc-tract-table` | NIFC | Recorded fire perimeters | 1984-2025 |
| `fpa-fod-tract-table` | FPA FOD | Where fires started, and their cause | 1992-2020 |
| `usgs-combined-tract-table` | USGS | Combined wildfire history and repeat burning | To 2020 |

National versions of these tables are in `strata/national/`. One more table exists only there: `cdc-wonder-heat-mortality`, with national heat death totals (82 rows, not by tract).

### Other files

| File | What it contains |
|---|---|
| `SampleSubmission.csv` | The 9,794 tracts to score; its gap values are placeholders |
| `boundaries/` | Region outlines and lists of tracts in each region |

### Not allowed

TIGER/Line roads, Microsoft building footprints, HIFLD/USGS facilities and County Business Patterns, from any source. Other public data may be used only for the Best Bias Discovery prize.

## 2. How the four regions compare

Figures are medians across scored tracts unless shown as a percentage.

| Measure | Northern California | Eastern Oklahoma | Maricopa | South-Central Texas |
|---|---:|---:|---:|---:|
| Scored tracts | 591 | 1,192 | 1,593 | 6,003 |
| Population | 4,058 | 3,134 | 4,065 | 4,013 |
| Rural tracts | 24.9% | 34.5% | 10.2% | 16.5% |
| Tracts overlapping tribal areas | 2.5% | 67.5% | 2.3% | 0.0% |
| Social vulnerability (`svi_overall`) | 0.59 | 0.62 | 0.52 | 0.63 |
| Summer drought (`usdm_summer_dsci`) | 216 | 63 | 176 | 85 |
| Days above 30°C WBGT (`gehe_wbgt30_days_mean`) | 0.4 | 4.4 | 22.3 | 5.8 |
| Tracts with a large wildfire since 1984 (`mtbs_wildfire_ever`) | 24.0% | 19.4% | 10.4% | 4.3% |

## 3. Strata table (227 columns)

### Tract basics (10)

| Column | Description |
|---|---|
| `GEOID` | 11-digit Census tract ID: state (2), county (3), tract (6) |
| `STATEFP`, `COUNTYFP` | State and county codes |
| `ALAND` | Land area in square metres |
| `pop_total`, `pop_urban`, `pop_rural` | 2020 population: total, urban and rural |
| `pct_urban` | Share of population in urban areas, 0 to 1 |
| `ur_class` | Urban or Rural; blank for the 26 tracts with no population |
| `frac_inside_aoi` | Share of the tract inside the study region; always 1 |

### Social vulnerability: CDC SVI 2022 (9)

Percentile ranks from 0 to 1. Higher means more vulnerable.

| Column | Description |
|---|---|
| `svi_overall` | Overall social vulnerability |
| `svi_socioeconomic` | Theme: poverty, unemployment, housing cost, education, insurance |
| `svi_household` | Theme: age, disability, single parents, English proficiency |
| `svi_minority` | Theme: racial and ethnic minority status |
| `svi_housing_transport` | Theme: housing type, crowding, vehicle access |
| `svi_pop` | Population estimate used by the SVI |
| `svi_covered`, `svi_rank_universe`, `svi_year` | Availability flag, ranking group (national) and year |

### Climate vulnerability: U.S. CVI (13)

Index scores from 0 to 1. Higher means more vulnerable.

| Column | Description |
|---|---|
| `cvi_overall` | Overall climate vulnerability |
| `cvi_baseline` | Existing community vulnerability, combining the four columns below |
| `cvi_baseline_health`, `cvi_baseline_socioeconomic`, `cvi_baseline_infrastructure`, `cvi_baseline_environment` | Baseline parts: health, social and economic, infrastructure, environment |
| `cvi_climate` | Climate risk, combining the three columns below |
| `cvi_climate_health`, `cvi_climate_socioeconomic`, `cvi_climate_extreme_events` | Climate parts: health, social and economic, extreme events |
| `cvi_covered`, `cvi_xwalk_coverage`, `cvi_source_vintage` | Availability flag, share matched from 2010 to 2020 tracts, and source tract year |

### Urban and rural classification (15)

| Column | Description |
|---|---|
| `ruca_primary`, `ruca_primary_desc` | USDA commuting code for the tract: 1 (metropolitan core) to 10 (rural). 99 means not coded (2 Texas tracts) |
| `ruca_secondary` | More detailed version of the commuting code |
| `ruca_pop_density` | Population density, people per square mile |
| `rucc_2023`, `rucc_desc` | USDA county code: 1 (large metro) to 9 (most rural) |
| `rucc_metro` | Whether the county is in a metro area |
| `nchs_2013`, `nchs_2013_label` | NCHS county class: 1 (large central metro) to 6 (noncore) |
| `ruca_covered`, `ruca_year`, `rucc_covered`, `rucc_year`, `nchs_covered`, `nchs_year` | Availability flags and years |

### Tribal areas: Census (9)

| Column | Description |
|---|---|
| `tribal_any`, `tribal_pct` | Whether the tract overlaps any tribal area, and the share that does |
| `tribal_legal`, `tribal_legal_pct` | Same, for legal areas such as reservations |
| `tribal_statistical`, `tribal_stat_pct` | Same, for statistical areas such as Oklahoma tribal statistical areas |
| `aiannh_geoid`, `aiannh_name`, `aiannh_kind` | ID, name and type of the tribal area; blank where there is none |

### Drought (28)

| Column | Description |
|---|---|
| `usdm_summer_dsci`, `usdm_winter_dsci` | U.S. Drought Monitor severity index, 0 to 500; higher is drier |
| `usdm_summer_pct_d0plus`, `usdm_winter_pct_d0plus` | Average percentage in "abnormally dry" conditions or worse |
| `usdm_summer_pct_d2plus`, `usdm_winter_pct_d2plus` | Average percentage in "severe drought" or worse |
| `pmdi_mean`, `pmdi_summer_mean`, `pmdi_winter_mean` | Palmer Modified Drought Index, 2015-2023; negative is drier |
| `pmdi_pct_months_severe` | Percentage of months in severe drought |
| `pmdi_recent_percentile` | How recent conditions rank against the long-term record (to confirm) |
| `pmdi_mean_1895_2025` | Long-term PMDI average |
| `spi03_mean`, `spi03_summer_mean`, `spi03_winter_mean` | Standardized Precipitation Index over 3 months; negative is drier |
| `spi12_mean`, `spi12_summer_mean`, `spi12_winter_mean` | Same, over 12 months |
| `spi03_pct_months_d2`, `spi12_pct_months_d2` | Percentage of months in severe drought or worse |
| `usdm_covered`, `usdm_year_min`, `usdm_year_max`, `pmdi_covered`, `spi_covered`, `spi_calibration`, `drought_gov_window_start`, `drought_gov_window_end` | Availability flags and dates covered; `spi_calibration` is entirely blank |

### Heat (47)

WBGT is wet-bulb globe temperature, a measure of heat stress that includes humidity.

| Column | Description |
|---|---|
| `epht_heat_days_summer`, `epht_heat_days_annual` | Average days per year with the heat index above the 95th percentile |
| `epht_heat_events_summer` | Average number of summer heat events per year |
| `hwd_maxtemp_mean`, `hwd_heatindex_mean`, `hwd_heatstress_mean` | Average heat-wave days per year, 1981-2010, by three measures: temperature, heat index, heat stress. County-level |
| `hwd_maxtemp_change`, `hwd_heatindex_change`, `hwd_heatstress_change` | Change in heat-wave days over that period |
| `hwd_maxtemp_trend_days_per_decade`, `hwd_heatindex_trend_days_per_decade`, `hwd_heatstress_trend_days_per_decade` | Trend, in days per decade |
| `hwd_maxtemp_trend_p`, `hwd_heatindex_trend_p`, `hwd_heatstress_trend_p` | Statistical significance (p-value) of the trend |
| `hwd_maxtemp_never_defined`, `hwd_heatindex_never_defined`, `hwd_heatstress_never_defined` | Whether the measure could never be calculated (to confirm) |
| `gehe_wbgt28_days_mean`, `gehe_wbgt30_days_mean`, `gehe_wbgt32_days_mean` | NASA: average days per year above 28, 30 and 32°C WBGT, 1983-2016 |
| `gehe_wbgt28_days_change`, `gehe_wbgt30_days_change`, `gehe_wbgt32_days_change` | Change in those days over the period |
| `gehe_wbgt28_trend_days_per_yr`, `gehe_wbgt30_trend_days_per_yr`, `gehe_wbgt32_trend_days_per_yr` | Trend, in days per year |
| `gehe_coverage_frac` | Share of the tract covered by the NASA data |
| `uhe_city_name`, `uhe_city_country`, `uhe_overlap_frac` | City matched to the tract in the urban heat data, and share of overlap |
| `uhe_wbgtmax28_days_per_yr`, `uhe_wbgtmax30_days_per_yr` | Urban heat data: days per year above 28 and 30°C WBGT |
| `uhe_himax461_days_per_yr` | Days per year with the heat index above 46.1°C (to confirm) |
| `epht_covered`, `epht_threshold`, `epht_metric`, `epht_year_min`, `epht_year_max`, `cdcw_covered`, `cdcw_grain`, `cdcw_window_start`, `cdcw_window_end`, `gehe_covered`, `gehe_record_start`, `gehe_record_end`, `uhe_covered` | Availability flags, methods and dates covered |

### Wildfire risk: modelled (33)

| Column | Description |
|---|---|
| `usfs_BP_mean` | Yearly probability of burning |
| `usfs_CFL_mean` | Expected flame length if a fire occurs, in feet |
| `usfs_FLEP4_mean`, `usfs_FLEP8_mean` | Probability of flames over 4 and 8 feet if a fire occurs |
| `usfs_CRPS_mean` | Risk to a typical structure if a fire occurs |
| `usfs_RPS_mean` | Overall risk to a typical structure, including the chance of fire |
| `usfs_WHP_mean` | Wildfire hazard potential index |
| `usfs_Exposure_mean` | Exposure of buildings to wildfire, 0 (none) to 1 (direct) |
| `usfs_CWiRRZ_majority_label`, `usfs_CWiRRZ_majority_zone4_label` | Most common wildfire risk reduction zone, in detailed and grouped form |
| `usfs_HUExposure_mean`, `usfs_HUImpact_mean`, `usfs_HURisk_mean` | Expected exposure, impact and risk to housing units |
| `usfs_BuildingCount_sum`, `usfs_BuildingCover_mean`, `usfs_BuildingDensity_mean` | Building count, percentage of land covered, and density |
| `usfs_HUCount_sum`, `usfs_HUDen_mean` | Housing unit count and density |
| `usfs_PopCount_sum`, `usfs_PopDen_mean` | Population count and density |
| `carbonplan_bp_2011_mean`, `carbonplan_bp_2011_median`, `carbonplan_bp_2047_mean` | Yearly burn probability at buildings, for about 2011 and 2047 climate |
| `carbonplan_crps_mean` | Risk to a structure if a fire occurs |
| `carbonplan_rps_2011_mean`, `carbonplan_rps_2011_median`, `carbonplan_rps_2047_mean` | Overall risk to a structure, for about 2011 and 2047 climate |
| `carbonplan_buildings` | Number of buildings in the CarbonPlan data |
| `usfs_covered`, `usfs_edition`, `usfs_extent`, `carbonplan_covered`, `carbonplan_version` | Availability flags and versions |

### Wildfire history: recorded fires (52)

| Column | Description |
|---|---|
| `usgs_wildland_fire_burned_pct_area`, `usgs_wildfire_burned_pct_area`, `usgs_prescribed_burned_pct_area` | Percentage of the tract ever burned: any fire, wildfire, planned burn |
| `usgs_wildfire_pct_area_2plus` | Percentage burned by wildfire at least twice |
| `usgs_wildfire_return_interval_years`, `usgs_wildfire_fires_per_burned_pixel` | Average years between fires, and fires per burned location |
| `usgs_first_year_burned`, `usgs_last_year_burned`, `usgs_years_since_last_fire`, `usgs_wildfire_ever` | First and last fire years, years since (to 2020), and whether any occurred |
| `mtbs_wildfire_burned_pct_land`, `mtbs_wildfire_burned_km2` | Large wildfires, 1984-2023: total burned as a percentage of land and in km². Repeat fires add up, so it can exceed 100% |
| `mtbs_wildfire_fires`, `mtbs_wildfire_last_year`, `mtbs_wildfire_ever`, `mtbs_years_since_wildfire` | Count, last year, whether any occurred, and years since (to 2023) |
| `mtbs_prescribed_burned_pct_land` | Percentage of land burned by planned fires |
| `nifc_wildfire_burned_pct_land`, `nifc_wildfire_burned_km2` | Same measures from NIFC fire perimeters, 1984-2025; can also exceed 100% |
| `nifc_wildfire_fires`, `nifc_wildfire_last_year`, `nifc_wildfire_ever`, `nifc_years_since_wildfire` | Count, last year, whether any occurred, and years since (to 2025) |
| `nifc_prescribed_burned_pct_land` | Percentage of land burned by planned fires |
| `nifc_wildfire_fires_history`, `nifc_wildfire_fires_wfigs` | Fire counts from the two NIFC source files |
| `fod_fires`, `fod_human_fires`, `fod_natural_fires`, `fod_large_fires`, `fod_ever` | Fires started in the tract, 1992-2020: total, human-caused, natural, large, and whether any |
| `fod_acres_ignited`, `fod_largest_fire_acres` | Acres burned by those fires, and the largest |
| `fod_ignition_density` | Fires started per unit of area (unit to confirm) |
| `fod_human_share`, `fod_human_share_classified`, `fod_cause_unknown_share` | Share caused by people, the same among fires with a known cause, and share with unknown cause |
| `fod_last_fire_year` | Year of the latest fire |
| `usgs_covered`, `usgs_record_start`, `usgs_record_end`, `mtbs_covered`, `mtbs_year_min`, `mtbs_year_max`, `mtbs_size_threshold`, `nifc_covered`, `nifc_year_min`, `nifc_year_max`, `fod_covered`, `fod_year_min`, `fod_year_max`, `fod_edition` | Availability flags, dates and versions |

### Weather stations: NOAA GHCN (11)

| Column | Description |
|---|---|
| `ghcn_stations_in_tract`, `ghcn_temp_stations_in_tract` | Stations in the tract: any, and temperature |
| `ghcn_any_nearest_km`, `ghcn_temp_nearest_km`, `ghcn_prcp_nearest_km` | Distance to the nearest station: any, temperature, rainfall |
| `ghcn_any_within_25km`, `ghcn_temp_within_25km` | Stations within 25 km |
| `ghcn_anchor_unreliable` | Flag that the station distances may be unreliable for the tract (to confirm) |
| `ghcn_covered`, `ghcn_year_min`, `ghcn_year_max` | Availability flag and dates covered |

## 4. ACS housing table

| Column | Description |
|---|---|
| `GEOID`, `STATEFP`, `COUNTYFP`, `TRACTCE` | Tract, state and county IDs |
| `housing_units` | Total housing units (Census ACS 2020-2024, table B25001). An apartment block counts as many units but one building |
| `bbox`, `geometry` | Bounding box and shape of the tract |

## 5. Overture map layers

One row per map feature, from release `2026-08-19.0`. These have no `GEOID`, so features must be matched to tracts by location. Only the most useful columns are listed.

| Layer | Column | Description |
|---|---|---|
| All | `id`, `geometry`, `bbox` | Feature ID, shape and bounding box |
| All | `sources` | Which upstream datasets supplied the feature, such as OpenStreetMap |
| `buildings` | `class`, `subtype` | Type of building |
| `buildings` | `height`, `num_floors` | Height and number of floors |
| `roads` | `class` | Road type, from motorway to residential. Excludes service roads and paths |
| `pois` | `categories`, `basic_category` | Type of place, such as `fire_department` |
| `pois` | `confidence` | Likelihood that the place exists, 0 to 1 |
| `pois` | `operating_status` | Whether the place is open |
| `rail`, `infrastructure` | `class`, `subtype` | Rail type; transit stops and airports |

### Files we derived from Overture

| File | Script | Contents |
|---|---|---|
| `amlai_outputs/overture_tract_features.csv` | First notebook, section 2 | Overture counts per tract, four regions. Its fire, EMS and school columns use loose name matching, so do not use them |
| `outputs/overture_features_eastern-wa.csv` | `scripts/overture_features.py` | Building, named-road and place totals per tract, Eastern Washington |
| `outputs/facility_points.csv` | `scripts/facility_features.py` | One row per facility: `type`, `GEOID` of its tract, `x` and `y` in km (EPSG:5070), `region`. 24,854 schools, 3,641 fire stations and 837 EMS sites, using the exact categories in the dataset README |
| `outputs/tract_points.csv` | `scripts/facility_features.py` | A point inside each tract, `x` and `y` in km, for measuring distance |

## 6. Data quality notes

- **Blank does not mean zero.** The `*_covered` columns show where a source has no data.
- **Blank because no fire occurred:** "last year", "years since" and similar fire columns are 58% to 96% blank, depending on the region. The `fod_` share and size columns are 3% to 63% blank for the same reason.
- **Urban heat (`uhe_`) covers only matched cities:** 31% to 58% blank by region.
- **Social vulnerability** scores are blank for up to 2% of tracts in a region.
- **County-level columns:** `rucc_`, `nchs_` and `hwd_` values are the same for every tract in a county.
- **Constant columns** such as years, versions and `frac_inside_aoi` carry no information for a model.
- **Building and housing counts** (`usfs_Building*`, `usfs_HU*`, `carbonplan_buildings`) are supplied, but their original source is not stated. They may resemble the banned Microsoft data, so confirm before using them in the scored model.
