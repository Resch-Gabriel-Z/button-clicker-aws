#!/usr/bin/env bash

set -euo pipefail

STACK_NAME="${1:-button-clicker-aws}"
FRONTEND_DIR="frontend"
CONFIG_FILE="$FRONTEND_DIR/config.js"
INDEX_FILE="$FRONTEND_DIR/index.html"

if [ ! -f "$CONFIG_FILE" ]; then
  echo "Missing $CONFIG_FILE" >&2
  echo "Create it from frontend/config.example.js or run ./scripts/write_frontend_config.sh first." >&2
  exit 1
fi

BUCKET_NAME="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='FrontendBucketName'].OutputValue" \
  --output text)"

if [ -z "$BUCKET_NAME" ] || [ "$BUCKET_NAME" = "None" ]; then
  echo "Could not find FrontendBucketName for stack: $STACK_NAME" >&2
  exit 1
fi

aws s3 cp "$INDEX_FILE" "s3://$BUCKET_NAME/index.html" \
  --content-type "text/html" \
  --cache-control "no-cache"

aws s3 cp "$CONFIG_FILE" "s3://$BUCKET_NAME/config.js" \
  --content-type "application/javascript" \
  --cache-control "no-cache"

WEBSITE_URL="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='FrontendWebsiteUrl'].OutputValue" \
  --output text)"

echo "Uploaded frontend files to s3://$BUCKET_NAME"
if [ -n "$WEBSITE_URL" ] && [ "$WEBSITE_URL" != "None" ]; then
  echo "Website URL: $WEBSITE_URL"
fi
