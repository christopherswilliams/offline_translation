# Architecture and data integrity

## Boundaries

Frappe integration, processing, persistence, and model execution are separate layers. Provider code is constrained to `providers/`; Frappe ORM code is constrained primarily to services and tasks. Core processors and routing are testable without Frappe.

`TranslationProvider` exposes supported pairs and translation. `TranslationRouter` prefers a direct pair and can select a configured pivot or another available two-hop route. Routing is bounded to avoid surprising quality degradation.

## Translation lifecycle

1. The API obtains the source document and checks read permission.
2. Configuration is resolved and requested fields are allowlisted.
3. A deterministic translation identity is derived from document, optional child row, field, and target.
4. Source content and its normalized SHA-256 are stored in a pending record.
5. A Frappe job starts an auditable `Translation Job` attempt.
6. The worker reloads the source and checks the hash immediately before execution.
7. The processor protects placeholders and, for HTML, translates visible text nodes only.
8. The provider executes each route segment.
9. Placeholder and HTML checks must pass before translated content is saved.
10. The record becomes Completed or Needs Review; any exception becomes Failed without changing the source.

On source edits, requests mark the corresponding record Outdated before replacement. A daily maintenance check also marks completed records whose hashes no longer match.

## Security

A translation is not an independent access grant. API reads first check permission on the referenced document. `Document Translation` additionally has a permission hook. Translation configuration and provider selection require dedicated roles. Provider names come from a local allowlist rather than arbitrary imports.

Queue workers use `ignore_permissions` only for translation-owned audit/storage records after the initiating source permission check. Automatic event requests execute in the saving user's context.

## Privacy

The shipped provider is local Argos. It performs no model downloads. Automatic detection uses the local `langdetect` package. There is no external HTTP provider or cloud fallback. Additions should preserve explicit provider attribution and enforce `offline_only`.
