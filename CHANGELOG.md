# Changelog

## v1.0.0

Final release of the `button-clicker-aws` learning project.

- Created the initial AWS SAM project skeleton and repo structure.
- Added Lambda request parsing and validation for `button_id` and optional `timestamp`.
- Added DynamoDB write support using `click_id` as the primary key field.
- Documented and prepared the first backend deployment smoke test.
- Connected the browser frontend to the deployed API with `fetch`.
- Separated frontend deployment config into committed example config and ignored local config.
- Polished the frontend UI and prepared S3 static website hosting.
- Added release documentation, evidence checklist, helper scripts, and final repository cleanup for `v1.0.0`.
