# HookLab Reels

Aplicativo web simples para:

- pesquisar referências de hooks na internet
- sugerir um gancho forte
- montar um roteiro de Reels com estrutura de 3 atos
- manter o roteiro em até 1 minuto

## Como rodar

```bash
cd /Users/deividalcantara/Documents/Codex
python3 server.py
```

Depois, abra:

```text
http://127.0.0.1:8000
```

## O que o app faz

1. Recebe `nicho`, `contexto` e `objetivo`.
2. Faz uma busca web simples para encontrar hooks e snippets relacionados.
3. Escolhe um tipo de hook mais adequado.
4. Gera:
   - gancho principal
   - estrutura em 3 atos
   - roteiro falado curto
   - lista das referências pesquisadas

## Colocar online no Render

1. Suba esta pasta para um repositório no GitHub.
2. No Render, clique em `New +` > `Blueprint`.
3. Conecte o repositório.
4. O Render vai ler o arquivo `render.yaml`.
5. Publique o serviço.

O app já está preparado para produção porque agora usa a porta definida por `PORT` e escuta em `0.0.0.0`.
