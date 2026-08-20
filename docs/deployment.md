# Production deployment

## Small installations: embedded Argos

Install Argos and only the needed model packages in the bench virtual environment. Translation jobs use ordinary Frappe queues. Route resource-heavy configurations to `long` using Low priority and size workers based on model RAM use.

Operational requirements:

- keep model packages outside Git and back them up according to their installer;
- restart workers after package changes;
- constrain worker memory at the process/container level;
- monitor `Translation Job`, failed records, worker timeouts, and queue depth;
- test representative HTML and template content before enabling On Save automation;
- keep external network egress disabled where privacy policy requires it.

## Medium/large installations

Implement a provider backed by a private CTranslate2/Marian service and register it at process startup. The service should be reachable only over localhost or a private network, authenticate Frappe workers, impose payload/time limits, and expose model health separately. The provider must not retry through a public endpoint.

Use dedicated Frappe workers for translation queues when model memory or GPU ownership needs isolation. Model installation should be an explicit deployment operation, never a request-time side effect.

## Upgrade procedure

1. Back up the site database.
2. Stop or drain translation workers.
3. Update the app and run `bench --site SITE migrate`.
4. Run core and site integration tests.
5. Verify installed pairs with `get_supported_language_pairs`.
6. Restart web, scheduler, and workers.
