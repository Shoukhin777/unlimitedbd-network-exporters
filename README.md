# UnlimitedBD Network Exporters

Created and owned by Shoukhin.

Expose aggregate Linux interface counters in Prometheus text format through an optional loopback-only HTTP metrics exporter.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

Run the fixture to inspect normalized and Prometheus text output. For Linux live metrics, run python tool.py --serve 9108 in a trusted local terminal. Scrape loopback port 9108 at /metrics. Stop with Ctrl-C; no permanent service is installed.

```sh
python tool.py example.json
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: Synthetic aggregate interface counters or live Linux procfs interface totals; optional operator-selected local TCP port.

Output: Prometheus text exposition for cumulative receive/transmit bytes, packets, errors and drops, plus interface count and source availability.

Limitations: Linux live counter collector; other OSes report unavailable. Counts include loopback and virtual interfaces and can double-count traffic. Local trusted client only; no production authentication, TLS or public listener. Counters can reset when interfaces change.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Prometheus #Exporter #Linux #NetworkMonitoring #Observability #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
