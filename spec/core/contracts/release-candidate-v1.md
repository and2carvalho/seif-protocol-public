# SEIF Candidate v1 Contracts — Ratification Checklist

**Status:** normative (ratified via `decision-2026-12-21-contracts-v1-ratification`, DRAFT rev `sha256:de189c37155ecfe914fba3eb64621d378ff9c9a9ced847a54357f026a3e0cbb7`, ratified rev `sha256:53a126acd3e1afc63cfe8785bfdbaaeb684acc83a897881903c43d8653b65fae`, `owner:c5fdab2564f735d1`, `2026-12-21T21:49:39.31775Z`)
**Date:** 2026-12-21
**Compatibility and deprecation policy:** [candidate-v1-deprecation.md](../../../compatibility/candidate-v1-deprecation.md)

This file records the exact pre-ratification SHA-256 digests of the seven
generic ecosystem contracts plus `member-control.v1`, their Draft 2020-12 JSON
Schemas, and their conformance corpus indexes at the verified merged commits:
- `seif-protocol@a626ba0795d122d0eeb310202e762d0b28c2a545` (`#62`)
- `seif-schema@6f50f8547bd356775fca66bcd3e0bb5216c7a839` (`#44`)
- `seif-protocol-contract@448d788540f5180abd7e7f70558ea1819c7a7b31` (`#106`)

All 27 digests were verified via `git show <commit>:<path>` (`DIGESTS_OK count=27`)
before owner signature. Following ratification, contract Markdown status headers
were updated to `normative` (JSON Schemas and corpus indexes remain byte-identical).
This record does **not** grant runtime authority.

**Adendo aditivo (2026-12-23, pendente de ratificação formal):** o schema
`seif.package.v1` recebe o membro opcional `provides` (lista de ids que o pacote
serve; ver `package.v1.md` §1.1). Nada é removido nem muda de significado. O digest
pré-ratificação acima era `sha256:bcd2b0fd2bc9213ae01e950179eccfd0e59e6b207baf5481a6d53a0e0464bfd8`;
o digest do arquivo após a mudança é `sha256:bae0d2ffb151a61ab7c191c775f3891c8c89b12cf5c767a561427f2cae976ae2`.
A assinatura formal do owner ainda não foi registrada: fica para o script de ratificações da passada final.
O índice `076-package-v1` ganhou os fixtures de `provides`: seu digest pré-ratificação era `sha256:e588f2a687a63e725c19e55cff4013961033ec1e4fd7bfb52888ec039d767036`, e o atual é `sha256:dd45cfa47ffeef290018a69c778467f9a95061ec719247d50c348a05fa35caf4` (a tabela acima já reflete o atual). Os demais schemas e índices continuam byte a byte iguais.

## 1. Contract Specifications (`seif-protocol`)

| Contract | File | SHA-256 |
|---|---|---|
| Object / Ref | `spec/core/contracts/object-ref.v1.md` | `sha256:69c628e62cbea280318ec3b72e27a06834d7a4c55e63a765573b58d85e1144e4` |
| Observation | `spec/core/perception-profile.md` | `sha256:a7460fcca1b12e04bcf2a7dbee0f723168db4add9bb110caf77e60ab8f1eaa83` |
| Typed relation | `spec/core/contracts/typed-relation.v1.md` | `sha256:89cfd4ac0162360ed0f38d489d097a86996fdb91f25d0390fbcff5173eaffb7e` |
| Operation / Capability | `spec/core/contracts/operation-capability.v1.md` | `sha256:903507009b523b59de0fd897c73be29ccf3894d7c6f56bfe9be2f1d2c0239677` |
| Perspective | `spec/core/contracts/perspective.v1.md` | `sha256:493cfd7c7bc314d50c4f85f5c41366a771cadfeef50f0654aff841ab7ff34d88` |
| Package | `spec/core/contracts/package.v1.md` | `sha256:2cffeb5d5ee075b13fd574af328a71f5bfab8678f248b3e3f71394ef686ade57` |
| Composition / Provisioning | `spec/core/contracts/composition-provisioning.v1.md` | `sha256:3fd890b4a1d760d15434e97bf0de5b79fffd96238f2483d191d429293f013c4f` |
| Member Control | `spec/core/contracts/member-control.v1.md` | `sha256:377b28a1531317b5db67f98472a7435457e959357228a60dafd834229c828f3d` |

## 2. Schemas (`seif-protocol` and `seif-schema`)

