# Examples

End-to-end reference pipelines that stitch the three layers together.

| Script | What it does | Layers used |
|---|---|---|
| `dtc_pipeline.py` | Shopify DTC lead flow: discovery, qualification, (stub) contact | 01, 02 |

Read the source. Change the inputs. That's the whole intended use.

## Run it

```bash
python examples/dtc_pipeline.py
```

Works out of the box with no API keys. Contact-enrichment step is left as a wire-in — you add your `RAPIDAPI_KEY` and call `layer_02_rapidapi/email_finder.py` when you have decision-maker names to look up.
