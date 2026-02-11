#!/bin/bash

# Carrega variáveis de ambiente
source .env

# Configuração de cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Diretórios
PROMETHEUS_CONFIG_DIR="docker/prometheus"
PROMETHEUS_DATA_DIR="data/prometheus"

# Função para log
log() {
    echo -e "${2:-$GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

# Verifica se os diretórios existem
check_directories() {
    log "Verificando diretórios do Prometheus..." "$YELLOW"
    
    # Remove o diretório se ele existir como arquivo
    if [ -f "$PROMETHEUS_CONFIG_DIR/prometheus.yml" ]; then
        rm "$PROMETHEUS_CONFIG_DIR/prometheus.yml"
    fi
    
    for dir in "$PROMETHEUS_CONFIG_DIR" "$PROMETHEUS_DATA_DIR"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log "Diretório $dir criado"
        fi
    done
}

# Configura as permissões
setup_permissions() {
    log "Configurando permissões..." "$YELLOW"
    
    chmod -R 777 "$PROMETHEUS_DATA_DIR"
    chown -R nobody:nobody "$PROMETHEUS_DATA_DIR"
    chmod 644 "$PROMETHEUS_CONFIG_DIR/prometheus.yml"
    
    log "Permissões configuradas"
}

# Cria arquivo de configuração do Prometheus
create_config() {
    log "Criando configuração do Prometheus..." "$YELLOW"
    
    cat > "$PROMETHEUS_CONFIG_DIR/prometheus.yml" << EOF
global:
  scrape_interval: ${PROMETHEUS_SCRAPE_INTERVAL}
  evaluation_interval: ${PROMETHEUS_EVALUATION_INTERVAL}

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'grafana'
    static_configs:
      - targets: ['grafana:3000']

  - job_name: 'elasticsearch'
    static_configs:
      - targets: ['elasticsearch:9200']

  - job_name: 'zabbix'
    static_configs:
      - targets: ['zabbix-server:10051']

  - job_name: 'nagios'
    static_configs:
      - targets: ['nagios:80']

  - job_name: 'wazuh'
    static_configs:
      - targets: ['wazuh:55000']

alerting:
  alertmanagers:
  - static_configs:
    - targets:
      # - alertmanager:9093

rules:
  - name: instance_rules
    rules:
    - alert: InstanceDown
      expr: up == 0
      for: 5m
      labels:
        severity: critical
      annotations:
        summary: "Instance {{ \$labels.instance }} down"
        description: "{{ \$labels.instance }} of job {{ \$labels.job }} has been down for more than 5 minutes."
EOF

    log "Arquivo de configuração criado"
}

# Verifica configuração
verify_config() {
    log "Verificando configuração do Prometheus..." "$YELLOW"
    
    if [ -f "$PROMETHEUS_CONFIG_DIR/prometheus.yml" ]; then
        log "Arquivo de configuração existe e está no local correto"
    else
        log "Erro: arquivo de configuração não encontrado" "$RED"
        exit 1
    fi
}

# Função principal
main() {
    log "Iniciando setup do Prometheus..." "$YELLOW"
    
    check_directories
    create_config
    setup_permissions
    verify_config
    
    log "Setup do Prometheus concluído com sucesso!" "$GREEN"
}

# Executa o script
main
