# Architecture (proposed)

Operational sources (sensors/PLC, operator logs, MES/ERP, quality records)
→ ingestion/API and validation
→ historian/SQL/data lake
→ KPI analytics + transparent rules (prototype)
→ optional ML after enough validated labels/time-series
→ recovery scenario simulator
→ explainable investigation ranking
→ dashboard/alerts
→ human review/work order
→ action outcome feedback.

MES/ERP remain systems of record. Prototype uses static CSV data. No direct machine control.
