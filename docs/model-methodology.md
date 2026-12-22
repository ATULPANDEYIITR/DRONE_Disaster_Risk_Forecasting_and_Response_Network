# Risk scoring methodology

## Purpose

The initial engine provides a reproducible scoring baseline for software development and scenario
exploration. It is not a trained model, a calibrated probability of loss, or a substitute for an
agency's approved hazard methodology.

## Inputs

Each observation supplies hazard intensity (\`severity\`), exposed people/assets (\`exposure\`), local
vulnerability (\`vulnerability\`), a directional trend (\`trend_per_24h\`), a data confidence indicator,
and a forecast horizon. Each score input is bounded from 0 to 10; confidence is bounded from 0 to 1.
The trend is a caller-supplied change in score points per 24 hours.

## Formula

\`baseline = 100 * (0.50 * severity/10 + 0.30 * exposure/10 + 0.20 * vulnerability/10)\`

\`expected_change = trend_per_24h * forecast_hours / 24\`

\`forecast_score = clamp(baseline + expected_change, 0, 100)\`

Risk bands are low [0,20), moderate [20,40), high [40,60), very high [60,80), and critical
[80,100]. The confidence value is surfaced as metadata; it does not artificially increase or
reduce the score. Advisory messages flag low confidence and large directional changes.

## Drone allocation

Tasks are sorted by a transparent priority score: 80% supplied risk score and 20% capped people at
risk. The planner considers available drones only, rejects payload or wind-limit violations, and
estimates round-trip battery use with a simple payload factor. It preserves the configured landing
battery reserve and assigns each drone at most once per request. The output is a planning proposal,
not a route or flight authorization.

## Validation required before operational use

Define hazard-specific and geography-specific indicators with domain experts; obtain provenance-
tracked historical observations; separate calibration and test periods; evaluate event-level
sensitivity, false-alarm rates, lead time, and subgroup performance; assess missing-data behavior and
uncertainty; perform prospective shadow evaluation; and secure approval from the responsible
emergency-management and aviation authorities. Never use this baseline alone for dispatch decisions.
