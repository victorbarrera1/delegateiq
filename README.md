# DelegateIQ
Investigación estudiantil UDP · Student research portfolio · Python 3.12

![Panel local / Local dashboard](demo.png)
## v2 · Revisión humana / Human review

`python iq.py predict "Read one file" --review 25` · 10 / 25 / 40

|Policy|Automatic|Reviewed|Recall all|Recall auto|Missed / automatic|
|---|---:|---:|---:|---:|---:|
|Never|166|0|0%|0%|89/166|
|Always|166|0|100%|100%|0/166|
|Initial|166|0|52.8%|52.8%|42/166|
|10%|151|15|46.1%|51.2%|39/151|
|25%|132|34|43.8%|56.5%|30/132|
|40%|107|59|37.1%|58.9%|23/107|

ES · Objetivos de carga fijados para explorar escenarios. 25% es el ejemplo central. En cada partición externa, los siete dominios de entrenamiento generan puntajes internos dejando uno fuera cada vez. Se ordenan las incertidumbres de mayor a menor y se toma el valor en posición max(1, round(n × objetivo)). Igualar o superar ese corte deriva a revisión. Se mantienen los parámetros de v1. Solo la demo final recalcula los cortes con los ocho dominios. Las cargas efectivas cambian al transferir de dominio.

EN · Fixed workload scenarios with 25% as the middle example. Within each outer training split, leave one of seven domains out at a time for inner scores. Rank uncertainties descending and use rank max(1, round(n × target)) as the inclusive review threshold. v1 settings stay fixed. Only deployment retunes with all eight domains. Realized workload varies under domain shift.

Acciones / actions 0 agente único / direct, 1 delegar / delegate, 2 revisión / review. Matrix columns follow this order. Filas / rows 0,1. coverage = automatic / total. recall_all = TP / all positives. recall_auto = TP / automatic positives. omission_auto = FN / automatic. omission_direct = FN / direct. Undefined selective ratios = null. F1 and class statistics exclude reviews. No se imputan resultados humanos. Human outcomes unknown.

Con 25%, 20 de las 34 revisiones requieren delegación según la etiqueta. Quedan 30 omisiones entre 72 decisiones directas. El 10% incluso aumenta la proporción de omisiones automáticas. No hay garantía de fiabilidad ni ahorro.
At 25%, 20 of 34 reviews carry positive labels. 30 of 72 direct decisions still miss delegation. At 10%, the automatic omission rate even increases. No demonstrated reliability or savings.

## v1 · Referencia / Reference

## ES · ¿Cuándo evitar subagentes?
Para tareas breves con un único resultado, prueba primero la ejecución directa. Es una hipótesis operativa. En MS-Eval, de 93 recomendaciones de ejecución directa solo 51 coincidieron con la etiqueta. Las 42 omisiones desaconsejan automatizar esta decisión si perder paralelismo es costoso. Mide éxito, latencia y coste con y sin delegación antes de adoptar una política.

## EN · When should you skip subagents?
Try direct execution first for short, single-output requests. Treat this as a hypothesis. Only 51 of 93 direct recommendations matched the benchmark. The 42 misses warrant review when missing parallel work is costly. Compare success, latency and spend in paired runs before deployment.

## Uso / Quick start
Desde la carpeta extraída, ejecuta el servidor y abre http://127.0.0.1:8080 . Edita el ejemplo en inglés, cambia dominio o método y pulsa una celda para ver IDs.
From the extracted folder, serve locally and open the URL above. Edit the English prompt, select a held-out domain or baseline and click any cell for task IDs. Dashboard runs offline with the included report.

```sh
python -m http.server 8080 --bind 127.0.0.1
```

CLI y reproducción / CLI and reproduction (second terminal, Linux)

```sh
python -m venv ../iq-env
. ../iq-env/bin/activate
pip install -r requirements.txt
python iq.py predict "Read one file" > ../decision.json
python -m unittest -v
git clone https://github.com/LINs-lab/MS-Eval ../MS-Eval
git -C ../MS-Eval checkout 4c1bbd3dc0d736623bba563e56cfd8666f85daac
python iq.py evaluate ../MS-Eval > ../rerun.json
diff report.json ../rerun.json
# Optional UI test with /usr/bin/chromium
pip install playwright
python smoke.py
```

Para actualizar el panel, reemplaza report.json con la nueva salida validada y recarga. Puede haber diferencias de redondeo según plataforma.
Replace report.json with validated output and reload to refresh. Floating point results may vary across platforms.

## Evidencia / Evidence
F1 sobre predicciones agrupadas fuera de dominio / pooled held-out F1

|Policy|Direct|Delegate|Macro|
|---|---:|---:|---:|
|DelegateIQ|.600|.580|.590|
|Never|.634|.000|.317|
|Always|.000|.698|.349|

La política constante correspondiente gana en F1 de cada clase. El modelo equilibra ambas, con gran variación entre dominios (investigación académica .326, ferrocarriles 1.000 con solo seis tareas). El informe JSON incluye matrices, soporte, precisión, recall y F1 por clase y dominio. Filas reales, columnas predichas, orden 0 directa y 1 delegar. División por cero devuelve 0.

Each constant policy wins on its own class. The model balances both, with substantial domain variation (academic research .326, railway 1.000 on just six tasks). JSON includes matrices, support, precision, recall and F1 by class and domain. Rows are actual, columns predicted, ordered 0 direct and 1 delegate. Undefined ratios use zero.

## Método / Method
Regresión logística balanceada C=0.1, umbral 0.5. Siete conteos en inglés (tokens alfanuméricos, puntuación final, números, separadores, “and”, cuantificadores y verbos de escritura). Cada ronda ajusta escalado y modelo sobre siete dominios y prueba en el octavo. El predictor interactivo usa las 166 tareas. Incertidumbre = 1 − |2 × puntaje − 1|. Es proximidad al umbral, sin calibración ni detección de entradas ajenas al corpus. Puede aprender estilo editorial y hay tareas similares entre dominios. No mide beneficios causales.

Balanced logistic regression C=0.1, threshold 0.5. Seven English counts (alphanumeric tokens, sentence punctuation, numbers, separators, “and”, quantifiers and write verbs). Each fold fits scaling and classifier on seven domains and tests the eighth. Interactive inference refits on all 166. Uncertainty = 1 − |2 × score − 1| measures threshold proximity without calibration or out-of-distribution detection. Editorial style and cross-domain template overlap can confound results. Labels cannot establish causal benefit.

[Fuentes y derechos / Sources and rights](DATA.md) · [MIT code](LICENSE)
