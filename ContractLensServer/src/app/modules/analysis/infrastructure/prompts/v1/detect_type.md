Identifique o tipo do contrato a partir do trecho inicial abaixo.

Tipos possíveis (use exatamente estes valores em `contract_type`):
- "rental": contrato de aluguel/locação
- "services": contrato de prestação de serviços
- "financing": contrato de financiamento ou empréstimo
- "unknown": nenhum dos anteriores ou texto insuficiente

Formato da resposta:
{"contract_type": "<valor>", "confidence": <número entre 0 e 1>, "reason": "<motivo curto>"}

Trecho do contrato:
"""
$sample
"""
