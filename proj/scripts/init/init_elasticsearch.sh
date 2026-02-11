#!/bin/bash

# Carrega variáveis de ambiente
source .env

# Configuração de cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Diretórios
ES_CONFIG_DIR="docker/elasticsearch/config"
ES_DATA_DIR="data/elasticsearch"

# Função para log
log() {
    echo -e "${2:-$GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

# Verifica se os diretórios existem
check_directories() {
    log "Verificando diretórios do Elasticsearch..." "$YELLOW"
    
    for dir in "$ES_CONFIG_DIR" "$ES_DATA_DIR"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log "Diretório $dir criado"
        fi
    done
}

# Configura as permissões corretas
setup_permissions() {
    log "Configurando permissões..." "$YELLOW"
    
    # Elasticsearch precisa dessas permissões para funcionar
    chmod -R 777 "$ES_DATA_DIR"
    chown -R 1000:1000 "$ES_DATA_DIR"
    
    log "Permissões configuradas"
}

# Cria arquivo de configuração do Elasticsearch
create_config() {
    log "Criando configuração do Elasticsearch..." "$YELLOW"
    
    cat > "$ES_CONFIG_DIR/elasticsearch.yml" << EOF
cluster.name: "${ES_CLUSTER_NAME:-monitoring-cluster}"
node.name: "${ES_NODE_NAME:-node-1}"
network.host: 0.0.0.0
discovery.type: single-node
xpack.security.enabled: false
path.data: /usr/share/elasticsearch/data
path.logs: /usr/share/elasticsearch/logs

# JVM configuration
bootstrap.memory_lock: true
EOF

    log "Arquivo de configuração criado"
}

# Configura limites do sistema
setup_system_limits() {
    log "Configurando limites do sistema..." "$YELLOW"
    
    # Aumenta o limite de memória virtual
    sysctl -w vm.max_map_count=262144 >/dev/null 2>&1 || true
    
    log "Limites do sistema configurados"
}

# Função principal
main() {
    log "Iniciando setup do Elasticsearch..." "$YELLOW"
    
    check_directories
    setup_permissions
    create_config
    setup_system_limits
    
    log "Setup do Elasticsearch concluído com sucesso!" "$GREEN"
}

# Executa o script
main
