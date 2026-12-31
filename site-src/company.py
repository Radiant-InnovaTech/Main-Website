"""Facts that decide what the pages may say. Fill these in from the official papers, then rebuild.
Until NUMBER and ADDRESS are filled, every page says the company is still being registered. Until DPC_NUMBER is filled, the
pages with forms are marked. scripts/check-site.js reports what is missing and deploy-gcp.sh refuses to run."""
NAME = "Hydra AI SOC Limited Company"  # as on the filed forms (Samuel, 25 December 2026); check against the certificate
NUMBER = ""   # the company registration number, from the certificate
ADDRESS = ""  # the registered office address
DPC_NUMBER = ""  # the Data Protection Commission registration number. Act 843, section 53: no processing before it
REVIEWED = "Last reviewed: 31 December 2026 by Samuel Maclar."  # change only after a real review

# The first line of the privacy notice and the terms. On launch day, put the date here: "Effective 5 January 2027."
LEGAL_EFFECTIVE = "Effective from the day this version is published on our website."

# Launch decisions by Samuel, 31 December 2026. The site goes live before the certificate arrives (approved, certificate
# expected in about 10 days), so the pages keep saying the company is being registered. The forms are on without a Data
# Protection Commission number: Samuel says our lawyer confirmed it is not needed yet for what the forms collect.
# Either one set to False brings back the marker that stops deploy-gcp.sh.
LAUNCH_BEFORE_CERTIFICATE = True
FORMS_BEFORE_DPC = True

DONE = bool(NAME and NUMBER and ADDRESS)
MARKER = "INCORPORATION-DETAILS-PENDING"
DPC_MARKER = "DATA-PROTECTION-REGISTRATION-PENDING"
LEGAL = NAME if DONE else "Hydra"  # who the pages say we are
DETAILS = f" Company number: {NUMBER}. Registered office: {ADDRESS}." if DONE else ""
STATUS = "we are incorporated in Ghana." if DONE else "our company is being registered in Ghana."
STEP = " We are incorporated in Ghana, and this is one of our next steps." if DONE else ""
INTRO = f"{NAME} is the company behind Hydra. It is incorporated in Ghana and based in Accra." if DONE else "Hydra is based in Accra. Our company is being registered in Ghana, and we will give its registered name and number here once that is complete."
