# Offline Translation for Frappe

A privacy-first, provider-neutral content translation application for **Frappe v16 and v17**. It translates values stored in configured document fields—not Frappe UI labels—and stores translations separately from source documents.

## MVP capabilities

- Generic DocType and custom-field configuration
- Local provider interface with a lazy-loaded Argos Translate adapter
- Automatic offline language detection (optional `langdetect` dependency)
- Direct and two-hop/pivot translation routing over installed models
- Separate `Document Translation` records with SHA-256 source versioning
- Safe placeholder protection for Jinja, Python format, and printf tokens
- HTML text-node translation while preserving tags, attributes, links, and literal blocks
- Manual form actions and whitelisted document/field/text APIs
- background jobs, retries, job audit records, and stale-source checks
- Optional review and approval flow
- Source-document permission checks and dedicated translation roles
- Automatic On Save / On Submit policies

No model is downloaded during a translation request. No cloud fallback is implemented. `offline_only` defaults to enabled.

## Installation

From a Frappe bench using Python 3.10 or newer:

```bash
bench get-app https://github.com/christopherswilliams/offline_translation
bench --site your-site install-app offline_translation
```

Install the desired local runtime into the bench environment:

```bash
./env/bin/pip install 'offline-translation[argos,detection]'
```

Install Argos language packages through a controlled administrative process. The app only reports and uses packages already installed on the server. Restart workers after changing packages.

## Configuration

1. Grant **Translation Administrator** to the responsible administrator.
2. Open **Translation Settings** and select a local provider, default targets, pivot policy, and retry policy.
3. Create a **Translation DocType Configuration**:
   - choose any non-child DocType;
   - select source-language mode (`Automatic`, `Global Default`, `Fixed`, or `Document Field`);
   - add eligible text fields;
   - optionally set per-DocType target languages and automation policy.
4. Assign operational roles as appropriate:
   - Translation User: request and view;
   - Translation Editor: edit translated content;
   - Translation Reviewer: approve translated content;
   - Translation Manager: jobs, retries, and records;
   - Translation Administrator: provider and DocType configuration.
5. Open a configured document and use **Translation → Translate Document**.

Automatic detection requires `langdetect`; production workflows can instead configure a fixed language or a language field such as `doc.language`.

## API

### Queue a document

```http
POST /api/method/offline_translation.api.translation.translate_document
Content-Type: application/json

{
  "doctype": "Item",
  "name": "ITEM-0001",
  "target_languages": ["bg", "de"],
  "fields": ["description"],
  "background": 1
}
```

### Retrieve a current translation

```http
GET /api/method/offline_translation.api.translation.get_translation?doctype=Item&name=ITEM-0001&fieldname=description&target_language=bg
```

A completed record is returned only when its source hash matches the current field value, unless `include_outdated=1` is explicitly supplied.

Other endpoints include `translate_text`, `translate_field`, `get_document_translations`, `retranslate`, `approve_translation`, `get_available_languages`, and `get_supported_language_pairs`.

## Architecture

```text
Frappe event / API / form action
            │
            ▼
    TranslationManager
      ├── LanguageDetector
      ├── TranslationRouter
      ├── ContentProcessor
      ├── TranslationProvider
      └── TranslationRepository
            │
            ▼
 Argos (local installed models)
```

Provider imports are lazy so heavy ML dependencies are not loaded by web workers that do not translate. `TranslationProvider` can be implemented and registered for a local CTranslate2 service or another offline engine without changing document integration.

See [Architecture](docs/architecture.md), [Deployment](docs/deployment.md), and [Provider Development](docs/providers.md).

## Development

Core tests do not require Frappe or translation models:

```bash
python -m pip install -e '.[dev]'
pytest
ruff check offline_translation
```

Frappe integration tests should run in a v16/v17 bench site. This repository intentionally does not vendor Frappe, Argos, or language model artifacts.

## Current scope

The first implementation covers parent-document fields. Child-table identity columns are present in storage for forward compatibility, but generic child-table extraction is not yet enabled. Translation memory, glossary enforcement, dedicated model-service management, and automatic user-language field replacement remain planned follow-up features. Original content is never overwritten.

## License

MIT
