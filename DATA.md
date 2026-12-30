# MS-Eval · Datos / Data
Ding et al., [MS-Eval](https://arxiv.org/abs/2610.22869), [snapshot](https://github.com/LINs-lab/MS-Eval/tree/4c1bbd3dc0d736623bba563e56cfd8666f85daac/data).

El repositorio declara MIT (ver LICENSE-MS-Eval) y acredita a [Toolathlon-Gym](https://github.com/eigent-ai/toolathlon_gym) bajo Apache-2.0. No se identificó una licencia independiente de las tareas en data/. Se omiten los documentos originales. El MIT propio cubre solo el código. Verifica derechos de terceros antes de redistribuir datos.

Upstream declares MIT (LICENSE-MS-Eval) and credits Toolathlon-Gym under Apache-2.0. No standalone task license identified in data/. Source documents are excluded. Our MIT applies to original code only. Check third-party rights before redistributing data.

- data/oracle166/*.task.md → prefijo anterior al único marcador MARK en iq.py / prefix before the unique MARK boundary only. DROP removes lines matching coordination cues. Filtering may discard useful context or miss paraphrases.
- data/task_categories/cluster_by_delegation/{need_subagent,no_need_subagent}/ → listas homónimas .txt / same-name lists, 89 positive and 77 negative. No plan parsing for labels.
- data/task_categories/cluster_by_domain/domain-cases.tsv → 8 dominios / domains. IDs must match both lists combined and all documents. IDs and domains never enter the model.
- report.json → IDs, dominios, etiquetas y predicciones derivadas / IDs, domains, benchmark labels and derived predictions. feature_hash covers ordered JSON tuples of ID, domain, label and counts. Labels checked against upstream lists only, without independent human adjudication.
