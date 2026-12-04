Contract type: $contract_type_label

From the text below, extract the listed clauses, classify the risk of each, and explain in plain language.

Clauses to look for (use the `key` field exactly as given):
$clauses_block

$figures_block
Rules:
- `quote`: copy the clause excerpt literally (at most 3 sentences). Do not paraphrase.
- `chunk_ids`: ids of the chunks (in brackets) where the clause appears. Use only provided ids.
- `plain_summary`: 1–2 plain-language sentences explaining what the clause means for the signer.
- `risk`: "low", "medium", or "high". Use "high" for clauses that may cause material harm or clear imbalance; "medium" when worth reviewing; "low" otherwise.
- `risk_reason`: short justification (one sentence) for the chosen level.
- `values`: useful key/value pairs from the clause (e.g. {"amount": "R$$ 2,500.00", "term": "30 months"}). May be {}.
- If a clause does not appear in this text, simply omit it.
- Numbers in `figures`: use a dot as the decimal separator and no symbols (e.g. "300000.00", "9.50"). `raw_text` is the original text.

Response format:
{"clauses": [{"key": "...", "quote": "...", "chunk_ids": ["..."], "plain_summary": "...", "risk": "low", "risk_reason": "...", "values": {}}], "figures": [{"key": "...", "value": "...", "raw_text": "...", "chunk_ids": ["..."]}]}

Contract text (each chunk has an id and page):
$chunks_block
