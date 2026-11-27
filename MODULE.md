# MODULE.md — stapel-hubspot

## Provider `hubspot`
Fields: `access_token` (secret); `portal_id`, `ui_domain` are filled by a check. Run a check once so links are matched to the account.

## HTTP
`POST /hubspot/api/v1/connections/<id>/record` `{link}` — needs permission to use.

A record is looked up only after a check has learned the account id.

## Unverified against a live account
The note association type ids (contact 202, company 190, deal 214) follow HubSpot's documentation and have not been read back from a real portal.
