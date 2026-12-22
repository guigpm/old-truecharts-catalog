# Qdrant 1.21.0 no TrueNAS SCALE

Atualize o catálogo e selecione `qdrant` no train `stable`. O chart 1.0.4
mantém a imagem oficial 1.21.0 publicada no chart 1.0.2 e roda uma instância.

## Upgrade e armazenamento

No primeiro upgrade do chart 1.0.0, mantenha **Automatic**, os tamanhos,
classes, credenciais e tipos de armazenamento existentes. Isso preserva
o Service LoadBalancer, suas portas e os nomes dos dois PVCs. Faça backup
e valide a coleção antes de trocar individualmente o destino de um volume.

| Volume | Mount | PVC padrão | Exemplo de dataset existente |
| --- | --- | --- | --- |
| Coleções | `/qdrant/storage` | `20Gi` | `/mnt/SSD/NAS-AI/Qdrant/storage` |
| Snapshots | `/qdrant/snapshots` | `10Gi` | `/mnt/SSD/NAS-AI/Qdrant/snapshots` |

Cada volume pode usar PVC ou Host Path. A classe padrão compartilhada é
`openebs-zfspv-default`. Os dois campos de override permitem classes
diferentes. Host Path monta um diretório existente e local. Crie o dataset
antes e verifique leitura e gravação pelo UID/GID 0 usado pela imagem
fixada, mesmo com as capacidades removidas do contêiner. Use permissões restritas ao
dataset. O Helm preserva PVCs existentes ao trocar para Host Path.
A troca monta o destino escolhido. Restaure ou copie os dados antes de
colocá-lo em serviço. Só mantenha uma instância gravando no mesmo destino.

## Rede e portal

Em instalações novas, **Automatic** cria um ClusterIP. Em modos explícitos,
o Service interno mantém REST em `6333/TCP` e gRPC em `6334/TCP`. Com
release `qdrant` no namespace `ix-qdrant`, o endereço interno em HTTP é
`http://qdrant.ix-qdrant.svc.cluster.local:6333`. Se a instalação legada
usava uma porta REST personalizada e continuar no modo Automatic, use essa
porta. Confira com `k3s kubectl -n ix-qdrant get svc qdrant`.

NodePort e LoadBalancer criam um Service `<release>-external` com REST e
gRPC selecionáveis separadamente. REST vem selecionado e gRPC desmarcado.
No NodePort, os padrões são 31633 e 31634, no intervalo 30000–32767. No
LoadBalancer, os valores iniciais são 6333 e 6334. O portal aponta para
`/dashboard` apenas quando REST é publicado. Em LoadBalancer, informe o
host do portal se o endereço externo for diferente do IP do nó. Para TLS,
use um nome coberto pelo certificado.

Para acesso administrativo temporário em ClusterIP, faça port-forward local,
por exemplo `k3s kubectl -n ix-qdrant port-forward svc/qdrant 6333:6333`,
e abra `http://localhost:6333/dashboard`. Também é possível usar um proxy
administrativo autenticado. ClusterIP controla alcance de rede. Use
credenciais e política de rede para controlar acesso.

## Credenciais, TLS e isolamento

| Campo | Variável no contêiner | Chave em Secret externo |
| --- | --- | --- |
| API key | `QDRANT__SERVICE__API_KEY` | `QDRANT_API_KEY` |
| Read-only API key | `QDRANT__SERVICE__READ_ONLY_API_KEY` | `QDRANT_READ_ONLY_API_KEY` |

Escolha o modo gerenciado pelo chart ou um Secret preexistente no mesmo
namespace para cada chave. O upgrade preserva credenciais gerenciadas
quando os campos ficam vazios e também preserva referências externas
legadas. Os clientes enviam `api-key` no cabeçalho HTTP. Use uma
chave de escrita para administração ou indexação e uma de leitura para o
Gateway. Antes de publicar portas, configure autenticação e TLS. Uma
chave global de leitura precisa ser complementada pela autorização por
projeto no Gateway.

Para rotação, gere a nova chave em um gerenciador de segredos, substitua
o valor e prepare os clientes para a troca. Valores diretos acionam
rollout quando alterados. Após alterar um Secret externo, reinicie o
Deployment para recarregar a variável e valide as novas credenciais.
A chave antiga deixa de funcionar após a troca.

Para TLS nativo, informe um Secret com `tls.crt` e `tls.key`. O chart
monta o Secret em `/qdrant/tls`, define `QDRANT__SERVICE__ENABLE_TLS`,
`QDRANT__TLS__CERT` e `QDRANT__TLS__KEY` e usa HTTPS nas probes.
Use o certificado da CA confiável nos clientes. Reinicie o Deployment
após substituir o certificado e valide a cadeia. Para HTTP interno,
avalie o alcance da rede, pois a chave trafega em texto claro.

A NetworkPolicy opcional aceita conexões aos dois endpoints apenas de
pods que correspondam ao namespace e à etiqueta de uma das regras.
Os campos legados continuam valendo como uma regra. Use **Additional allowed
workloads** para incluir Gateway, Indexer e diagnóstico separadamente. Confirme a
aplicação da política pelo CNI do NAS. Uma vez ativa, conexões da LAN
podem ser bloqueadas mesmo com portas publicadas.

## Recursos e opções avançadas

Requests de CPU e memória partem de `500m` e `512Mi`. Os limites iniciais
são `4` CPUs e `8Gi`. Todos são ajustáveis e o chart usa CPU. Em **Advanced**
você pode definir `QDRANT__LOG_LEVEL` e incluir valores literais ou chaves
de Secrets e ConfigMaps existentes. Telemetria vem desabilitada.

## Backup e recuperação

Crie um snapshot de cada coleção pela API ou pelo dashboard usando a
credencial administrativa. Baixe o arquivo e mantenha uma cópia fora do
volume que contém os dados. Registre a versão do Qdrant e guarde a
configuração e as credenciais separadamente.

Teste a restauração em instância isolada com versão compatível antes de
substituir qualquer base. Use a recuperação de snapshot por upload para
cada coleção. Confirme o número de pontos, a configuração dos vetores e
uma busca conhecida. Para cópias de datasets completos, pare o escritor
antes de copiar ou restaurar os volumes. Consulte as instruções oficiais
para [compatibilidade e restauração de snapshots](https://qdrant.tech/documentation/operations/snapshots/).
