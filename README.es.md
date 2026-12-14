# EnterpriseFlow — ERP Integration & Business Data Platform

[English](README.md) · **Español**

[![Estado de la integración continua en main](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/workflows/validate.yml/badge.svg?branch=main&event=push)](https://github.com/angel-wm/EnterpriseFlow-ERP-Integration-Business-Data-Platform/actions/workflows/validate.yml?query=branch%3Amain+event%3Apush) [![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](docs/release.md#reproduce-the-pilot)

EnterpriseFlow sigue las operaciones de una distribuidora ficticia, desde las compras y las entregas en Odoo hasta el almacén analítico en PostgreSQL y los informes de Power BI.

**Estado: terminado y publicado.** El propietario aprobó la entrega de la fase 8 el 5 de diciembre de 2026, tras conciliar los 24 meses de datos sintéticos entre Odoo, PostgreSQL, dbt y Power BI. Consulta las [cinco páginas del informe](bi/README.md#portfolio-report-pages), la [guía de entrega](docs/release.md) y los [resultados de la validación](docs/validation/phase-8.md).

## Historial del portafolio

La distribuidora procesó 2.700 pedidos de compra y 2.361 pedidos de venta en seis almacenes entre diciembre de 2024 y noviembre de 2026. Las recepciones y los despachos parciales dieron lugar a tasas del 94,64 % y del 93,13 %, respectivamente. El informe recoge pedidos de 585 clientes y movimientos de los 1.500 productos del catálogo.

## Qué cubre el piloto

- Configurar y operar Odoo Community en local para compras, inventario, ventas, CRM y los flujos de facturación incluidos en el piloto.
- Desarrollar un módulo de Odoo para exigir la justificación de compras e integrar el ERP mediante su API.
- Cargar un almacén analítico independiente en PostgreSQL, modelar los datos con dbt y validar el informe en Power BI.

En el piloto reproducido desde cero se recibieron 10 unidades, se entregaron 2 unidades netas y quedaron 8 en stock. La factura de proveedor por 955,62 USD y el total neto de clientes de 256,80 USD coincidieron en el ERP, el almacén y el informe.

## Por dónde empezar

El [mapa del repositorio](REPO_CONTEXT.md) indica qué documentos consultar según la tarea. Las guías técnicas y los resultados detallados están en inglés.

- [Estado actual](CURRENT_STATE.md) — progreso confirmado, aprobaciones y trabajo pendiente.
- [Reglas de trabajo](AGENTS.md) — normas de documentación y desarrollo.
- [Tablero de Jira](https://angel231995.atlassian.net/browse/EFLOW) — épicas, tareas y subtareas. Requiere acceso al espacio de trabajo.
- [Especificación del proyecto](PROJECT_SPEC.md) — alcance y requisitos aprobados.
- [Arquitectura](ARCHITECTURE.md) — diseño, pruebas de viabilidad y opciones de ejecución.
- [Hoja de ruta](ROADMAP.md) — secuencia de fases, criterios de aprobación y próximos pasos.
- [Decisiones](DECISIONS.md) — elecciones confirmadas y propuestas pendientes.
- [Entorno de desarrollo](docs/environment.md) — herramientas globales y configuración aplazada.

Para reproducir el piloto, sigue la [guía para un clon limpio](docs/release.md#reproduce-the-pilot). Para explorar el informe, consulta el [proyecto de Power BI y su galería](bi/README.md).

## Convenciones de documentación

El proyecto usa [AI Repository Context](https://github.com/angel-wm/ai-repository-context) v0.1 para organizar la lectura progresiva y [Repository Documentation Readability](https://github.com/angel-wm/repository-documentation-readability) para presentar la documentación. Ambos proyectos son mantenidos por angel-wm. La skill de documentación está instalada en `.agents/skills/repository-documentation-readability/`.

El propietario decidió prescindir de Codex Harness. Consulta las [decisiones del proyecto](DECISIONS.md).

## Licencia

El material original de EnterpriseFlow se distribuye bajo la [licencia MIT](LICENSE), con las condiciones específicas que se indican a continuación.

- El módulo de Odoo para la justificación de compras usa [LGPL-3.0](odoo/addons/enterpriseflow_purchase_control/LICENSE-NOTICE.md).
- La skill de legibilidad y la convención AI Repository Context conservan sus condiciones CC0 1.0. Consulta las [referencias de origen](AGENTS.md#documentation).
