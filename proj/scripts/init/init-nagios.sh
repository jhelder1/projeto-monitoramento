#!/bin/bash

# Carrega variáveis de ambiente
source .env

# Configuração de cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Diretórios
NAGIOS_CONFIG_DIR="docker/nagios/config"
NAGIOS_DATA_DIR="data/nagios"

# Função para log
log() {
    echo -e "${2:-$GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

# Verifica se os diretórios existem
check_directories() {
    log "Verificando diretórios do Nagios..." "$YELLOW"
    
    for dir in "$NAGIOS_CONFIG_DIR" "$NAGIOS_DATA_DIR"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log "Diretório $dir criado"
        fi
    done
}

# Configura as permissões
setup_permissions() {
    log "Configurando permissões..." "$YELLOW"
    
    chmod -R 777 "$NAGIOS_DATA_DIR"
    chown -R nagios:nagios "$NAGIOS_DATA_DIR"
    
    log "Permissões configuradas"
}

# Cria configuração base do Nagios
create_config() {
    log "Criando configuração do Nagios..." "$YELLOW"
    
    cat > "$NAGIOS_CONFIG_DIR/nagios.cfg" << EOF
check_interval=${NAGIOS_CHECK_INTERVAL}
retry_interval=${NAGIOS_RETRY_INTERVAL}
max_check_attempts=3
check_external_commands=1
command_check_interval=15s

log_file=/usr/local/nagios/var/nagios.log
log_archive_path=/usr/local/nagios/var/archives
log_rotation_method=d
log_rotation_interval=1
use_timezone=${TIMEZONE}

check_service_freshness=1
service_freshness_check_interval=60
check_host_freshness=1
host_freshness_check_interval=60

enable_notifications=1
enable_event_handlers=1
EOF

    log "Arquivo de configuração base criado"
}

# Cria configurações de contatos
create_contacts() {
    log "Criando configuração de contatos..." "$YELLOW"
    
    cat > "$NAGIOS_CONFIG_DIR/contacts.cfg" << EOF
define contact {
    contact_name                    admin
    alias                          Administrator
    service_notification_period     24x7
    host_notification_period        24x7
    service_notification_options    w,u,c,r,f,s
    host_notification_options       d,u,r,f,s
    service_notification_commands   notify-service-by-email
    host_notification_commands      notify-host-by-email
    email                          ${SMTP_USER}
}

define contactgroup {
    contactgroup_name      admins
    alias                 Nagios Administrators
    members               admin
}
EOF

    log "Configuração de contatos criada"
}

# Cria comandos padrão
create_commands() {
    log "Criando comandos padrão..." "$YELLOW"
    
    cat > "$NAGIOS_CONFIG_DIR/commands.cfg" << EOF
define command {
    command_name check_http
    command_line \$USER1\$/check_http -H \$HOSTADDRESS\$ \$ARG1\$
}

define command {
    command_name check_ping
    command_line \$USER1\$/check_ping -H \$HOSTADDRESS\$ -w 3000.0,80% -c 5000.0,100% -p 5
}

define command {
    command_name notify-service-by-email
    command_line /usr/bin/printf "%b" "***** Nagios *****\\n\\nNotification Type: \$NOTIFICATIONTYPE\$\\nService: \$SERVICEDESC\$\\nHost: \$HOSTALIAS\$\\n