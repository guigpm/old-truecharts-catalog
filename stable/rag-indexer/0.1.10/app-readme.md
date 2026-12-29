# rag-indexer

Versão da aplicação **0.1.5**, chart **0.1.10**. A imagem é
fixada no digest publicado pelo Charts-Extras. Se o GHCR exigir
autenticação, configure um Registry pull Secret no namespace deste app.

Consulte o [guia de instalação no TrueNAS](https://github.com/guigpm/old-truecharts-catalog/blob/main/docs/RAG_SERVICOS.md)
para Secrets, datasets e validação.

Em **Credentials**, use **Create and manage Secret** para configurar
credenciais pelo formulário ou **Use existing Secret** para reutilizar
a configuração anterior. Campos password são mascarados no formulário.
A criptografia em repouso dos valores do Helm depende do cluster.

O grupo Diagnostics executa um Job em coleção de teste mediante um ID informado.

Em **Storage → Repositories source**, use **Disabled** para omitir repositórios.

Em **Permissions**, ajuste o UID/GID quando a ACL dos datasets usa outra
identidade. Se a ACL concede acesso ao usuário ou grupo TrueNAS apps,
use `568` nos dois campos. O padrão `10001:10001` é preservado.

Em **Image source**, a opção padrão **Verified image included with the
chart** usa a versão e o digest empacotados no chart em cada upgrade.
Para usar Harbor ou outra referência explícita, selecione **Custom image
reference** e informe a imagem em **Custom image reference**. A antiga
referência editável dá lugar a este seletor no primeiro upgrade.


Em **Anime export source**, use **Disabled** para omitir a exportação.
**Automatic** mantém o dataset válido salvo e ignora seletores vazios
ou na raiz do pool. Em **Host Path dataset**, selecione o dataset separado
que recebe a exportação Markdown do Anime Organizer.
