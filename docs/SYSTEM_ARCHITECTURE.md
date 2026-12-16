# System Architecture

QuantLab is a **modular monolith**: one Django project, independent Python engine packages, and
application domains that consume them.

## Layers

| Layer | Contents | Rule |
|---|---|---|
| Presentation | Django templates, components, static assets, Plotly output | No mathematical business logic |
| Application | Services orchestrating use cases | Views never compute; services never render |
| Domain & computational | `engines/` packages | No Django, no assets, generic numeric input |
| Domain application | `domains/finance/` services | Uses engines; owns finance rules |
| Data & integration | Provider adapters, importers, dataset service | Provider quirks stay in adapters |
| Persistence | Sqlite metadata + Parquet/NumPy artifacts + report files | No huge arrays in relational JSON |
| Infrastructure | Settings, env, logging, jobs, security, testing, backups | Cross-cutting |

## Request lifecycle

1. Template submits a form or fetch request.
2. Django view validates the HTTP request and permissions only.
3. Application service coordinates the use case.
4. Dataset service loads a generic frame; engines compute; domain logic interprets.
5. Result service persists metadata/artifacts and returns a structured result.
6. View renders a template (or chart JSON), never performing the calculation.

## Dependency direction

```
Template / View / API
        |
        v
Application service (apps/... or domains/finance/services)
        |
        v
Engine (engines/...)  <-- no Django, no assets, generic arrays/frames
        |
        v
NumPy / SciPy / Pandas / Statsmodels
```

An **import guard test** enforces that `engines/` never imports `django`, `apps`, `domains` or
`integrations`.

## Runtime topology

```
Browser (127.0.0.1:8000)
   |
Django dev server: templates, views, services, engines, domain
   |
   +-- Sqlite: users, workspaces, datasets, experiments, finance metadata
   +-- local_data/: Parquet datasets, feature sets, experiment artifacts, models, reports
   +-- media/: uploaded originals
   +-- External APIs (optional): CoinGecko
   +-- Background worker (later): Celery/Redis behind the JobService contract
```

## Boundary summary

- `apps/` may import `engines/`, `domains/`, `integrations/`.
- `domains/finance/` may import `engines/` and `integrations/`; may use Django models at its edge.
- `integrations/` must not import `domains/` or `apps/`.
- `engines/` must not import Django, apps, domains or integrations.
- `templates/` contain presentation only.
