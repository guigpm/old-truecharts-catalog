# Pendências do catálogo

A lista acompanha o trabalho em aberto. Consulte [MEMORY.md](MEMORY.md) para decisões e verificações anteriores.

- [ ] Validar Harbor no TrueNAS SCALE 24.04. Instalar o [chart Harbor](stable/harbor/), confirmar que o registry consegue gravar no Host Path escolhido e testar login, push e pull.
- [ ] Validar o deploy completo do Immich v3 no TrueNAS. No [chart Immich v3](stable/immich-v3/), confirmar CloudNativePG, volumes, workers e ML, e fazer um upload de teste.
- [ ] Avaliar a atualização do Kasm com dados existentes. No [chart Kasm](stable/kasm/), verificar em uma cópia se a troca de imagem preserva a instalação e os dados do volume persistente.

- [ ] Validar o [Rundeck](stable/rundeck/) no TrueNAS SCALE 24.04. Instalar, fazer login e confirmar que um projeto e seu histórico sobrevivem ao reinício.
- [ ] Validar o [GitLab e seus runners](stable/gitlab/) no TrueNAS. Instalar com zero réplicas, cadastrar o runner, ativar duas réplicas e rodar pipelines de teste com Docker.
- [ ] Validar o [Qdrant](stable/qdrant/) no TrueNAS SCALE 24.04. Instalar pelo formulário, abrir o Web Portal em `/dashboard`, criar uma coleção com API key e confirmar que ela sobrevive ao reinício nos PVCs de dados e snapshots.
