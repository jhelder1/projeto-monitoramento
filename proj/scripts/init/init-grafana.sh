#!/bin/bash

# Carrega variáveis de ambiente
source .env

# Configuração de cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Diretórios
GRAFANA_CONFIG_DIR="docker/grafana"
GRAFANA_DATA_DIR="data/grafana"
GRAFANA_PROVISIONING_DIR="${GRAFANA_CONFIG_DIR}/provisioning"

# Função para log
log() {
    echo -e "${2:-$GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

# Verifica se os diretórios existem
check_directories() {
    log "Verificando diretórios do Grafana..." "$YELLOW"
    
    for dir in "$GRAFANA_CONFIG_DIR" "$GRAFANA_DATA_DIR" "$GRAFANA_PROVISIONING_DIR/datasources" "$GRAFANA_PROVISIONING_DIR/dashboards"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log "Diretório $dir criado"
        fi
    done
}

# Configura as permissões
setup_permissions() {
    log "Configurando permissões..." "$YELLOW"
    
    chmod -R 777 "$GRAFANA_DATA_DIR"
    chown -R 472:472 "$GRAFANA_DATA_DIR"  # 472 é o UID padrão do Grafana
    
    log "Permissões configuradas"
}

# Cria configurações de datasources
create_datasources() {
    log "Criando configurações de datasources..." "$YELLOW"
    
    cat > "$GRAFANA_PROVISIONING_DIR/datasources/datasources.yml" << EOF
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true

  - name: Elasticsearch
    type: elasticsearch
    access: proxy
    url: http://elasticsearch:9200
    database: "[metrics-]YYYY.MM.DD"
    jsonData:
      esVersion: 7.0.0
      timeField: "@timestamp"

  - name: Zabbix
    type: alexanderzobnin-zabbix-datasource
    access: proxy
    url: http://zabbix-web:8080/api_jsonrpc.php
    jsonData:
      username: Admin
      trendsFrom: "7d"
      trendsRange: "7d"
      cacheTTL: "1h"
EOF

    log "Configurações de datasources criadas"
}

# Cria dashboards padrão
create_dashboards() {
    log "Configurando dashboards..." "$YELLOW"
    
    cat > "$GRAFANA_PROVISIONING_DIR/dashboards/dashboards.yml" << EOF
apiVersion: 1

providers:
  - name: 'Default Dashboards'
    orgId: 1
    folder: ''
    folderUid: ''
    type: file
    disableDeletion: false
    editable: true
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
EOF

    log "Configurações de dashboards criadas"
}

# Função principal
main() {
    log "Iniciando setup do Grafana..." "$YELLOW"
    
    check_directories
    setup_permissions
    create_datasources
    create_dashboards
    
    log "Setup do Grafana concluído com sucesso!" "$GREEN"
}

# Executa o script
main
