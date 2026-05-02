# Spec: Orquestração de Preços "Beyond the Average"

## Visão Geral
O sistema extrai preços do Marketplace da LigaMagic usando uma arquitetura **Dual-Path** que combina extração de JSON inline com fallback de HTML scraping.

## Fonte de Dados: `cards_editions` Inline JSON
A LigaMagic embute os dados de preço como JSON no HTML da página de cada carta, dentro de uma variável JavaScript `cards_editions`.

### Estrutura
```javascript
var cards_editions = [
  {
    "id": 480632,           // ID da edição específica
    "idcard": 76716,        // ID global da carta (compartilhado entre edições)
    "code": "dft",          // Sigla da edição (match com coluna `edition` do banco)
    "name": "Aetherdrift",
    "price": {
      "0": {"p": "118.00", "m": "134.53", "g": "159.99"},  // Normal
      "2": {"p": "117.89", "m": "140.87", "g": "199.99"}   // Foil
    }
  }
];
var param = {"card": {"id": "76716"}};
```

### Campos de Preço
| Chave | Significado |
|-------|------------|
| `"0"` | Normal (sem extras) |
| `"2"` | Foil |
| `"3"` | Promo |
| `"p"` | Menor preço (Marketplace) |
| `"m"` | Preço médio |
| `"g"` | Maior preço |

## Algoritmo de Preço
1. Buscar URL: `?view=cards/card&card=<nome>&ed=<sigla>`
2. Extrair `var cards_editions = [...]` via regex
3. Filtrar edição pelo `code` que bate com a sigla do banco
4. Extrair `price["0"]["p"]` (Normal) ou `price["2"]["p"]` (Foil)
5. Aplicar `PRICE_DISCOUNT` (10%): `preço_final = preço_mkp × 0.90`

## Anti-Bot (Scientific Path)
- **User-Agent Rotation**: Pool de 6 UAs desktop reais
- **Behavioral Jitter**: 2-5s aleatório entre requisições
- **Header Mimicry**: `Referer`, `Accept-Language: pt-BR`, `DNT: 1`

## Idempotência
- Cache guard de 12h via `last_price_update`
- Se `< 12h`, a requisição de rede é abortada
- Flag `--force` no CLI bypassa o cache

## Persistência de `ligamagic_id`
- Extraído do JSON inline (`idcard` ou `param.card.id`)
- Persistido na coluna `ligamagic_id` da tabela `inventory`
- Imutável a menos que retorne 404

## Guia de Edição para Agentes
1. **Nunca remover o jitter** (`asyncio.sleep(random.uniform(2, 5))`)
2. **Sempre persistir `ligamagic_id`** quando descoberto
3. **Manter o fallback HTML** — o JSON inline pode mudar sem aviso
4. **Respeitar o cache guard** — requisições desnecessárias = risco de ban
