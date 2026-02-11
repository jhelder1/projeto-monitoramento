from pathlib import Path
from config.settings import BASE_DIR

def create_env_file(logger):
    """Cria arquivo .env com variáveis de ambiente para todos os serviços"""
    env_content = """# Configurações Globais
# Configurações Globais
TIMEZONE=America/Sao_Paulo
DOMAIN=localhost
ENVIRONMENT=production

# Credenciais Grafana
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=grafana123
GRAFANA_SMTP_ENABLED=true
GRAFANA_ALLOW_SIGN_UP=false
GRAFANA_PORT=3000

# Configurações MySQL
MYSQL_ROOT_PASSWORD=rootpass123
MYSQL_USER=monitoring
MYSQL_PASSWORD=monitoring123
MYSQL_PORT=3306
MYSQL_MAX_CONNECTIONS=200
MYSQL_CHARACTER_SET=utf8mb4
MYSQL_COLLATION=utf8mb4_unicode_ci

# Credenciais Zabbix
ZABBIX_MYSQL_USER=zabbix
ZABBIX_MYSQL_PASSWORD=zabbix123
ZABBIX_SERVER_PORT=10051
ZABBIX_WEB_PORT=8080
ZABBIX_TIMEOUT=30

# Credenciais Nagios
NAGIOS_ADMIN_USER=nagiosadmin
NAGIOS_ADMIN_PASSWORD=nagios123
NAGIOS_PORT=8081
NAGIOS_CHECK_INTERVAL=5
NAGIOS_RETRY_INTERVAL=1

# Elasticsearch & Kibana
ES_JAVA_OPTS="-Xms512m -Xmx512m"
ES_CLUSTER_NAME=monitoring-cluster
ES_NODE_NAME=node-1
ES_DISCOVERY_TYPE=single-node
KIBANA_PORT=5601

# GLPI
GLPI_LANG=pt_BR
GLPI_PORT=8082
GLPI_MAX_TIME=600
GLPI_MEMORY_LIMIT=256M
GLPI_DB_NAME=glpi
GLPI_DB_USER=glpi
GLPI_DB_PASSWORD=glpi123

# Wazuh
WAZUH_API_USER=wazuh-api
WAZUH_API_PASSWORD=wazuh123
WAZUH_MANAGER_PORT=1514
WAZUH_REGISTRATION_PORT=1515
WAZUH_API_PORT=55000

# Netbox
NETBOX_SUPERUSER_NAME=admin
NETBOX_SUPERUSER_EMAIL=admin@example.com
NETBOX_SUPERUSER_PASSWORD=netbox123
NETBOX_ALLOWED_HOSTS=*
NETBOX_PORT=8000

# Configurações Prometheus
PROMETHEUS_RETENTION_TIME=15d
PROMETHEUS_SCRAPE_INTERVAL=15s
PROMETHEUS_EVALUATION_INTERVAL=15s

# Configurações de Alerta
# Telegram
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
TELEGRAM_ALERT_LEVEL=warning

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=alertas@monitoramento.com
SMTP_TLS=true
SMTP_AUTH=true

# Webhook
WEBHOOK_URL=
WEBHOOK_AUTH_TOKEN=

# Configurações de Backup
BACKUP_RETENTION_DAYS=7
BACKUP_PATH=/monitoramento/backups
BACKUP_COMPRESS=true
BACKUP_ENCRYPT=false
BACKUP_ENCRYPT_KEY=
BACKUP_TIME=00:00
BACKUP_TYPE=full
BACKUP_EXCLUDE_PATHS=

# Configurações de Log
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_MAX_SIZE=100M
LOG_MAX_FILES=10
LOG_PATH=/monitoramento/logs

# Configurações de Segurança
ALLOWED_IPS=0.0.0.0/0
REQUIRE_SSL=false
SSL_CERT_PATH=
SSL_KEY_PATH=
AUTH_RATE_LIMIT=60
SESSION_TIMEOUT=1h
PASSWORD_MIN_LENGTH=8

# Métricas de Performance
METRICS_RETENTION_DAYS=30
METRICS_COLLECTION_INTERVAL=60
METRICS_BATCH_SIZE=1000

# Configurações de Proxy (se necessário)
HTTP_PROXY=
HTTPS_PROXY=
NO_PROXY=localhost,127.0.0.1

# Configurações de Debug (não usar em produção)
DEBUG=false
VERBOSE=false
DEVELOPMENT_MODE=false

"""
    env_file = BASE_DIR / '.env'
    with open(env_file, 'w') as f:
        f.write(env_content)
    logger.info(f'Arquivo .env criado em {env_file}')
    logger.info('⚠️  Importante: Atualize as credenciais e tokens antes de iniciar os serviços')
    
    # Criar arquivo .env.example como template
    env_example_file = BASE_DIR / '.env.example'
    with open(env_example_file, 'w') as f:
        f.write(env_content)
    logger.info(f'Arquivo template .env.example criado em {env_example_file}')
