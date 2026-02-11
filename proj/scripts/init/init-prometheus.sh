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

alerting:
  alertmanagers:
  - static_configs:
    - targets:
      # - alertmanager:9093

rules:
  # - "first_rules.yml"
  # - "second_rules.yml"
EOF

    log "Arquivo de configuração criado"
}

# Cria regras de alerta básicas
create_alert_rules() {
    log "Criando regras de alerta..." "$YELLOW"
    
    cat > "$PROMETHEUS_CONFIG_DIR/alert_rules.yml" << EOF
groups:
- name: example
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

    log "Regras de alerta criadas"
}

# Função principal
main() {
    log "Iniciando setup do Prometheus..." "$YELLOW"
    
    check_directories
    setup_permissions
    create_config
    create_alert_rules
    
    log "Setup do Prometheus concluído com sucesso!" "$GREEN"
}

# Executa o script
main
