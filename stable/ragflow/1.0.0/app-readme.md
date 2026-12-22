# RAGFlow no TrueNAS

O chart instala a aplicação oficial com **Infinity**, MySQL, Silo
compatível com S3, Kvrocks e NATS JetStream. Cada dependência usa um
PVC próprio ou um dataset existente, escolhido separadamente. O perfil
usa CPU e a imagem Infinity x86-64-v3 requer AVX2, disponível no Ryzen
9 5900X. As dependências ficam na rede do cluster. A política opcional
restringe ingress a pods do próprio release quando o CNI aplica a regra.
O chart mantém os PVCs anotados para retenção ao remover o release.

O portal HTTP usa o NodePort **30902**, com ClusterIP como alternativa.
Forneça a senha inicial de administração no formulário e prepare o
cadastro web antes de importar dados. Para a avaliação, limite o
acesso à LAN e feche novos cadastros após configurar os usuários.
A porta administrativa interna, o sandbox privilegiado e o socket
Docker ficam fora do chart. Alterar a senha de bootstrap no formulário
não altera uma conta existente na base.

Sugerimos PVCs no primeiro teste. Para Host Paths, crie diretórios
exclusivos sob, por exemplo, `/mnt/SSD/NAS-AI/ragflow/` para `mysql`,
`infinity`, `minio`, `kvrocks` e `nats`. Ajuste escrita conforme a
imagem de cada dependência. Evite compartilhar os caminhos com outros
apps. O Infinity usa um buffer conservador conforme a configuração
oficial incluída. O piloto tem limite de 8 GiB para a aplicação, 12 GiB
para Infinity e limites menores para as demais dependências.

O formulário sugere os modelos `qwen3:8b` e `bge-m3` no Ollama do NAS
para o bootstrap. Confirme o provider e os modelos em **Settings →
Model Providers** na UI. O RAGFlow usa seu próprio mecanismo de busca e
não precisa do Qdrant existente. Crie uma base descartável, importe um
documento e valide busca, referências, atualização e exclusão. Para o
OpenCode, valide um endpoint de chat compatível com OpenAI da base de
teste, incluindo SSE e ferramentas.

[Configuração oficial da versão 1.1.0](https://github.com/infiniflow/ragflow/tree/v1.1.0/docker)

O JetStream reserva vários streams. O PVC NATS padrão é 16Gi com
orçamento de 12GiB. Garanta espaço livre no dataset NATS se usar Host Path.
