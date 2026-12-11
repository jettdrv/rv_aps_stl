# Runtime Verification of an Artificial Pancreas System (APS)

Runtime verification of hybrid closed-loop Artificial Pancreas Systems using Signal Temporal Logic (STL) with RTAMT and SimGlucose.

## Repository Structure
- `/controller`: custom controller and Low Glucose Suspend (LGS) extensions for SimGlucose.
- `/monitor`: trace generation, event generation, STL monitoring, and eCFR / 95% Wilson lower confidence bound analysis scripts.
- `/experiments`: experiments runs across the virtual patient cohorts.
- `/docs`:formal STL specification definitions and thresholds.

## License
This project is released under the MIT License (see `LICENCE`).