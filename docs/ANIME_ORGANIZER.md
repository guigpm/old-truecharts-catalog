# Mattioli Anime Organizer

## Instalação no SCALE 24.04

1. Prepare datasets separados para as origens e a biblioteca. Opcionalmente,
   prepare datasets separados para SQLite e exportação de conhecimento.
2. Em **Storage**, adicione cada origem com um identificador estável.
   Selecione o destino. O chart monta as origens em `/downloads/<id>` em
   modo somente leitura e rejeita caminhos sobrepostos.
3. Confira a ACL. O UID/GID padrão é 568. O contêiner precisa ler as origens
   e gravar no destino, no estado SQLite e no exportador, se habilitado.
   Com o campo Database dataset vazio, o chart usa um PVC com retenção.
4. Em **Credentials**, escolha uma senha de pelo menos 12 caracteres para
   `admin`, ou indique um Secret com a chave `ADMIN_PASSWORD`.
   Se o projeto Harbor for privado, informe um Secret de pull em **Image**.
5. Use ClusterIP no acesso interno ou configure Ingress com Secret TLS.
   O NodePort 31821 é opcional e deve ficar em uma rede de administração
   confiável quando não houver TLS na frente.
6. Mantenha **Dry-run** ligado. Faça uma varredura manual com arquivos
   sintéticos, confira as sugestões e desative a simulação apenas quando
   estiver pronto para copiar. **Scan interval** em zero mantém execução
   manual. A automação exige uma regra de nome confirmada e evidência de
   português. O padrão exige aprovação para as cópias.

## Especiais, filmes e Plex

No painel de aprovação, selecione o tipo de conteúdo. O padrão para OVAs,
OADs, filmes e outros extras é o diretório `S0`. Para usar o ano como
episódio de um filme, deixe o campo Episódio vazio e preencha o ano. Por
exemplo, `Anime Name/S0/Anime Name - S00E2015 - Movie Title.mkv`.
Para dois filmes no mesmo ano, mantenha o ano correto no cadastro e informe
um número especial distinto na aprovação do segundo. A política padrão pede revisão humana. Selecione **Use a confirmed remembered slot for the same filename** para reutilizar o número escolhido quando você marcar a opção de memorizar na aprovação. Temporadas regulares conservam a numeração separada.

Informe ordem recomendada, relação com eventos regulares, títulos,
classificação, data e fontes quando conhecidas. Ordem ausente é gravada
como inconclusiva. A API aceita confiança numérica entre 0 e 1.
O cadastro também aceita uma nota de divergência do Plex. O Plex documenta
`Season 00` e `Specials` para reconhecimento padrão. Para preservar `S0`
e a numeração por ano, valide a associação e use uma dica `.plexmatch`
administrada separadamente quando aplicável. [Nomenclatura de especiais](https://support.plex.tv/articles/naming-and-organizing-your-tv-show-files/) · [Dicas de associação](https://support.plex.tv/articles/plexmatch/)

## OCR

A opção **Frames to sample** liga OCR local quando maior que zero. A
extração usa a parte inferior do quadro, descarta as pontas do vídeo e
exige textos diferentes em pontos separados. Configure o mínimo de texto
e a confiança das palavras. Evidência insuficiente vai para revisão.
Legendas PGS internas são detectadas pelo FFprobe, mas sua imagem ainda
não é extraída para OCR.

## RAG e IA

Selecione **RAG export dataset** no Anime Organizer. No chart
`rag-indexer` 0.1.9 ou posterior, selecione o mesmo dataset em
**Anime Organizer export dataset (read-only, optional)**. Mantenha-o
separado de Knowledge, Repositories e do estado do Indexer. O aplicativo
atualiza `catalogo.md` com os caminhos e dados estruturados registrados.
O Indexer lê o arquivo e escreve na coleção existente com escopo `animes`.
O Gateway 0.1.6 permite conceder esse escopo a grants gerenciados.
Adicione `animes` apenas às chaves que devem consultá-lo.

Para sugestões auxiliares, configure **AI** com a URL base terminada em
`/v1`, o modelo autorizado e, se exigido, um Secret com a chave
`AI_API_KEY`. O nome do arquivo é o único dado de mídia enviado.
Uma sugestão preenche o formulário e fica sujeita à aprovação.

## API e operação

O esquema OpenAPI autenticado está em `/openapi.json`. Exemplos com
um endpoint HTTPS configurado e senha solicitada pelo curl:

```sh
curl -u admin "$ANIME_URL/api/approvals"
curl -u admin -H 'Content-Type: application/json' -d '{}' "$ANIME_URL/api/tasks/dry-run"
curl -u admin -H 'Content-Type: application/json' -d '{}' "$ANIME_URL/api/rag/sync"
```

Para atualizar, faça backup do estado e atualize o chart. Preserve os
identificadores das origens e mantenha o mesmo PVC ou dataset de SQLite.
Para copiar o banco, pare o Deployment e copie o diretório de estado
inteiro. Para restaurar, mantenha a aplicação parada, restaure o diretório
e a ACL e inicie novamente com simulação ativa. Segredos e configuração
Helm precisam de backup separado. A biblioteca e as origens são datasets
independentes do estado do aplicativo.

## Escopo da primeira versão

Inclui inspeção de faixas e amostras textuais, revisão, cópia idempotente
sem sobrescrita, regras de título, exportação e sugestões opcionais de IA.
Numerais ambíguos e episódios sem evidência suficiente exigem revisão.
OCR de trilhas internas PGS, consultas externas de metadados e ordem, políticas
de substituição e integrações diretas com Plex, qBittorrent e notificações
continuam pendentes.

## Registro técnico da publicação

| Item | Identificação |
| --- | --- |
| Aplicação e chart | 0.1.1 |
| Commit de Charts-Extras | `19a0505f91dd3b4affa0b0ea82432d3884c97ac4` |
| Tag anotada | `anime-organizer-v0.1.1` |
| Imagem Harbor verificada para linux/amd64 | `harbor.mattioli.dev.br/rag/anime-organizer:v0.1.1@sha256:7dc15d28b888a30f5433f9288e7e7f46bf1ed90d0bc34f4d661f68f6cc59c13a` |
| Imagem GHCR verificada para linux/amd64 | `ghcr.io/guigpm/charts-extras/anime-organizer:v0.1.1@sha256:ea4156b7beada2aaebe12c49bd6ad432f043b39730805f9c36008195fde6bdbb` |
| Indexer / Gateway para o escopo animes | Charts 0.1.9 / 0.1.6 com aplicação RAG 0.1.5 |

A suíte da imagem executou dez testes em Docker com mídia sintética,
incluindo legenda interna com idioma declarado incorretamente, OCR real,
conflito de episódio de filme, recuperação da fila, autenticação,
simulação e proteção de cópias. A implantação no TrueNAS e a associação
no Plex permanecem pendentes.

O Harbor recebeu uma compilação local testada e o GHCR recebeu a compilação da CI. Os digests diferem. O chart usa a referência verificada do Harbor.
