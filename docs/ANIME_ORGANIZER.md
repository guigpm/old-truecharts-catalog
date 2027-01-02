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
   Em **Cache storage**, mantenha **Temporary volume** ou selecione
   **Existing dataset** se já usava um dataset dedicado para cache.
   Campos opcionais que recebem a raiz do seletor (`/mnt` ou o pool) ou
   outro valor fora de um dataset canônico são tratados como vazios: estado
   usa PVC, cache e temporário usam emptyDir e a exportação fica desabilitada.
   Barras finais são removidas dos caminhos válidos antes da montagem.
4. Em **Credentials**, escolha uma senha de pelo menos 12 caracteres para
   `admin`, ou indique um Secret com a chave `ADMIN_PASSWORD`.
   Se o projeto Harbor for privado, informe um Secret de pull em **Image**.
5. Use ClusterIP no acesso interno ou configure Ingress com Secret TLS.
   O NodePort 31821 é opcional e deve ficar em uma rede de administração
   confiável quando não houver TLS na frente.
6. Mantenha **Policy → Initial TESTE mode** marcado.
   O app inicia a análise e mostra a previsão em **Resultado esperado**.
   Use **Executar teste** para repetir.

## Prévia da primeira instalação

O TESTE é o padrão na primeira instalação. A partir do chart 0.2.12,
o modo pode ser alterado no site e a escolha fica salva no SQLite de **Data**. O painel mostra o caminho de destino quando
identificável e separa cópias previstas, itens para revisão, colisões,
bloqueios e arquivos excluídos. A análise lê a origem e a biblioteca.
No chart 0.2.9, relatórios, tarefas, hashes e evidências de mídia são
gravados no SQLite persistente.

As origens ficam montadas somente para leitura. A biblioteca e a
exportação são graváveis no pod para permitir a troca de modo pelo site.
Durante TESTE, o aplicativo bloqueia cópias, exportação RAG e extração
de compactados e mantém a validação de mídia e as regras de organização. A previsão não valida uma gravação
real no dataset. Confira a ACL antes de habilitar as cópias.

Em **Configuração → Varredura**, clique em
**Desativar TESTE** e confirme. Use **Varrer origens** para a operação
manual. A simulação em andamento termina como simulação. **Ativar TESTE**
torna simulações as varreduras operacionais que ainda estão na fila e
exige aguardar o fim de operações reais em andamento. **Scan interval** em zero mantém
execução manual. A automação exige uma regra confirmada e evidência de
português, e cópias ambíguas passam por aprovação.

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
`rag-indexer` 0.1.10 ou posterior, selecione **Host Path dataset** em
**Anime export source** e informe o mesmo dataset em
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
A partir do chart 0.2.15, o banco usa SQLite WAL. Use o PVC padrão ou
um dataset local do TrueNAS em **Data**. Para copiar o arquivo do banco
manualmente, pare o app primeiro. Durante gravações, o painel consulta
o último estado confirmado. Se uma consulta exceder a espera por
contenção, a API responde HTTP 503 com uma mensagem em JSON.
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

## Registro técnico da publicação 0.1.1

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

## Triagem de origens misturadas

A versão 0.2.0 registra downloads por categoria. Os títulos explicitamente
excluídos e arquivos auxiliares ficam em **Triagem dos downloads**.
Vídeos de identidade incerta aguardam confirmação na **Central de
Resolução**. Software, jogos e instaladores são classificados pelo nome
e extensão. Arquivos originais permanecem somente leitura.

Em **Inventariar biblioteca**, o app registra os caminhos atuais sem
alterá-los. A varredura também atualiza esse inventário. Nomes são
normalizados e comparados com candidatos da biblioteca. A correspondência
de grupo é uma evidência adicional. O percentual exibido é similaridade,
não probabilidade de que o arquivo seja anime. Selecione um exemplo
para reaproveitar o diretório e o padrão de nome. A prévia mostra o
caminho que seria usado. Nomes semelhantes e dados da IA não autorizam
cópia. Uma regra ativa confirmada pode automatizar episódios regulares
com legenda validada. Desative ou exclua regras pelo painel ou API.

### qBittorrent

