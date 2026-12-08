# KOIA — como o KOEXA e o KOGA andam juntos

Escrito em 2026-12-03. Vale para qualquer agente ou pessoa que mexa em `D:\KOIA`.
Cada módulo tem a sua própria documentação (`KOEXA/HANDOFF.md`, `KOEXA/AGENTS.md`,
`KOGA/README.md`, `KOGA/KOGA_SPEC.md`). Este arquivo cobre só o que os dois
compartilham. Em caso de conflito sobre um módulo, vale a documentação dele.

## 1. O que é a "plataforma única"

São dois projetos separados, com bancos separados, servidos como **um site só**:

| | KOEXA | KOGA |
|---|---|---|
| Banco | `KOEXA/database/atlas.duckdb` | `KOGA/data/koga.duckdb` |
| Assunto | expressão (RNA-seq): amostras, condições, estudos | o gene em si: identidade, domínios, GO, EC, vias, interações, sequência |
| Site próprio | `KOEXA/app/web` (React + Vite) | `KOGA/site` (estático, publicável sozinho) |

O app do KOEXA é a casa das duas coisas. O KOGA entra nele como **dados
exportados**, não como código: `public/data/koga/` (fichas e sequências) e
`public/koga/` (a página do gene do KOGA). O KOEXA só lê esse export; quem manda
nos dados do KOGA é o banco do KOGA.

## 2. A chave compartilhada

**AO09** — o identificador de gene do RIB40 (FungiDB v71, `GCF_000184455.2`),
por exemplo `AO090003001208`. É a única coisa que liga os dois lados.

Regras:

- Todo registro dos dois módulos é endereçado por AO09. Nenhum outro
  identificador serve de chave, nem UniProt, nem símbolo, nem ID do JGI.
- Símbolos, IDs antigos, UniProt, KEGG, JGI, CAoGDX e afins são **aliases**, e
  vivem no KOGA. Um alias pode ser ambíguo; a chave nunca.
- Quem trocar a referência (versão do FungiDB, do genoma) troca nos dois, na
  mesma leva. Não existe meia-migração.
- A URL de um gene no app é `#gene=<AO09>`, igual nos dois lados.

## 3. Em que ordem reconstruir

A ordem importa: o KOGA lê o KOEXA, e o app do KOEXA lê o export do KOGA. Use
**`refresh_all.ps1`**, na raiz do KOIA, que encadeia tudo na ordem certa:

```powershell
.\refresh_all.ps1              # uso normal: atlas refresh + export do KOGA
.\refresh_all.ps1 -BuildKoga   # idem, reconstruindo antes o banco do KOGA
.\refresh_all.ps1 -SkipKoexa   # só o lado do KOGA
```

Ele roda, nesta ordem:

```
1. KOEXA:  atlas refresh                 (banco, matrizes, JSON do app)
2. KOGA:   scripts/build_koga.py          (só com -BuildKoga: refaz koga.duckdb)
3. KOGA:   build_site.ps1                 (gera site/ E exporta para o KOEXA)
```

O passo 3 é o que faz a junção: além de gerar `KOGA/site/`, o `build_site.ps1`
escreve `KOEXA/app/web/public/data/koga/` e `public/koga/index.html`. Enquanto
ele não rodar, o app mostra expressão nova com fichas de gene velhas — por isso
o `refresh_all.ps1` termina conferindo a data do export e avisa se ele ficou para
trás. Um passo que não puder rodar é reportado como PULADO e não derruba os outros.

Depois, para ver o app: `cd KOEXA\app\web; npm run dev` → http://localhost:5173.

Rodar os comandos soltos continua valendo, mas aí a ordem é por sua conta: nem o
`atlas refresh` chama o KOGA, nem o `build_site.ps1` chama o `atlas refresh`.

## 4. Mudanças que têm de ser feitas nos dois

Mexeu em uma destas, mexa nas duas pontas na mesma leva:

- **A chave AO09 ou a referência do genoma** — ver seção 2.
- **O formato do export do KOGA** (`index.json`, `g/NNN.json`, `s/NNN.json`): os
  tipos em `KOEXA/app/web/src/data/koga.ts` descrevem esse formato. Campo que
  some ou muda de nome no `export_site.py` quebra o app sem erro visível, só
  com buraco na tela.
- **A busca de gene**: o app procura em AO09, símbolo, alias, UniProt, Pfam, EC,
  CAZy e nome. Esses termos vêm do índice do KOGA; tirar um de lá tira da busca.
- **Idioma da interface**: toda página e todo texto de tela do KOIA ficam em
  inglês, nos dois módulos. A documentação e as conversas são em português.

## 5. Onde cada coisa deve morar

Na dúvida sobre onde colocar um dado novo:

- **É uma medida de expressão, uma amostra, uma condição, um estudo?** KOEXA.
- **É uma afirmação sobre o gene ou a proteína, venha de onde vier?** KOGA, como
  `claim`, com fonte, release e evidência.
- **Liga um gene a um trabalho publicado (intervenção, fenótipo)?** Ainda não tem
  casa. É a camada seguinte, a da literatura (ver o documento do KOIA). Vai se
  apoiar no AO09 e na ortologia do KOGA — não invente uma chave nova para ela.
