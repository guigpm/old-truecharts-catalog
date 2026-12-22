# Instalação do RAG Indexer e Gateway

O Indexer e o Gateway operam em paralelo aos apps existentes. O Indexer
monta as fontes autorizadas e grava na coleção versionada
`mattioli_knowledge_v1`. O Gateway recupera contexto antes da geração,
com escopos por chave e embeddings no Ollama do NAS. Preserve o ChromaDB
e as conexões atuais enquanto o piloto estiver em homologação.

O [código e os testes](../.extras/rag-services/README.md) vivem em
Charts-Extras. As imagens 0.1.2 estão no GHCR e foram verificadas para
`linux/amd64`. Veja a [release com os digests](https://github.com/guigpm/Charts-Extras/releases/tag/rag-services-v0.1.2).
O [guia de homologação](../.extras/rag-services/INSTALACAO.md)
também descreve a alternativa de instalação isolada com Helm.

## Preparar o TrueNAS

- Crie as credenciais nos namespaces de cada app e informe o nome do
  Secret no formulário. `rag-indexer-auth` deve conter
  `QDRANT_API_KEY` com escrita. `rag-gateway-auth` deve conter
  `QDRANT_READ_ONLY_API_KEY` e `GATEWAY_KEYS_JSON`. O valor deste
  último mapeia chaves Bearer para escopos e modelos. Consulte o exemplo
  no README do serviço.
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
   leitura. Use `/mnt/SSD/NAS-AI/indexer` para o estado ou um PVC.
   Valide leitura nas fontes e escrita no estado para o UID/GID 10001.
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
