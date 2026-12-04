Tipo do contrato: $contract_type_label

Extraia do texto abaixo as cláusulas da lista, classifique o risco de cada uma e explique em linguagem simples.

Cláusulas procuradas (use o campo `key` exatamente como está):
$clauses_block

$figures_block
Regras:
- `quote`: copie literalmente o trecho da cláusula (no máximo 3 frases). Não parafraseie.
- `chunk_ids`: ids dos trechos (entre colchetes) onde a cláusula aparece. Use apenas ids fornecidos.
- `plain_summary`: 1 a 2 frases em linguagem simples explicando o que a cláusula significa para quem assina.
- `risk`: "low", "medium" ou "high". Use "high" para cláusulas que podem causar prejuízo relevante ou desequilíbrio claro; "medium" quando vale conferir; "low" caso contrário.
- `risk_reason`: justificativa curta (uma frase) do nível escolhido.
- `values`: pares chave/valor úteis da cláusula (ex.: {"valor": "R$$ 2.500,00", "prazo": "30 meses"}). Pode ser {}.
- Se uma cláusula não aparecer neste texto, simplesmente não a inclua.
- Números em `figures`: use ponto como separador decimal e sem símbolos (ex.: "300000.00", "9.50"). `raw_text` é o texto original.

Formato da resposta:
{"clauses": [{"key": "...", "quote": "...", "chunk_ids": ["..."], "plain_summary": "...", "risk": "low", "risk_reason": "...", "values": {}}], "figures": [{"key": "...", "value": "...", "raw_text": "...", "chunk_ids": ["..."]}]}

Texto do contrato (cada trecho tem id e página):
$chunks_block
