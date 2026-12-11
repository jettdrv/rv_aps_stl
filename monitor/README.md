# Monitor

Scripts and modules for generating execution traces, running STL runtime verification, and aggregating clinical eCFR metrics.

## Files
- `generate_traces.sh`: generates execution traces for the entire patient cohort.
- `event_generator.py`: converts simulator CSV logs into structured event traces (including derived signals and alarms).
- `monitor.py` & `monitor.sh`: runs the STL monitor over the generated traces using the specifications and patient-specific parameters.
- `specifications.csv`: definitions/thresholds of the formal specifications.
- `ecfr_aggregate.py`: aggregates eCFR results across patients.