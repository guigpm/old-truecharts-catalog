# Mattioli Anime Organizer

Instale em datasets separados. Use a simulação com mídia sintética antes
de conectar a biblioteca real. [Guia de instalação e operação](https://github.com/guigpm/old-truecharts-catalog/blob/main/docs/ANIME_ORGANIZER.md)

- Informe pelo menos uma origem. Todas são montadas somente para leitura.
- Selecione o dataset de cópias e conceda leitura das origens e gravação nos
  destinos ao UID/GID selecionado. O padrão é 568.
- Informe a senha do administrador ou o Secret `ADMIN_PASSWORD`.
- Use Ingress HTTPS com um Secret TLS para acesso pela rede.
- Use um dataset separado em RAG export dataset para alimentar o Indexer
  no escopo `animes`.

Os extras usam `S0` por padrão. Filmes associados podem usar o ano como
episódio e conflitos de numeração aguardam aprovação.

Na versão 0.2.0, use **Central de Resolução** para rever conteúdo misturado
e escolher exemplos do inventário da biblioteca. Configure extração de
ZIP/TAR e acesso de leitura ao qBittorrent apenas se necessário.
