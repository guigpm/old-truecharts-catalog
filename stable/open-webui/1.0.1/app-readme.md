# Open WebUI para RAG

Instale primeiro o Ollama e baixe `bge-m3`. Com o release `ollama-rag`
no namespace `ix-ollama-rag`, use o endereço padrão do formulário.
Para outros nomes, consulte o Service e informe sua URL interna no formato
`http://<service>.<namespace>.svc.cluster.local:11434`.

O Web Portal abre a interface HTTP na porta 30880 do NAS por padrão. Use
uma rede local confiável. Em ClusterIP, acesse por um proxy interno ou por
port-forward. Na primeira visita, crie a conta administradora. O primeiro
cadastro funciona com novos cadastros desabilitados nesta versão. Mantenha
essa opção desabilitada para restringir a criação de contas.

O PVC ou dataset local contém SQLite, ChromaDB, arquivos enviados e a chave
de sessão gerada pelo aplicativo. Faça backup de todo o diretório montado em
`/app/backend/data`. A imagem padrão roda com UID 0. Para fornecer a chave
de sessão por Secret, configure seu nome no formulário. O Secret deve
existir no mesmo namespace e conter a chave `WEBUI_SECRET_KEY`.

Crie uma base em Workspace > Knowledge, importe um Markdown de teste,
anexe a base ao chat e peça uma informação presente no documento com
citação da fonte. As configurações administrativas persistentes podem
prevalecer sobre o formulário após a primeira inicialização. Para editar
conexões ou embeddings depois disso, confira as configurações na interface.

ChromaDB é o backend padrão. Para Qdrant, informe a URL REST e o nome de
um Secret no mesmo namespace com a chave `QDRANT_API_KEY`. Faça backup e
reindexe os documentos ao trocar de backend ou de modelo de embeddings.

## Conexão opcional ao RAG Gateway

O formulário permite habilitar uma conexão inicial OpenAI-compatible com
a URL interna do Gateway e uma chave direta mascarada ou um Secret existente
com `GATEWAY_API_KEY`. O chart preserva a conexão Ollama e a configuração
persistente da WebUI. Se a WebUI já armazenou suas conexões, adicione o
Gateway no painel **Admin → Settings → Connections**. Consulte o
[guia da revisão](https://github.com/guigpm/old-truecharts-catalog/blob/main/docs/RAG_REVISAO.md).
