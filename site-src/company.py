"""The company's registered details. Fill these in from the certificate of incorporation, then rebuild.
The pages already say we are incorporated (Samuel, 25 December 2026: papers filed, and this version goes
live only once incorporation is done). Until all three are filled, every page that says so carries a hidden marker,
scripts/check-site.js reports it, and deploy-gcp.sh refuses to run."""
NAME = "Hydra AI SOC"  # as filed (Samuel, 25 December 2026); check it, and any ending such as LTD, against the certificate
NUMBER = ""   # the company registration number
ADDRESS = ""  # the registered office address

# The first line of the privacy notice and the terms. On launch day, put the date here: "Effective 5 January 2027."
LEGAL_EFFECTIVE = "Effective from the day this version is published on our website."

DONE = bool(NAME and NUMBER and ADDRESS)
MARKER = "INCORPORATION-DETAILS-PENDING"
DETAILS = f" Company number: {NUMBER}. Registered office: {ADDRESS}." if DONE else ""
