# Diretrizes de Interface (UI)

Este documento registra as regras para o desenvolvimento das interfaces do projeto, conforme solicitado pelo usuário.

## Regras de Codificação

1.  **HTML Mínimo**: Toda interface deve ser construída com o menor volume de HTML possível, focando em semântica e simplicidade.
2.  **Contexto CSS**: Deve-se utilizar uma classe de contexto no elemento raiz da interface (ou componente principal) seguindo o padrão:
    - `context-{organizacao-ontologica}`
    - *Exemplo*: `context-estoque`, `context-vendas`, `context-dashboard`.
3.  **Framework de Estilização**: Utilizar **Tailwind CSS**.
4.  **Estilização Inicial**: 
    - Não criar estilos complexos além do básico necessário para exibir as informações de forma legível.
    - O sistema receberá um "styleguide" completo em um commit futuro para a estilização final.

## Implementação Futura

- [ ] Configurar Tailwind CSS no projeto (quando a primeira interface for iniciada).
- [ ] Garantir que todos os templates HTML sigam o padrão de classes de contexto.
