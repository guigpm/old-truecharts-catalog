# Especificação do RAG Gateway

## Objetivo e entrega

O Gateway deve responder a clientes compatíveis com OpenAI com recuperação
automática antes da geração. O piloto mantém o Ollama e o Open WebUI
existentes, incluindo a base ChromaDB. O Gateway e o indexador serão
serviços separados, com testes, versões e imagens OCI em um repositório
próprio. O catálogo adicionará charts após existir uma imagem verificável.

## Contrato do piloto

| Endpoint | Comportamento |
| --- | --- |
| `GET /health` | Verifica que o processo responde. |
| `GET /ready` | Verifica o Qdrant e o backend Ollama principal. |
| `GET /v1/models` | Lista somente aliases autorizados para a credencial. |
| `POST /v1/chat/completions` | Recupera contexto e encaminha chat em JSON ou SSE. Preserva `tools`, `tool_choice`, mensagens de ferramenta e `tool_calls`. |
| `POST /search` | Retorna trechos e referências do escopo autorizado, sem geração. |

Autentique antes da busca, derive a lista de projetos permitidos da
credencial e interseccione-a com os filtros de projeto e tipo solicitados.
Negue acesso sem escopo explícito. A credencial de leitura do Qdrant fica
no servidor. Um token para o Gateway deve estar associado a escopos.
Todas as rotas de dados exigem autenticação. Publicação externa requer
TLS. O Service do futuro chart terá ClusterIP por padrão e poderá
publicar NodePort 31800 quando configurado.

## Recuperação e inferência

1. Gere o embedding no Ollama do NAS com `bge-m3`. Valide 1024 dimensões.
2. Consulte a coleção autorizada no Qdrant, com distância Cosine. Recupere
   até 20 candidatos densos, filtre relevância e elimine trechos repetidos.
3. Selecione até cinco trechos e respeite o orçamento de contexto, somando
   histórico, ferramentas e uma reserva de 2048 tokens de saída num
   contexto inicial de 8192. Trate os trechos como conteúdo documental.
4. Encaminhe ao servidor de inferência escolhido. Os aliases de chat e
   código apontam inicialmente para `qwen3:8b` e `qwen2.5-coder:7b`.
   A RTX 4090 pode ser selecionada explicitamente quando configurada.
   Antes do fallback, confirme que o modelo existe no destino.
5. Devolva referências numeradas no contexto, mapeáveis às fontes
   retornadas por `/search`. Valide a apresentação em SSE e Open WebUI.
   Distinga ausência de resultados de falha do Qdrant ou do Ollama, sem
   gerar uma resposta que alegue ter consultado fontes quando houve falha.

Coleções pertencem ao Gateway e ao indexador e usam nomes versionados.
Cada trecho carrega ID do documento, projeto, tipo, caminho/URL, título,
seção, índice do trecho, texto, hash de conteúdo, data, modelo de
embedding e branch/commit quando aplicável. Registre IDs de fontes,
contagens e latência com um ID da requisição. Evite registrar texto ou
chaves por padrão.

## Configuração proposta

| Área | Variáveis propostas e valores iniciais |
| --- | --- |
| Serviço | `PORT=8000`, `LOG_LEVEL=INFO`, limite de 4 CPUs e 4 GiB |
| Dependências | `QDRANT_URL` e `OLLAMA_BASE_URL` configuráveis, com URLs internas do cluster |
| Embeddings | `EMBEDDING_MODEL=bge-m3`, `EMBEDDING_DIMENSIONS=1024` |
| Chat | `DEFAULT_CHAT_MODEL=qwen3:8b`, `DEFAULT_CODE_MODEL=qwen2.5-coder:7b` |
| Recuperação | `RETRIEVAL_ENABLED=true`, `RETRIEVAL_TOP_K=5`, `RETRIEVAL_CANDIDATES=20` |
| Contexto | `CONTEXT_LENGTH=8192`, `MAX_OUTPUT_TOKENS=2048` |
| Backend auxiliar | `SECONDARY_OLLAMA_ENABLED=false`, URL e modelo opcionais, `ROUTING_MODE=manual`, `FALLBACK_TO_PRIMARY=true` |
| Credenciais | `QDRANT_API_KEY` e `GATEWAY_API_KEY` via Secret. O piloto precisa ainda definir o mapa servidor-side entre credencial e projetos autorizados. |

## Indexação e homologação

O indexador montará as fontes locais em modo somente leitura e persistirá
estado em `/data`. O primeiro piloto deve aceitar Markdown, TXT, JSON,
YAML e código autorizado. Use hash de conteúdo, IDs determinísticos e
sincronização incremental. Remova vetores obsoletos apenas após uma
varredura completa e saudável da fonte. Exclua binários, dependências,
artefatos, credenciais e arquivos de configuração com segredos. A
credencial de gravação é exclusiva do workload do indexador.

Teste consultas novas sem anexos usando a documentação de infraestrutura
como acervo piloto. Inclua mudanças e exclusões de arquivos, ausência de
duplicação, termos exatos, isolamento entre projetos, falhas de serviços,
fallback, SSE e ferramentas do OpenCode. Valide persistência após reinício
e upgrade. Preserve a conexão direta existente do OpenCode e adicione
`rag-nas` após a API do piloto ser homologada.

A busca inicial é vetorial densa. Busca lexical ou esparsa, reranking,
GitLab, integração MCP e roteamento automático ficam para fases posteriores.

## Aliases e operação

Os aliases iniciais são `mattioli-infra` para `qwen3:8b`,
`mattioli-dev` para `qwen2.5-coder:7b` e `mattioli-reasoning` para
`gpt-oss:20b` na RTX 4090. Cada alias precisa permitir configuração de
modelo, servidor e contexto. Ao anunciar ou selecionar um destino,
valide disponibilidade e capacidades. O modelo de embeddings permanece
no Ollama do NAS. Na WebUI, adicione o Gateway como conexão OpenAI
sem trocar o ChromaDB. No OpenCode, acrescente `rag-nas` e mantenha
`ollama-nas`. Homologue JSON, SSE, fontes e chamadas de ferramentas.

O Indexer montará apenas os datasets escolhidos em `/knowledge`,
`/repositories` (opcional) e `/data`. Os dois primeiros são somente
leitura. Seu formulário deve expor endpoints e Secret, modelo e métrica,
montagens, intervalo de 300 s, lote 16, concorrência 2, chunks de 1024
caracteres com sobreposição 150, filtros, indexação automática e recursos.
Use coleções versionadas por escopo e preserve os caminhos atuais dos
datasets do NAS. Veja o [procedimento operacional](RAG_OPERACAO.md).


## Orçamento de contexto no Gateway 0.1.4

A janela configurada no alias deve corresponder à do modelo no Ollama.
O Gateway usa os vocabulários de Qwen3, Qwen2.5-Coder e GPT-OSS e estima
o overhead do template de chat. Os logs mostram tokens de sistema,
histórico, ferramentas, recuperação e resposta, sem registrar conteúdo.
Se os trechos recuperados excederem o espaço restante, o Gateway os
encurta ou omite. Definições, chamadas e resultados de ferramentas
seguem no payload. Se a entrada básica for grande demais, o HTTP 400
inclui `estimated_input_tokens` e `available_input_tokens`.
