#!/usr/bin/env bash
# Deploy the Hydra website and its small form backend to the existing Cloud Run service.
# Run once on a new machine: gcloud auth login
set -euo pipefail

PROJECT="nexus-501421"
REGION="us-central1"
SERVICE="radiant-nexus-site"
# Cloudflare Turnstile bot check on the forms. The site key is public; the secret key lives in
# Secret Manager as turnstile-secret-key. Until both exist the forms run without the check.
TURNSTILE_SITE_KEY="0x4AAAAAAGVeWdPUJ_RHow2B"

# The pages must not go live before the company is incorporated and its details are filled in.
if grep -rql "INCORPORATION-DETAILS-PENDING" public-site; then
  echo "Not deploying: fill in site-src/company.py from the certificate of incorporation, then run python3 site-src/build_site.py" >&2
  exit 1
fi

# Act 843, section 53: no personal data through the forms before we are registered. Fill in DPC_NUMBER, or pause the forms.
if grep -rql "DATA-PROTECTION-REGISTRATION-PENDING" public-site; then
  echo "Not deploying: the forms are on and there is no Data Protection Commission number in site-src/company.py" >&2
  exit 1
fi
FORMS=false; grep -q 'id="contact-form"' public-site/pages/contact.html && FORMS=true
EARLY=false; grep -q 'id="early-access-form"' public-site/waitlist/index.html && EARLY=true
PILOT=false; grep -q 'id="pilot-form"' public-site/pilot/axis-sprint/index.html && PILOT=true

gcloud config set project "$PROJECT"

EXTRA_ENV=""; EXTRA_SECRETS=""
if [ -n "$TURNSTILE_SITE_KEY" ] && gcloud secrets describe turnstile-secret-key --project "$PROJECT" >/dev/null 2>&1; then
  EXTRA_ENV=";TURNSTILE_SITE_KEY=$TURNSTILE_SITE_KEY"; EXTRA_SECRETS=",TURNSTILE_SECRET_KEY=turnstile-secret-key:latest"
  echo "Turnstile bot check: on"
else
  echo "Turnstile bot check: OFF (set TURNSTILE_SITE_KEY above and create the turnstile-secret-key secret)"
fi

# Build & deploy from source (Cloud Build handles the Dockerfile above)
gcloud run deploy "$SERVICE" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --max-instances 3 \
  --set-env-vars "^;^NODE_ENV=production;ALLOWED_ORIGINS=https://radiantinnovatech.com,https://www.radiantinnovatech.com;DATA_STORE=firestore;FIRESTORE_DATABASE=radiant-site;ADMIN_EMAILS=samuelmaclar@radiantinnovatech.com,christiandwamena@radiantinnovatech.com;EARLY_ACCESS_ENABLED=$EARLY;FORMS_ENABLED=$FORMS;PILOT_FORM_ENABLED=$PILOT$EXTRA_ENV" \
  --set-secrets "JWT_SECRET=jwt-secret:latest,BREVO_API_KEY=brevo-api-key:latest$EXTRA_SECRETS"

# The custom domain is already mapped. Do not recreate the mapping during a release.