Configure a URL WebUI e um Secret com `QBIT_USERNAME` e `QBIT_PASSWORD`
quando o servidor exigir login. Em cada origem mapeada, informe o caminho
equivalente **dentro do contêiner do qBittorrent**. Com a opção de exigir
conclusão ativa, downloads não confirmados, incompletos ou com a API
indisponível ficam bloqueados na origem mapeada. Origens sem mapeamento
continuam usando estabilidade do arquivo. A consulta utiliza o estado do
torrent como condição de processamento; títulos, tags e categorias não
classificam automaticamente todos os arquivos do pacote como anime.
[Contrato da API WebUI](https://github.com/qbittorrent/qBittorrent/wiki/WebUI-API-%28qBittorrent-5.0%29)

### Compactados

Deixe **Extract supported formats** vazio para apenas registrar pacotes.
Para habilitar, preencha `.zip,.tar,.tar.gz,.tgz`. A extração seleciona mídia
e legendas, processa um pacote por vez e usa o volume temporário. Configure
o limite total expandido, a reserva de espaço e o tempo máximo. Arquivos
aninhados são ignorados. Pacotes incompatíveis, protegidos ou inseguros
ficam na Central de Resolução. Para aprovar um membro, mantenha o pacote
na origem até a cópia. A extração é repetida em área temporária com
conferência da identidade do arquivo.

Os downloads ainda pendentes ficam fora do RAG. O exportador inclui
cópias registradas e regras ativas confirmadas no SQLite.

| Operação | API autenticada |
| --- | --- |
| Triagem e busca por categoria | `GET /api/downloads?category=archive` |
| Inventário incremental | `POST /api/tasks/inventory` e `GET /api/inventory` |
| Prévia do destino | `POST /api/approvals/{id}/preview` com o mesmo corpo da aprovação |
| Reprocessar sem cópia automática | `POST /api/approvals/{id}/reprocess` |
| Alterar, desativar ou excluir regra | `POST /api/rules` com `pattern` e `action` |

Para atualizar da versão 0.1.1, preserve o PVC ou o dataset do SQLite.
As tabelas adicionais são criadas na inicialização. O estado anterior
de aprovações permanece, mas arquivos cuja classificação ainda é
desconhecida exigirão a confirmação **Confirmo que é anime**.


## Registro técnico da publicação 0.2.0

- Código e tag verificada. `a8ba6fc24e95de8f4ef7dce81972826c1e31d322`, `anime-organizer-v0.2.0`.
- O chart usa `harbor.mattioli.dev.br/rag/anime-organizer:v0.2.0@sha256:2f06c86bb56e272765cc795a61a127e03761b8065d5f18ed23f283ceb7ad1d53`. O GHCR e o Harbor apontam para o mesmo
  digest amd64. [Release GitHub](https://github.com/guigpm/Charts-Extras/releases/tag/anime-organizer-v0.2.0)
- A CI executou a suíte de 16 testes no contêiner. A migração real de
  uma base 0.1.1 descartável preservou registros pendentes e regras.
  A homologação com o qBittorrent e a biblioteca do NAS segue pendente.


## Inclusões e exclusões no painel

No chart 0.2.6, use **Classificação** no resultado do TESTE ou na triagem
para indicar que um vídeo é episódio, filme ou especial de anime, ou
excluí-lo como filme ou série de outra categoria. A seção **Inclusões e
exclusões** permite alterar o tipo ou voltar o arquivo para revisão.
A escolha é persistida por origem e caminho e pode ser feita em TESTE.
A classificação não copia arquivos. Após a varredura operacional, revise
o destino e aprove a cópia. Para um filme de anime, preencha a série
associada e o ano se quiser a numeração por ano no diretório S0.

Os títulos de exemplo foram removidos do formulário e não são usados
como exclusões padrão. Casos sem regra confirmada ficam para revisão.

## Correspondências com pastas da biblioteca

A partir do chart 0.2.23, a varredura compara o título com o nome das
pastas existentes. Nomes exatos têm 100%. Complementos reconhecidos,
como ano entre parênteses, são classificados separadamente. Variações
ortográficas usam similaridade de Levenshtein acima de 90%. Se a busca
local não encontrar nome exato ou com complemento, o app consulta as
fontes configuradas para séries ou filmes e compara os nomes alternativos
retornados. A partir do chart 0.2.24, o primeiro provedor habilitado
que tiver uma pasta correspondente determina as sugestões de metadados.
Se não houver pasta compatível, o próximo provedor é consultado.
A ordem vem de **Configuração → Fontes de metadados** e é separada
para **Séries** e **Filmes**.

A consulta automática e a manual compartilham o cache SQLite de Data.
O cache distingue provedor, título normalizado e tipo. Uma resposta com
resultados dura sete dias. Uma resposta válida sem resultado dura seis
horas. Falhas ficam de fora do cache. A prioridade é aplicada mesmo
quando as respostas vêm do cache, inclusive depois de reiniciar o pod.

Abra **Pastas correspondentes** nos resultados do TESTE ou na revisão.
A seção lista a pasta, a similaridade, o tipo de correspondência e a
fonte. Na revisão, **Usar pasta** seleciona o nome existente sem trocar
a temporada. A sugestão pode vir preenchida quando há um melhor
candidato isolado. Empates e resultados de metadados ambíguos ficam para
revisão. As regras aprendidas têm prioridade. Inicie um novo TESTE
para gerar essas sugestões em itens já registrados em um checkpoint anterior.

## Fontes de metadados por prioridade

A partir do chart 0.2.7, abra **Fontes de metadados** no site. Ative e
ordene as fontes separadamente para **Séries** e **Filmes**. Em seguida,
use **Consultar fontes** no vídeo da triagem ou da prévia. Você pode
ajustar o título antes da busca. A escolha fica salva no SQLite.

- **AniDB** consulta um catálogo público de títulos e aliases, mantido
  em memória durante a sessão do app. O catálogo identifica títulos
  associados a anime e não informa se a obra é filme ou série.
- **AniList** busca títulos com tipo anime e consulta formato e ano.
  São apresentados apenas resultados de título exato compatíveis
  com o grupo escolhido. [API AniList](https://docs.anilist.co/guide/graphql/queries/media)
- **TMDB** busca filmes ou séries conforme a escolha do usuário.
  Configure um Secret no namespace do app com a chave `TMDB_TOKEN`
  e selecione-o no formulário. O resultado do TMDB não confirma, por
  si só, que um título é anime. [API TMDB](https://developer.themoviedb.org/docs/search-and-query-for-details)

A busca passa para a próxima fonte se a anterior falhar, não encontrar
um título exato ou retornar candidatos ambíguos. Um resultado único de anime com
formato encerra a busca. Os resultados aparecem como evidência. A
classificação e a aprovação da cópia continuam separadas.

## Se ficar em Deploying

A versão 0.2.5 usa uma imagem do Harbor que exige autenticação para pull.
A partir do chart 0.2.7, **Image registry** usa GHCR público por padrão.
Para continuar usando o Harbor, selecione-o e configure **Registry pull
Secret** no namespace da aplicação. O digest da imagem é o mesmo.

O estado Deploying sozinho não mostra a causa. Consulte os eventos do
pod e dos volumes no Shell do NAS. Exemplos, assumindo o nome de
instalação `anime-organizer`:

```sh
k3s kubectl -n ix-anime-organizer get pods,pvc
k3s kubectl -n ix-anime-organizer get events --sort-by=.lastTimestamp
k3s kubectl -n ix-anime-organizer logs deployment/anime-organizer --tail=80
```

`ImagePullBackOff` indica falha de pull. Um PVC `Pending` ou um
`FailedMount` aponta para o armazenamento. Logs do processo ajudam
quando o contêiner chegou a iniciar.

## Início e análise

A partir do chart 0.2.28, **Início** mostra as dez cópias mais recentes
registradas como novas no histórico. **Análise** reúne os botões para
varrer origens e executar TESTE, além de fila, progresso, resultados,
histórico e busca de arquivos analisados.

Abra **Análise** para ver a tarefa atual, o
diretório durante a contagem e o arquivo durante a análise. Quando a
etapa tiver um total conhecido, o painel mostra quantos arquivos já
passaram, a porcentagem e o tempo restante aproximado em horas, minutos e segundos. A estimativa
aparece após três arquivos concluídos e pode oscilar com arquivos
maiores, compactados ou OCR. A contagem, consultas externas e geração
do relatório aparecem como etapas sem total conhecido.

Em **Configuração → Varredura**, escolha de **1 a 16** threads de análise e clique em
**Salvar**. O padrão é **2**. A configuração é gravada no SQLite de
**Data** e entra em vigor na próxima varredura, inclusive no TESTE.
A leitura, o hash e o probe de arquivos são paralelos. As decisões
e cópias são aplicadas em ordem. O painel mostra o número de threads
da tarefa atual. Se o armazenamento já estiver saturado, use 1 e
compare a vazão antes de aumentar.

Em **Configuração → Varredura → Pastas a ignorar nas origens**, informe
um nome de pasta por linha, por exemplo `incomplete` ou `temp-downloads`.
A comparação usa o nome inteiro sem diferenciar maiúsculas e minúsculas.
O scanner pula essas pastas e seus descendentes em qualquer nível das
origens na próxima varredura ou retomada. A biblioteca continua sendo
inventariada normalmente.

Em **Análise → Fila**, use **Remover da fila** para cancelar
uma tarefa pendente. Ela permanece no histórico com status **Cancelada**.
O comando fica disponível até a tarefa começar a executar.

### Logs da biblioteca

A partir do chart 0.2.26, a aba **Logs** mostra os eventos em tabela
com data e hora, evento, varredura, anime, origem, destino, regra
aplicada e extensão. Filtre por número e texto ou use **Ver logs**
diretamente no histórico. **Novas adições** mostra cópias concluídas.
Duplicatas e conflitos têm filtros e cores próprias. Para TESTE, use
**Cópias previstas (TESTE)**. Aprovações manuais aparecem como
**Manual**. Eventos antigos continuam disponíveis, mas não têm
número de varredura quando esse vínculo ainda não era gravado.

No chart 0.2.27, a tabela também tem a coluna e o filtro **Status**.
**Novo** indica uma cópia concluída. **Esperando análise** cobre arquivos
incompletos ou bloqueados no momento da varredura. **Aguardando revisão**
indica decisão humana pendente. **Não copiado** registra itens pulados.
**Já na biblioteca**, **Conflito** e **Previsto em TESTE** completam a
lista. **Substituído** é reservado a um evento de sobrescrita efetiva.
A política atual de cópia preserva o arquivo existente.

Em **Histórico de execuções**, pesquise pelo número, tipo, status ou erro.
**Arquivos analisados** permite buscar por nome, destino, hash de amostra
ou SHA-256 completo. **Só duplicados** filtra os arquivos confirmados
pelo hash integral. As origens aparecem numeradas e os caminhos são
relativos. Os registros representam a última análise de cada arquivo.

A partir do chart 0.2.19, a primeira análise registra o fingerprint
e um hash de amostras do início, meio e fim. Ela persiste a evidência
mesmo em TESTE. Em novas varreduras, atributos do vídeo, das legendas
e do OCR permitem reaproveitar a análise. Regras e destinos são
recalculados. Um SHA-256 completo já salvo continua válido para o
mesmo fingerprint.

O organizador procura candidatos com o mesmo tamanho na biblioteca,
inclusive cópias manuais renomeadas. Amostras diferentes eliminam
candidatos. A partir do chart 0.2.29, o TESTE rápido marca tamanho
e amostras idênticos como **Já na biblioteca por amostra** e não
pede revisão. Quando os hashes completos coincidem, a confirmação
aparece como **SHA-256 igual**.

Em **Configuração → Varredura**, marque **Confirmar candidatos por
SHA-256 completo em TESTE** para fazer a leitura integral. A mudança
vale ao iniciar ou retomar e atua nos próximos arquivos processados.
A operação real continua usando o SHA-256 completo para confirmar
duplicatas antes de tomar decisões sobre cópias.

A partir do chart 0.2.25, as verificações integrais de candidatos
por amostra ficam para a etapa **Verificando candidatos na biblioteca**.
Antes dessa etapa, os arquivos sem candidato são analisados e encaminhados
para aprovação ou para cópia, conforme as regras de automação. A
verificação posterior registra cópias idênticas sem duplicá-las. Se o
conteúdo divergir, o arquivo segue o fluxo de análise e revisão. Em
TESTE rápido a confirmação integral continua desativada.

O organizador guarda padrões observados de pasta, temporada e nome
quando o número do episódio da origem bate com o exemplo da biblioteca.
A revisão e a prévia usam a sugestão em episódios novos. Regras explícitas
têm prioridade. Destinos ambíguos do mesmo nível de evidência exigem
escolha manual. Um novo TESTE permite aprender com itens já concluídos
em execuções antigas. O app não infere deslocamentos de numeração.

Ao copiar, o app calcula o SHA-256 na mesma leitura que grava o destino.
Com a verificação de cópia habilitada, o app relê o destino temporário
para confirmar o conteúdo antes de publicá-lo.

### Retomada do TESTE

Mantenha o mesmo PVC ou dataset de **Data** ao atualizar. A partir do
chart 0.2.18, cada execução de TESTE mantém o inventário e os resultados
já confirmados em um checkpoint. Na retomada com o mesmo número, o app
enumera as origens e confere o fingerprint dos itens concluídos pelos
metadados do arquivo. Os itens intactos entram no progresso como
**retomados**. Itens novos ou alterados voltam para análise.

O inventário da biblioteca e as regras são os da execução retomada.
Inicie um novo TESTE para atualizar essas informações. O checkpoint
é removido quando o relatório e a conclusão forem gravados.
Execuções iniciadas antes do chart 0.2.18 ainda precisam construir
o primeiro checkpoint, mas podem aproveitar SHA-256 e evidências
que já estavam no SQLite de Data. Execute **Varrer origens** depois
de desativar TESTE para montar o plano operacional.

### Gravações de análise pendentes

A partir do chart 0.2.16, o app tenta gravar cada análise até três
vezes, com três segundos entre tentativas se o SQLite estiver
ocupado. Se o bloqueio persistir, o resultado vai para
`pending-analysis/<identidade>/<SHA-256>.json` em **Data**.
A identidade separa origens e caminhos que têm o mesmo conteúdo.

A fila roda quando não há tarefas normais. Antes de gravar, o app
verifica se o arquivo ainda tem o mesmo fingerprint. Uma varredura
pode reaproveitar o resultado diretamente da fila, inclusive após
reiniciar. A fila guarda análises, sem executar cópias, aprovações ou
exportações. Preserve **Data** durante upgrades e backups.

A partir do chart 0.2.17, o app usa uma gravadora SQLite dedicada
em paralelo às threads de mídia. Com quatro threads configuradas,
quatro analisam arquivos e uma processa a fila de gravações. Os
resultados de análise entram na fila persistente antes da tentativa
de commit. O relatório aguarda a confirmação das gravações necessárias
para ficar consistente.

A fila em memória da gravadora também recebe inventário, classificação,
configuração e transações do painel. A API aguarda a confirmação da
transação quando a resposta depende dela. Aprovações e exportações
preservam seus limites transacionais e podem ocupar a gravadora enquanto
publicam arquivos. Se houver um atraso prolongado, o coordenador limita
a 256 as finalizações pendentes para conter o uso de memória.

Em **Triagem**, revise downloads e classificações. **Biblioteca**
reúne o inventário e os arquivos organizados. **Configuração** reúne
o modo TESTE, as threads, as fontes de metadados e as regras aprendidas. A interface usa Bootstrap servido pelo próprio app
e funciona sem CDN no navegador. [Bootstrap](https://getbootstrap.com/docs/5.3/getting-started/introduction/)

### Classificação manual

Escolha a categoria do vídeo e clique em **Salvar classificação**. A seleção
fica visível imediatamente e permanece ao recarregar a página. Status e
destino no resultado do TESTE são recalculados na próxima varredura.
Selecione e salve **Deixar para revisão** para retirar a decisão manual.

### Ignorar arquivos e pastas

Em **Classificação**, selecione **Ignorar este arquivo** ou **Ignorar a pasta
de origem e suas subpastas**. A regra vale para o caminho escolhido dentro
da origem atual. A opção de pasta aparece para itens dentro de uma pasta.
Para desfazer, abra **Inclusões e exclusões**, clique em **Remover da lista
de ignorados** e execute outra varredura. Os arquivos permanecem em disco.

### Grupos da Triagem

A aba **Triagem** mostra **Possíveis animes (episódios e especiais)**,
**Possíveis filmes** e **Outros e indefinidos**. As seções também aparecem
no modo TESTE. A classificação manual tem prioridade sobre a indicação
pelo nome do arquivo. Um filme de anime fica na seção de filmes.

A Triagem abre em **Animes**. Use **Filmes**, **Outros** e **Inclusões e
exclusões** para acessar as demais listas. Atualizar os dados mantém a
aba escolhida. O agrupamento também se aplica ao modo TESTE.

### Regras observadas e aplicação em lote

Em **Configuração → Regras e sugestões**, confira as regras ensinadas e
as sugestões encontradas nas suas cópias. A interface mostra o critério,
o exemplo de destino e se a correspondência foi confirmada por SHA-256
ou por amostras. Sugestões conflitantes aguardam revisão.

Edite o nome, a temporada e a pasta de destino para usar, por exemplo,
`S01` na origem e `Season 01` na biblioteca. Excluir registra o critério
para que ele não volte como sugestão. Nenhum arquivo é removido.

Com TESTE desativado, **Ativar e aplicar agora** enfileira uma operação
sobre os arquivos já pendentes que atendem à regra. Consulte **Análise →
Histórico de execuções → Ver logs** para acompanhar cópias, duplicados
e conflitos. Rode **Varrer origens** antes se quiser incluir arquivos
que ainda não foram analisados.

### Aprendizado automático a partir da biblioteca

Com **Automatically organize confirmed rules** habilitado no chart e TESTE
desativado, **Varrer origens** aprende e aplica regras sem aprovação individual.
A varredura usa correspondências SHA-256 ou uma pasta única de temporada com
pelo menos dois episódios numerados e um padrão de nome consistente.
**Configuração → Regras e sugestões** identifica as regras automáticas e
mostra seus exemplos. Amostras e destinos conflitantes continuam para
revisão. Quando o nome traz apenas o número de episódio, o app aprende a
temporada pela pasta de destino se houver dois episódios distintos do
mesmo título e grupo, com nomes consistentes em uma única pasta. Só copia
automaticamente se houver uma versão compatível com esse padrão. As cópias continuam sujeitas à confirmação da
legenda, ao estado do arquivo de origem e à proteção contra sobrescrita.

### Painel no celular

Nomes e caminhos longos quebram linha. A aba **Logs** empilha os campos de
cada evento em telas estreitas e mostra a tabela no computador.

### Busca e novidades na Triagem

Busque na aba selecionada por anime, arquivo ou origem. Em **Animes**,
use **O que mostrar** para separar episódios novos de temporadas
existentes, temporadas novas e possíveis animes novos. Os filtros usam
o inventário da última varredura. Destinos ou numerações indefinidos
continuam disponíveis em **Todos os animes**. Selecione o título para
abrir os detalhes e as ações. O modo TESTE oferece os mesmos filtros.

### Temporadas novas e substituições HEVC

Com automação habilitada e TESTE desativado, a varredura procura
continuações de títulos presentes na biblioteca. A ordem de fontes
em **Configuração → Fontes de metadados → Séries** é respeitada.
O AniDB usa aliases com número de temporada. O AniList pode usar uma
prequela encontrada no inventário para identificar a temporada seguinte.

Em **Substituições**, selecione uma versão menor por episódio de uma
temporada e confirme **Substituir selecionados**. A tarefa aparece
em **Análise** e os resultados em **Logs**. O app exige a mesma extensão,
verifica os codecs e mantém o caminho original. Cada original é guardado
em um arquivo oculto `.anime-backup-*` da pasta. A economia indicada
é a diferença de tamanho entre os vídeos. O backup ocupa espaço até ser
removido pelo administrador.

### Agente de IA para identificação de animes

Na seção **Ai** do chart, configure a URL compatível com OpenAI,
terminando em `/v1`, e o nome do modelo. Para o RAG Gateway deste
catálogo, use `http://rag-gateway.ix-rag-gateway.svc.cluster.local:8000/v1`
e um alias autorizado, como `mattioli-assistant`. Quando o endpoint
exigir autenticação, informe um Secret no namespace do app com a chave
`AI_API_KEY`. Em **Fontes de metadados → Séries**, habilite o AniList.

O agente recebe títulos e candidatos do inventário para verificar
a identidade. Uma resposta ambígua mantém o item na Triagem. O Romaji
é padrão para pastas novas, com sufixo para apelidos distintos confirmados.
Para vagas livres, a automação exige legenda PT/PT-BR confirmada,
compara vídeo, compara áudio e resolve empates por critérios estáveis.
Arquivos que disputam um episódio existente continuam para revisão.

Em **Policy**, habilite a cópia automática e defina **Scan interval in
seconds** (por exemplo, 900) para varreduras recorrentes. Com TESTE
desativado, as novas regras são salvas durante a operação. Quando o
dataset RAG está configurado, o app atualiza o catálogo exportado.

Em **Configuração → Agente de IA**, clique em **Testar agente** para
verificar o endpoint, a autorização do modelo e a validação de títulos.
O teste funciona em modo TESTE e usa um exemplo de alias conhecido.

A partir do chart 0.2.43, a referência ao Secret de IA é opcional para
inicializar o pod. Depois de corrigir ou criar o Secret, reinicie o pod
para carregar a credencial e use **Testar agente**.

A partir do chart 0.2.45, cole o token em **Ai → Gateway API key**.
O chart administra o Secret e usa esse campo antes de uma eventual
referência externa. O formulário mascara o token.
