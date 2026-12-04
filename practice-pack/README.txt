Release Decision Intelligence for AI Systems | Practice pack, first edition
All identifiers, responses, scores, user sessions and observations in this practice
pack are fictional teaching fixtures. No credentials, model or network are needed.

Extract the ZIP into a folder. With Python 3.10+ run one of:
  python labs.py recovery
  python labs.py risk
  python labs.py risk --threshold 0.80
  python labs.py privacy
  python labs.py invoices
  python labs.py pairs
  python labs.py locales
  python labs.py canary
  python labs.py membership
  python labs.py extraction
  python labs.py watermark
  python labs.py deepfake
  python labs.py supplychain
  python labs.py explain

Open recovery.html locally to practise the correction, handover and stop tasks.
It sends nothing and makes no changes to any order. Use the reader's own browser
and assistive technology when assessing that experience. The CSV sessions are
illustrative examples, not observations of that page or of real people.

The invoices directory contains six image-only synthetic PDFs for the vision
exercise. For real model evaluation, use the same task and enter the observed
action, cents and page into a fresh copy of data/invoice_results.csv. The script
only scores supplied observations. The rest of the CSVs work the same way.
Before deciding, the canary and deepfake labs compare their data with independent
manifests (data/canary_manifest_*.csv, data/deepfake_manifest.csv) that list every
required observation. A missing or duplicated row, an unexpected row or a zero
denominator gives INSUFFICIENT EVIDENCE, and the lab holds exposure, keeps the
incident open or treats the detector as a risk signal only. Regression tests:
  python tests/test_missing_evidence.py
canary.csv contains cumulative early and decision snapshots and a separate
recovery window: never add the first two snapshots together. routing.csv holds
the observation for the recovery window. The canary lab replays data offline.
Chapters 38 and 39 (Part XI): membership.csv holds model scores for training
members and held-out non-members; extraction.csv holds a red team's surrogate
agreement at several query budgets; watermark.csv, credentials.csv and
deepfake.csv hold detection and false-positive counts; models.csv (Chapter 40)
holds three candidate models' provenance checks; explanations.csv (Chapter 41)
holds two explainers' outputs. All are fictional.
This pack covers the Part X and XI exercises and the CI examples. Every file is also printed in Appendix G.

Chapter 37. Testing AI Robotics and Autonomous Systems
Run python robotics_lab.py and python robotics_lab.py --policy range-only.
Use --trace delayed.csv --case delayed for a tick-level trace.
Add --gate for a nonzero exit status on any failed scenario.
The simulation uses fictional parameters and requires no hardware or third-party packages.

Chapters 2 and 18: open ci/ci-example.md and run python ci/demo_gate.py.
