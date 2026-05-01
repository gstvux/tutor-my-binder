# Spec de Arquitetura: Busca Reativa e Normalizada

## 1. Instrução de Normalização (Sanitization)
O sistema deve tratar a entrada do usuário e os dados do inventário como "planos".

**Ação**: Implementar ou envolver a lógica de comparação em uma função que decomponha caracteres Unicode (NFD) para remover acentos.
**Regra**: Converter todas as strings para `toLowerCase()` antes da comparação.
**Objetivo**: Garantir que digitar "abra" encontre "Abrasão" e "Abrade" com o mesmo peso de correspondência.

## 2. Instrução de Comportamento do Estado (Zero-State)
O filtro não deve ser disparado se a string resultante da normalização for vazia.

**Condição de Guarda**: Antes de executar qualquer operação de filtro, verificar se o comprimento da string de busca (após `trim()`) é igual a zero.
**Comportamento**: Se for zero, o estado de exibição deve ser imediatamente redefinido para a lista original completa.

## 3. Instrução de Refinamento de Precisão (Prefix Priority)
Para evitar que termos no meio da palavra confundam o usuário, a lógica deve seguir uma hierarquia de retorno.

**Filtro Heurístico**:
1. Priorizar resultados onde `startsWith(searchTerm)` seja verdadeiro no nome em Inglês ou Português.
2. Incluir resultados onde `includes(searchTerm)` seja verdadeiro apenas como segunda prioridade.

**Ordenação**: Manter a ordem alfabética dentro de cada grupo de prioridade para manter a interface estável.

## 4. Guia de Execução para Agentes de Código
1. **Localizar o Evento de Change**: Identificar onde o `searchTerm` é atualizado.
2. **Inserir a Guarda de Vazio**: Garantir que se o termo for vazio, a lista completa seja retornada.
3. **Aplicar Regex de Acentos**: Utilizar `.replace(/[\u0300-\u036f]/g, "")` ou normalização Unicode nos dois lados da comparação.
