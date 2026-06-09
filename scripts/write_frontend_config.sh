#!/usr/bin/env bash

set -euo pipefail

STACK_NAME="${1:-button-clicker-aws}"
OUTPUT_FILE="frontend/config.js"

API_URL="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='ClickApiUrl'].OutputValue" \
  --output text)"

if [ -z "$API_URL" ] || [ "$API_URL" = "None" ]; then
  echo "Could not find ClickApiUrl for stack: $STACK_NAME" >&2
  exit 1
fi

cat > "$OUTPUT_FILE" <<EOF
window.APP_CONFIG = {
  API_URL: "$API_URL",
};
EOF

echo "Wrote $OUTPUT_FILE"
