# AnythingLLM no TrueNAS

Instale pelo train stable com um volume próprio. O portal HTTP usa NodePort
30901 por padrão. O formulário também permite ClusterIP. Conclua o
onboarding e habilite autenticação na interface antes de usar dados reais.
Mantenha o serviço na LAN ou atrás de um proxy HTTPS autenticado.

O formulário sugere o DNS interno do Ollama, `qwen3:8b`, `bge-m3` e
contexto 8192. Confirme chat e embeddings nas configurações do AnythingLLM.
A interface pode persistir escolhas próprias no volume. Para uma comparação
isolada, mantenha LanceDB local. Se quiser testar Qdrant, use **uma instância
dedicada ao teste**. O AnythingLLM oferece operações de reset que afetam
coleções do backend. O campo **Dedicated test Qdrant URL** recebe o endpoint
dessa instância e a chave vem de um campo mascarado ou de um Secret com
`QDRANT_API_KEY`. A CA privada opcional deve conter `ca.crt`.

O PVC padrão de 20Gi guarda workspaces, SQLite, vetores locais e o arquivo
de configuração em `/app/server/storage`. Para Host Path, selecione um
dataset exclusivo, por exemplo `/mnt/SSD/NAS-AI/anythingllm`. O UID e GID
padrão são 1000. Confirme escrita pela identidade configurada. Migrar o
volume ou o banco vetorial envolve preparar os dados no destino.

Para avaliar, importe um documento sintético, pergunte em um workspace
novo e verifique a fonte. Teste a atualização de documentos com o recurso
de sincronização da versão usada. Para OpenCode, valide separadamente
o endpoint compatível com OpenAI, streaming e tool calls. Funcionalidades
de navegador que exijam privilégios extras ficam fora do piloto.

[Instalação oficial](https://docs.anythingllm.com/installation-docker/local-docker)
