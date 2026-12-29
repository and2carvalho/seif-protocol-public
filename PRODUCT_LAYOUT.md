# Product Layout — `seif-protocol`

Este repositório contém **apenas a especificação normativa e os vetores de conformidade** do protocolo SEIF. Oficina de desenvolvimento, planos internos, handbacks, evidências de ambiente e estado de workspace SEIF ficam fora deste repositório (em workspace de governança/oficina externo).

## O que pode existir na raiz

- **Especificação e glossário:** `spec/`, `glossary/`, `compatibility/`, `orientation/`, `provenance/`, `releases/`.
- **Testes de contrato e schema:** `tests/` (somente testes e fixtures sintéticas, sem dados reais de host ou workspace).
- **Documentação e metadados:** `README.md`, `GOVERNANCE.md`, `LICENSE`, `PRODUCT_LAYOUT.md`, `requirements-dev.in`, `requirements-dev.txt`, `.gitignore`.

## O que NÃO pode entrar aqui

- Diretórios/arquivos de oficina ou estado de workspace na raiz: `skills/`, `objectives/`, `prompts/`, `context-policy/`, `knowledge/`, `simulations/`, `test-context-project/`, `acceptance_evidence/`, `runs/`, `handoffs/`, `plans/`, `chain.json`, `workspace.seif.json`, `seif.yaml`, `.seif/`, `.seif-pointer.json`, `AGENTS.md`, `SEIF.md`, `*_PLAN.md`, `HANDBACK_*.md`.
- Referências de host local em arquivos de configuração ou raiz (ex.: `/workspace`, `/home/user`, `/home/ubuntu`, `consumer-node`, `production-node`, `.codex-work`).

## O que vai na publicação

Apenas a especificação, schemas, vetores sintéticos e notas de versão. Histórico de aceite normativo existente em `provenance/` e `releases/` é preservado como registro histórico; novos exemplos devem usar identificadores genéricos.

## Guarda automática

`tests/test_product_layout.py` roda com `pytest` e falha imediatamente se surgir diretório/arquivo de oficina na raiz ou referência de host em metadados/configuração ou arquivos novos fora dos registros históricos.
