# Privacy

Effective 22 December 2026 · Maintained by Manoj Ganapathi

## Community and text editions

The community package contains seven skills and four optional local scripts, a dashboard renderer, a census of reviewer lists, a tripwire check and a surprise review. At your request the assistant can create JSON snapshots. The renderer reads the specified snapshots and writes a new HTML dashboard with local search, filters and scheduled follow-up dates. The page uses the snapshot date. No background reminders or calendar events are created. The census, tripwire and surprise review scripts read the JSON files you name, print a summary and write an HTML page only if you name one. All of these files can contain the full history in plain text. None of the scripts makes network calls. Use roles instead of names in reviewer lists and forecasts. Choose a private folder, review sync settings and remove files and backups yourself when no longer needed. Uninstalling leaves those files in place. The publisher operates no backend for the skill. The skill has no telemetry, account system or tracking code. The publisher receives, retains and shares no chat content or personal information through the skill. There is no publisher-side chat record to delete.

The text editions include no scripts. Keep a private copy if you need a later review.

## Optional connection

Check the server URL and operator before use. The local preview points to your own machine. No publisher-hosted journal is included. The configured operator receives tool arguments and connection metadata. Calculations do not persist inputs in the application. Use anonymous labels and aggregates. Proxies and hosting providers can have separate logs.

For the [local process](server/README.md#private-process-without-hosting), private history is opt-in. Records and the key live in separate owner-only files on the same computer. Other clients or processes using your operating system account can access them. The process opens no listener. Returned results enter your assistant conversation.

If a remote operator enables private history, signing in sends credentials to the identity provider. The server validates access tokens and derives an account identifier from the issuer and subject. It looks up public signing keys from that provider. It stores approved records and review history encrypted on disk, with a pseudonymous owner hash, record ID and expiry visible to the database. The operator controls the key and can access the data. Records returned to the assistant enter your conversation.

The default lifetime is 365 days from creation, configurable by the operator. Updates preserve the original expiry. Reads exclude expired records. The server purges expired rows at startup and hourly while running. Use `export_records` to retrieve every page, then `delete_record` to delete individual records with confirmation. Other records, historical references, chat copies, exports and backups can remain. Disconnecting leaves records in place. Check the operator's backup retention and support procedure before saving anything. Never submit private records through public issues.

## Other services

Your assistant processes your prompts and may use tools and data sources you have enabled. The assistant provider and any connected services apply their own permissions, retention periods and privacy policies. Review those settings, ask for a supplied-text-only analysis when appropriate, remove sensitive details before use and uninstall the plugin to stop using it.

A separate service hosts the source and support forum. Public contributions can expose your profile, comments and attachments to anyone for as long as they remain published. Use fictional examples. You can edit or delete your comments through that service. See [its privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) and [security reporting](SECURITY.md).