| File | SHA-256 |
|---|---|
| `spec/core/schemas/seif.object-ref.v1.schema.json` | `sha256:3afa90dea290d946eb573a0a58abc17f15ebf1d08ccb6411578a96338fbaeb9b` |
| `spec/core/schemas/seif.observation.v1.schema.json` | `sha256:6f90cf96eeec7799d69f518998bfe07bdb4559e2072d64c2525259c91505c1ac` |
| `spec/core/schemas/seif.typed-relation.v1.schema.json` | `sha256:c6146133105a4a236cca268cb4e3de352c18c89bcdeb4635bcec0e6a2a7f75e9` |
| `spec/core/schemas/seif.operation.v1.schema.json` | `sha256:25ee67240f428d0fc909d3940f8ad9b7db60efeb4bbe15e29166842d3ca4394d` |
| `spec/core/schemas/seif.package.v1.schema.json` | `sha256:bae0d2ffb151a61ab7c191c775f3891c8c89b12cf5c767a561427f2cae976ae2` |
| `spec/core/schemas/seif.package-lifecycle.v1.schema.json` | `sha256:f9437b456f9b90a7fcfff5ffae24fe8eb0e1356806c20d4f353e5bbf2e71228a` |
| `spec/core/schemas/seif.composition.v1.schema.json` | `sha256:65be5fe09387719bd8b6215d718728b7469af64dd84e433dbf602ba0d3d8f3f4` |
| `spec/core/schemas/seif.composition-lifecycle.v1.schema.json` | `sha256:e49c8b03f2e6023c3ad94aef9f49705050f0c3e96c8706f257819711f5dbff16` |
| `spec/core/schemas/seif.member-control.v1.schema.json` | `sha256:10080de3e3e534226d118a98e8ab6085d36deaad8af9a31aea0415e0d7b4ba97` |
| `seif-schema:schemas/perspective/perspective-v1.schema.json` | `sha256:19a158600d66e025fd03aa26ede1dccefdfbb7ed22be2cadf902d0ee9c458752` |
| `seif-schema:schemas/perspective/registry.json` | `sha256:646e01be51d3cfa6ff7d39d62d24aa6c3792dc351e9b4da143278948d33187f5` |

## 3. Conformance Corpus Indexes (`seif-protocol-contract`)

| Corpus index | SHA-256 |
|---|---|
| `seif-protocol-contract:corpus/060-perspective/index.json` | `sha256:d5ef78dee1a3b164579cf075f7a00395cfc8c7b9f07c31fd5ee9fb1d50bdc9f7` |
| `seif-protocol-contract:corpus/072-object-ref-v1/index.json` | `sha256:897a3a4d673ec36c93a849a8e5f46418617db72bc8716d55b7bb68c04ed8a56c` |
| `seif-protocol-contract:corpus/073-observation-v1/index.json` | `sha256:1d16bab39df4fc23acf183bc7a663551ec0fcc0c083676c3547eb03267c9b569` |
| `seif-protocol-contract:corpus/074-typed-relation-v1/index.json` | `sha256:2ec18120b35fbb1e930267cb04e0c5ff31064ab6b0a83801ab0ecefe131122aa` |
| `seif-protocol-contract:corpus/075-operation-v1/index.json` | `sha256:884886909219882b1b2654613858408f7718826a457f6662377e12ced6517ab4` |
| `seif-protocol-contract:corpus/076-package-v1/index.json` | `sha256:dd45cfa47ffeef290018a69c778467f9a95061ec719247d50c348a05fa35caf4` |
| `seif-protocol-contract:corpus/077-composition-v1/index.json` | `sha256:8ad1214d284060f67d85e4196425fd6463bd780c97b58880ff2e667f7cdac653` |
| `seif-protocol-contract:corpus/078-member-control-v1/index.json` | `sha256:6a39726be315b998d037ad4c80278f9b6ca418c532239a2b490c27f81f496593` |

## 4. Owner Ratification Steps (Required Before Changing `Status: candidate`)

1. Verify `seif-schema` PR promoting `schemas/perspective/` (`pytest` + `tools/build.py --check` green).
2. Verify `seif-protocol` PR (`pytest` green, all digests above match committed files).
3. Verify `seif-protocol-contract` PR (`pytest` green for corpora `060` and `072`–`078` against stable schemas).
4. Verify consumer round-trip PRs in `seif-core` and `seif-cli` (and L03 `seif.composition.v1` fix in `langchain-seif`).
5. Owner reviews the exact SHAs and signs a governance decision in the owner terminal (`seif gov ratify`).
6. Only after the signed decision is recorded may a follow-up PR change `Status: candidate` to `Status: normative`.
