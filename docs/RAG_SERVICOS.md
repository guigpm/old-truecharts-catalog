# Instalação do RAG Indexer e Gateway

Consulte também a [revisão integrada](RAG_REVISAO.md), com a ordem de
instalação, os cinco apps e o procedimento de rollback.

O Indexer e o Gateway operam em paralelo aos apps existentes. O Indexer
monta as fontes autorizadas e grava na coleção versionada
`mattioli_knowledge_v1`. O Gateway recupera contexto antes da geração,
com escopos por chave e embeddings no Ollama do NAS. Preserve o ChromaDB
e as conexões atuais enquanto o piloto estiver em homologação.

O [código e os testes](../.extras/rag-services/README.md) vivem em
Charts-Extras. As imagens 0.1.5 estão no GHCR e foram verificadas para
`linux/amd64`. Veja a [release com os digests](https://github.com/guigpm/Charts-Extras/releases/tag/rag-services-v0.1.5).
O [guia de homologação](../.extras/rag-services/INSTALACAO.md)
também descreve a alternativa de instalação isolada com Helm.

## Imagem em upgrades

A partir dos charts Gateway 0.1.4 e Indexer 0.1.7, a opção padrão
**Verified image included with the chart** usa o digest empacotado da
versão instalada. Atualize o chart para receber a imagem correspondente.
Se você já usava Harbor ou outra referência personalizada, selecione
**Custom image reference** e informe-a no novo campo. Esse modo fixa a
referência que você escolher. Preserve o Registry pull Secret quando o
registry exigir autenticação.

## Modelos e permissões

| Alias | Modelo Ollama | Contexto inicial |
| --- | --- | ---: |
| `mattioli-assistant` | `qwen3:8b` | 16384 |
| `mattioli-dev` | `qwen2.5-coder:7b` | 16384 |
| `mattioli-reasoning` | `gpt-oss:20b` | 8192 |
| `mattioli-infra` | `qwen3:8b` | 16384 |

O limite inicial de saída é 2048. Os quatro aliases usam o Ollama do NAS
por padrão. **Custom model routes** substitui a lista padrão quando
preenchida e mantém `mattioli-infra` como alias de compatibilidade. Inclua
uma linha para cada alias desejado. Preencha **Alternative Ollama URL**
apenas para os modelos que devem usar outro backend. As opções antigas de
backend secundário e JSON continuam funcionando com a lista vazia.
Valores salvos de contexto e limites têm precedência no upgrade.

Em uma instalação nova com Secret gerenciado, **Authorized model aliases**
em branco autoriza os aliases configurados para a chave principal. No
upgrade, o campo em branco preserva os aliases e escopos salvos. Para
liberar novos aliases, edite a lista do grant correspondente. Se o
Secret for externo, acrescente os aliases ao campo `models` do grant
desejado. Grants externos sem esse campo conservam os aliases legados.

O chart `ollama-rag` aceita os quatro downloads em **Models to download**.
Em uma instalação nova, adicione `qwen3:8b`, `qwen2.5-coder:7b`,
`gpt-oss:20b` e `bge-m3` se ainda não estiverem instalados. Se a limpeza
estiver habilitada, mantenha também todos os outros modelos desejados.
Configure no Ollama janelas iguais ou maiores que as usadas no Gateway.

## Preparar o TrueNAS

Em **Credentials**, mantenha **Create and manage Secret** para uma
instalação nova. O TrueNAS cria o namespace do aplicativo, e o chart
cria o Secret nesse namespace com as credenciais informadas.

| App | Campos no modo gerenciado | Secret criado |
| --- | --- | --- |
| Indexer | Qdrant API key, com escrita na coleção | `rag-indexer-auth` com `QDRANT_API_KEY` |
| Gateway | Qdrant read-only API key, Gateway API key, Authorized scopes e Authorized model aliases | `rag-gateway-auth` com `QDRANT_READ_ONLY_API_KEY` e `GATEWAY_KEYS_JSON` |

No Gateway, use listas separadas por vírgula. Por exemplo, escopo
`knowledge` e aliases `mattioli-infra,mattioli-dev`. Acrescente
`repositories` apenas para clientes autorizados a consultar essas
fontes. O chart monta um grant da chave Bearer informada para os escopos e aliases
selecionados.

Para uma instalação existente na versão 0.1.0, mantenha **Use existing
Secret** e o nome já utilizado. O upgrade sem novos valores preserva a
referência anterior. Esse modo aceita um Secret preexistente no mesmo
namespace, com as mesmas chaves da tabela, inclusive JSON administrado
fora do chart. O chart recusa adotar um Secret externo que já use o
nome gerenciado. Para trocar de gerenciado para externo, escolha outro
nome para o Secret existente.

Em upgrades do modo gerenciado, campos vazios reutilizam os valores
armazenados. Para rotação, informe apenas a chave ou lista que quer
alterar. A alteração reinicia o pod para recarregar as variáveis.
Para rotação de um Secret externo, faça rollout do Deployment após
editar a credencial.

**Campos password mascaram a exibição. O histórico do Helm e os
Secrets do Kubernetes podem armazenar esses valores sem criptografia
em repouso**, dependendo da configuração do cluster. Restrinja acesso
aos backups e aos Secrets, e evite expor saídas de renderização e
depuração que mostrem o manifesto secreto.

- Se as imagens GHCR estiverem privadas, provisione um Secret de pull
  nos dois namespaces e informe-o em **Registry pull Secret**.
- Em caso de TLS do Qdrant com CA privada, monte um Secret com
  `ca.crt` usando o campo **Optional trusted CA Secret** e configure
  a URL em HTTPS. Use DNS do Service nos endpoints internos.
- Se a NetworkPolicy do Qdrant estiver ativa, permita o pod
  `app.kubernetes.io/name=rag-indexer` em `ix-rag-indexer` e o pod
  `app.kubernetes.io/name=rag-gateway` em `ix-rag-gateway`.

## Instalar pelo catálogo

1. Atualize o train **stable** e instale `rag-indexer`. Selecione o dataset
   `/mnt/SSD/NAS-AI/knowledge` e, se autorizado, o de repositórios
   `/mnt/SSD/NAS-AI/repositories`. Ambos são montados como somente
   leitura. Se não for indexar repositórios, selecione **Repositories
   source → Disabled**. Para Host Path, selecione um diretório abaixo da
   raiz do pool, como `/mnt/SSD/NAS-AI/repositories`. Use
   `/mnt/SSD/NAS-AI/indexer` para o estado ou um PVC.
   Valide leitura e travessia nas fontes e escrita no estado para o
   UID/GID configurado em **Permissions**. O padrão é `10001:10001`.
   Se a ACL já concede acesso a TrueNAS apps, configure UID e GID
   `568`. Se houver arquivos SQLite, WAL ou lock anteriores, confira
   se a identidade escolhida pode abri-los para escrita. A mensagem
   de erro da aplicação 0.1.3 cita o UID padrão, mesmo quando o chart
   configura outro ID.
2. Confira o log do Indexer. Ele varre a cada 60 segundos, usa chunks de
   1024 caracteres com sobreposição de 150 e gera vetores BGE-M3
   de 1024 dimensões. O escopo das fontes de documentos é `knowledge`.
   Repositórios, quando montados, usam o escopo `repositories`.
3. Instale `rag-gateway` na mesma coleção, com o endpoint de embeddings
   do NAS. O Service padrão fica em
   `http://rag-gateway.ix-rag-gateway.svc.cluster.local:8000`.
   A porta 31800 é opcional em NodePort. Para clientes da LAN, publique
   via HTTPS e use a autenticação Bearer do Gateway.
4. Adicione uma conexão compatível com OpenAI na WebUI e um provider
   `rag-nas` no OpenCode. Use a URL do Gateway seguida de `/v1` e
   selecione `mattioli-infra` ou `mattioli-dev`. O alias
   `mattioli-reasoning` fica disponível quando o backend secundário está
   configurado e anuncia `gpt-oss:20b`.

## Validar

Copie um Markdown sintético para o dataset, aguarde a indexação e faça
uma pergunta em uma conversa nova. Verifique a fonte e repita após editar
o arquivo. Teste uma credencial com outro escopo, streaming SSE e
chamadas de ferramentas. As citações podem ser mostradas no texto. A
exibição do campo adicional `rag_sources` depende do cliente.

O teste local usou um Qdrant real descartável, com Ollama simulado.
A homologação do modelo real, da interface de Apps do TrueNAS e da
experiência nos clientes fica registrada no [TODO](../TODO.md).
