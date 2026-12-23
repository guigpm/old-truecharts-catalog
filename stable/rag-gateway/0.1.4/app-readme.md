# rag-gateway

Versão da aplicação **0.1.4**, chart **0.1.4**. A imagem é
fixada no digest publicado pelo Charts-Extras. Se o GHCR exigir
autenticação, configure um Registry pull Secret no namespace deste app.

Consulte o [guia de instalação no TrueNAS](https://github.com/guigpm/old-truecharts-catalog/blob/main/docs/RAG_SERVICOS.md)
para Secrets, datasets e validação.

Em **Credentials**, use **Create and manage Secret** para configurar
credenciais pelo formulário ou **Use existing Secret** para reutilizar
a configuração anterior. Campos password são mascarados no formulário.
A criptografia em repouso dos valores do Helm depende do cluster.

O formulário aceita credenciais adicionais e um backend secundário opcional.

Em **Context length**, informe a mesma janela configurada no Ollama para
o modelo. Os tamanhos 8192, 16384 e 32768 foram testados. A versão 0.1.4
conta tokens de sistema, histórico, ferramentas e trechos separadamente.
O Gateway reduz o contexto recuperado para preservar as ferramentas e
a reserva de saída.

Em **Image source**, a opção padrão **Verified image included with the
chart** usa a versão e o digest empacotados no chart em cada upgrade.
Para usar Harbor ou outra referência explícita, selecione **Custom image
reference** e informe a imagem em **Custom image reference**. A antiga
referência editável dá lugar a este seletor no primeiro upgrade.
