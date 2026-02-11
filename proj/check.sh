#!/bin/bash

# Arquivo de saída para logs e status
ARQUIVO_LOG="docker_logs_filtered.log"
ARQUIVO_STATUS="docker_containers_status.log"

# Limpar arquivos antigos
> $ARQUIVO_LOG
> $ARQUIVO_STATUS

# Coleta o status de todos os contêineres e logs
for SERVICO in $(docker compose config --services); do
    echo "Capturando logs e status para o serviço: $SERVICO" >> $ARQUIVO_STATUS

    # Filtra os logs do serviço, mostrando apenas erros e avisos
    docker compose logs -f $SERVICO | grep -i -E "error|warning|exception|failed|critical" >> $ARQUIVO_LOG &

    # Coleta o status dos contêineres
    docker ps --filter "name=$SERVICO" --format "table {{.Names}}\t{{.Status}}" >> $ARQUIVO_STATUS

    # Coleta o número de reinícios com uma verificação mais robusta
    for CONTAINER_ID in $(docker ps -q --filter "name=$SERVICO"); do
        RESTART_COUNT=$(docker inspect --format '{{.State.RestartCount}}' $CONTAINER_ID 2>/dev/null)
        
        # Se RestartCount não estiver disponível, será definido como 0
        if [ -z "$RESTART_COUNT" ]; then
            RESTART_COUNT="0"
        fi

        echo "$SERVICO ($CONTAINER_ID): $RESTART_COUNT reinícios" >> $ARQUIVO_STATUS
    done

    echo "----------------------------------------" >> $ARQUIVO_STATUS
done

# Coleta a versão do Docker Compose
docker compose --version >> $ARQUIVO_STATUS

echo "Captura de logs e status finalizada. Logs e status foram salvos em $ARQUIVO_LOG e $ARQUIVO_STATUS."
