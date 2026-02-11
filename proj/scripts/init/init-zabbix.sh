#!/bin/bash

# Carrega variáveis de ambiente
source .env

# Configuração de cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Diretórios
ZABBIX_CONFIG_DIR="docker/zabbix/config"
ZABBIX_DATA_DIR="data/zabbix"

# Função para log
log() {
    echo -e "${2:-$GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

# Verifica se os diretórios existem
check_directories() {
    log "Verificando diretórios do Zabbix..." "$YELLOW"
    
    for dir in "$ZABBIX_CONFIG_DIR" "$ZABBIX_DATA_DIR"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            log "Diretório $dir criado"
        fi
    done
}

# Configura as permissões
setup_permissions() {
    log "Configurando permissões..." "$YELLOW"
    
    chmod -R 777 "$ZABBIX_DATA_DIR"
    chown -R 1997:1997 "$ZABBIX_DATA_DIR"  # 1997 é o UID padrão do Zabbix
    
    log "Permissões configuradas"
}

# Verifica se o banco de dados está pronto
wait_for_database() {
    log "Aguardando banco de dados..." "$YELLOW"
    
    while ! nc -z mysql 3306; do
        log "Aguardando conexão com MySQL..." "$YELLOW"
        sleep 1
    done
    
    log "Banco de dados está pronto"
}

# Inicializa o banco de dados do Zabbix
init_database() {
    log "Inicializando banco de dados do Zabbix..." "$YELLOW"
    
    mysql -h mysql -u"$ZABBIX_MYSQL_USER" -p"$ZABBIX_MYSQL_PASSWORD" -e "
        CREATE DATABASE IF NOT EXISTS zabbix CHARACTER SET utf8 COLLATE utf8_bin;
        GRANT ALL PRIVILEGES ON zabbix.* TO '$ZABBIX_MYSQL_USER'@'%';
        FLUSH PRIVILEGES;
    "
    
    log "Banco de dados inicializado"
}

# Configura o Zabbix Server
configure_zabbix_server() {
    log "Configurando Zabbix Server..." "$YELLOW"
    
    cat > "$ZABBIX_CONFIG_DIR/zabbix_server.conf" << EOF
DBHost=mysql
DBName=zabbix
DBUser=${ZABBIX_MYSQL_USER}
DBPassword=${ZABBIX_MYSQL_PASSWORD}
Timeout=${ZABBIX_TIMEOUT}
LogFile=/var/log/zabbix/zabbix_server.log
PidFile=/var/run/zabbix/zabbix_server.pid
SocketDir=/var/run/zabbix
EOF

    log "Configuração do Zabbix Server concluída"
}

# Função principal
main() {
    log "Iniciando setup do Zabbix..." "$YELLOW"
    
    check_directories
    setup_permissions
    wait_for_database
    init_database
    configure_zabbix_server
    
    log "Setup do Zabbix concluído com sucesso!" "$GREEN"
}

# Executa o script
main
