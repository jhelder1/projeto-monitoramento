#!/usr/bin/env python3

import os
import shutil
from pathlib import Path

def create_project_structure():
    # Define o diretório base do projeto
    base_dir = Path('/monitoramento')
    
    # Cria o diretório base
    base_dir.mkdir(exist_ok=True)
    
    # Estrutura de arquivos e seus conteúdos
    project_structure = {
        # Arquivos __init__.py para os pacotes Python
        'setup/__init__.py': '',
        'config/__init__.py': '',
        'utils/__init__.py': '',
        'scripts/integracao/__init__.py': '',
        'scripts/utils/__init__.py': '',
        
        # Arquivo principal de setup
        'setup.py': '''#!/usr/bin/env python3
import sys
import os
from pathlib import Path

# Adiciona o diretório atual ao PYTHONPATH
project_root = Path(__file__).parent.absolute()
sys.path.append(str(project_root))

from utils.logger import setup_logger
from setup.directory_setup import create_directory_structure
from setup.docker_setup import create_docker_compose
from setup.env_setup import create_env_file
from setup.integration_setup import create_integration_scripts
from setup.utils_setup import create_utility_scripts
from utils.permissions import setup_permissions

def main():
    try:
        logger = setup_logger()
        logger.info("Iniciando configuração do sistema de monitoramento...")
        
        create_directory_structure(logger)
        create_docker_compose(logger)
        create_env_file(logger)
        create_integration_scripts(logger)
        create_utility_scripts(logger)
        setup_permissions(logger)
        
        logger.info("\\n✅ Sistema configurado com sucesso!")
        
    except Exception as e:
        logger.error(f"Erro durante a configuração: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
''',
        
        # Módulo de configurações
        'config/settings.py': '''from pathlib import Path

BASE_DIR = Path('/monitoramento')

DIRECTORY_STRUCTURE = [
    'scripts/utils',
    'scripts/integracao',
    'config/templates',
    'docker/prometheus',
    'docker/grafana/provisioning',
    'docker/wazuh',
    'docker/zabbix',
    'docker/netbox',
    'docker/glpi/glpi_config',
    'docker/elasticsearch/kibana',
    'docker/nagios/configs',
    'logs',
    'backups',
    'docs/guides',
    'docs/diagrams',
    'relatorios'
]

SERVICES = [
    'prometheus',
    'grafana',
    'wazuh',
    'zabbix',
    'netbox',
    'glpi',
    'elasticsearch',
    'nagios'
]
''',
        
        # Módulos de setup
        'setup/directory_setup.py': '''from pathlib import Path
from config.settings import BASE_DIR, DIRECTORY_STRUCTURE

def create_directory_structure(logger):
    """Cria a estrutura de diretórios do projeto"""
    logger.info("Criando estrutura de diretórios...")
    
    for directory in DIRECTORY_STRUCTURE:
        path = BASE_DIR / directory
        path.mkdir(parents=True, exist_ok=True)
        logger.info(f'Diretório criado: {path}')
''',
        
        'setup/docker_setup.py': '''import yaml
from pathlib import Path
from config.settings import BASE_DIR

def create_docker_compose(logger):
    """Gera o arquivo docker-compose.yml com todos os serviços de monitoramento"""
    compose_config = {
       'version': '3.8',
'services':{
  'prometheus':{
    'image': 'prom/prometheus:latest',
    'ports':
      '9090:9090',
    'volumes': [
      './docker/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml',
      './data/prometheus:/prometheus'],
    'networks':     
      'monitoring_net',
    'environment':
      'TZ=${TIMEZONE}',
    'restart': 'unless-stopped',
},
  'grafana':{
    'image': 'grafana/grafana:latest',
    'ports':
      '${GRAFANA_PORT}:3000',
    'volumes':[
      './docker/grafana/provisioning:/etc/grafana/provisioning',
      './data/grafana:/var/lib/grafana'],
    'environment':[
      'GF_SECURITY_ADMIN_USER=${GRAFANA_ADMIN_USER}',
      'GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_ADMIN_PASSWORD}'],
    'networks': 
      'monitoring_net',
    'depends_on':
      'prometheus',
    'restart': 'unless-stopped',
},
  'mysql':{
    'image': 'mysql:8.0',
    'ports':
      '${MYSQL_PORT}:3306',
    'volumes':
      './data/mysql:/var/lib/mysql',
    'environment':[
      'MYSQL_ROOT_PASSWORD=${MYSQL_ROOT_PASSWORD}',
      'MYSQL_USER=${MYSQL_USER}',
      'MYSQL_PASSWORD=${MYSQL_PASSWORD}'],
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
},
  'zabbix-server':{
    'image': 'zabbix/zabbix-server-mysql:latest',
    'ports':
      '${ZABBIX_SERVER_PORT}:10051',
    'environment':[
      'DB_SERVER_HOST=mysql',
      'MYSQL_USER=${ZABBIX_MYSQL_USER}',
      'MYSQL_PASSWORD=${ZABBIX_MYSQL_PASSWORD}'],
    'depends_on':
      'mysql',
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
},
  'zabbix-web':{
    'image': 'zabbix/zabbix-web-apache-mysql:latest',
    'ports':
      '${ZABBIX_WEB_PORT}:8080',
    'environment':[
      'DB_SERVER_HOST=mysql',
      'MYSQL_USER=${ZABBIX_MYSQL_USER}',
      'MYSQL_PASSWORD=${ZABBIX_MYSQL_PASSWORD}',
      'ZBX_SERVER_HOST=zabbix-server'],
    'depends_on':
      'zabbix-server',
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
},
  'nagios':{
    'image': 'jasonrivers/nagios:latest',
    'ports':
      '${NAGIOS_PORT}:80',
    'environment':[
      'NAGIOSADMIN_USER=${NAGIOS_ADMIN_USER}',
      'NAGIOSADMIN_PASS=${NAGIOS_ADMIN_PASSWORD}'],
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
	},
    'wazuh':{
    'image': 'wazuh/wazuh:latest',
    'ports':[
      '1514:1514',
      '1515:1515',
      '514:514/udp',
      '55000:55000'],
    'volumes':
      './data/wazuh:/var/ossec/data',
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
	},
	'elasticsearch':{
    'image': 'docker.elastic.co/elasticsearch/elasticsearch:7.17.9',
    'ports':
      '9200:9200',
    'volumes':
      './data/elasticsearch:/usr/share/elasticsearch/data',
    'environment':[
      'discovery.type=${ES_DISCOVERY_TYPE}',
      'ES_JAVA_OPTS=${ES_JAVA_OPTS}'],
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
},
  'kibana':{
    'image': 'docker.elastic.co/kibana/kibana:7.17.9',
    'ports':
      '${KIBANA_PORT}:5601',
    'environment':
      'ELASTICSEARCH_HOSTS=http://elasticsearch:9200',
    'depends_on':
      'elasticsearch',
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
    },
  'glpi':{
    'image': 'diouxx/glpi',
    'ports':
      '${GLPI_PORT}:80',
    'volumes':[
      './docker/glpi/glpi_config:/var/www/html/config',
      './data/glpi:/var/lib/glpi'],
    'environment':[
      'MYSQL_DATABASE=${GLPI_DB_NAME}',
      'MYSQL_USER=${GLPI_DB_USER}',
      'MYSQL_PASSWORD=${GLPI_DB_PASSWORD}'],
    'networks': 
      'monitoring_net',
    'restart': 'unless-stopped',
	},

   'networks': {
       'monitoring_net':{
			'driver': 'bridge',
            }
        }
    }
}
    compose_file = BASE_DIR / 'docker-compose.yml'
    with open(compose_file, 'w') as f:
        yaml.dump(compose_config, f, default_flow_style=False, sort_keys=False)
    logger.info(f'Arquivo docker-compose.yml criado em {compose_file}')
''',
        
        'setup/env_setup.py': '''from pathlib import Path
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
''',
        
        'setup/integration_setup.py': '''from pathlib import Path
from config.settings import BASE_DIR

def create_integration_scripts(logger):
    """Cria scripts de integração para todos os serviços de monitoramento"""
    integration_dir = BASE_DIR / 'scripts/integracao'
    integration_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Verificando scripts de integração existentes...")
    required_scripts = ['telegram_alerts.py', 'elasticsearch_integration.py', 'zabbix_integration.py']

    for script in required_scripts:
        script_path = integration_dir / script
        if not script_path.exists():
            logger.warning(f"Script de integração não encontrado: {script_path}.")
        else:
            logger.info(f"Script já existente: {script_path}.")
''',
        'scripts/integracao/telegram_alerts.py': '''
import os
import logging
from telegram import Bot
from telegram.error import TelegramError
from dotenv import load_dotenv

load_dotenv()

class TelegramAlerter:
    def __init__(self):
        self.bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.logger = logging.getLogger(__name__)

    async def send_alert(self, message, level='info'):
        """
        Envia alerta via Telegram
        level: 'info', 'warning', 'critical'
        """
        try:
            emoji = {
                'info': 'ℹ️',
                'warning': '⚠️',
                'critical': '🚨'
            }
            formatted_message = f"{emoji.get(level, 'ℹ️')} {message}"
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=formatted_message,
                parse_mode='HTML'
            )
            return True
        except TelegramError as e:
            self.logger.error(f"Erro ao enviar alerta Telegram: {e}")
            return False
''',

        'scripts/integracao/elasticsearch_integration.py': '''
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ElasticsearchException
import logging
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class ElasticSearchManager:
    def __init__(self):
        self.es = Elasticsearch([
            {
                'host': os.getenv('ES_HOST', 'localhost'),
                'port': int(os.getenv('ES_PORT', 9200)),
                'scheme': os.getenv('ES_SCHEME', 'http')
            }
        ])
        self.logger = logging.getLogger(__name__)

    def store_metric(self, index_name, metric_data):
        """Armazena métricas no Elasticsearch"""
        try:
            metric_data['timestamp'] = datetime.now().isoformat()
            response = self.es.index(
                index=index_name,
                document=metric_data
            )
            return response['_id']
        except ElasticsearchException as e:
            self.logger.error(f"Erro ao armazenar métrica: {e}")
            return None

    def search_metrics(self, index_name, query):
        """Busca métricas no Elasticsearch"""
        try:
            return self.es.search(
                index=index_name,
                body=query
            )
        except ElasticsearchException as e:
            self.logger.error(f"Erro na busca: {e}")
            return None
''',

        'scripts/integracao/prometheus_integration.py': '''
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway
import logging
import os
from dotenv import load_dotenv

load_dotenv()

class PrometheusMetrics:
    def __init__(self):
        self.registry = CollectorRegistry()
        self.gateway_url = os.getenv('PROMETHEUS_PUSHGATEWAY', 'localhost:9091')
        self.logger = logging.getLogger(__name__)
        
        # Métricas predefinidas
        self.system_load = Gauge(
            'system_load_average',
            'System load average',
            registry=self.registry
        )
        self.memory_usage = Gauge(
            'memory_usage_bytes',
            'Memory usage in bytes',
            registry=self.registry
        )

    def push_metrics(self, job_name, metrics_dict):
        """Envia métricas para o Prometheus via Pushgateway"""
        try:
            for metric_name, value in metrics_dict.items():
                if hasattr(self, metric_name):
                    gauge = getattr(self, metric_name)
                    gauge.set(value)
            
            push_to_gateway(
                self.gateway_url,
                job=job_name,
                registry=self.registry
            )
            return True
        except Exception as e:
            self.logger.error(f"Erro ao enviar métricas: {e}")
            return False
''',

        'scripts/integracao/zabbix_integration.py': '''
from pyzabbix import ZabbixAPI
import logging
import os
from dotenv import load_dotenv

load_dotenv()

class ZabbixMonitor:
    def __init__(self):
        self.zapi = ZabbixAPI(os.getenv('ZABBIX_URL', 'http://localhost:8080'))
        self.zapi.login(
            os.getenv('ZABBIX_USER', 'Admin'),
            os.getenv('ZABBIX_PASSWORD', 'zabbix')
        )
        self.logger = logging.getLogger(__name__)

    def get_host_problems(self, hostname=None):
        """Obtém problemas ativos do host"""
        try:
            params = {
                'output': 'extend',
                'selectHosts': ['host'],
                'sortfield': ['clock', 'severity'],
                'sortorder': 'DESC'
            }
            if hostname:
                params['host'] = hostname

            return self.zapi.problem.get(**params)
        except Exception as e:
            self.logger.error(f"Erro ao buscar problemas Zabbix: {e}")
            return None

    def create_host(self, host_name, ip, groups, templates=None):
        """Cria novo host no Zabbix"""
        try:
            host_data = {
                'host': host_name,
                'interfaces': [{
                    'type': 1,
                    'main': 1,
                    'useip': 1,
                    'ip': ip,
                    'dns': '',
                    'port': '10050'
                }],
                'groups': [{'groupid': str(g)} for g in groups],
            }
            if templates:
                host_data['templates'] = [{'templateid': str(t)} for t in templates]

            return self.zapi.host.create(**host_data)
        except Exception as e:
            self.logger.error(f"Erro ao criar host: {e}")
            return None
''',

        'scripts/integracao/grafana_integration.py': '''
import requests
import logging
import os
from dotenv import load_dotenv

load_dotenv()

class GrafanaManager:
    def __init__(self):
        self.base_url = os.getenv('GRAFANA_URL', 'http://localhost:3000')
        self.api_key = os.getenv('GRAFANA_API_KEY')
        self.headers = {'Authorization': f'Bearer {self.api_key}'}
        self.logger = logging.getLogger(__name__)

    def create_dashboard(self, dashboard_data):
        """Cria novo dashboard no Grafana"""
        try:
            response = requests.post(
                f"{self.base_url}/api/dashboards/db",
                headers=self.headers,
                json={'dashboard': dashboard_data, 'overwrite': True}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erro ao criar dashboard: {e}")
            return None

    def create_datasource(self, datasource_data):
        """Cria nova fonte de dados no Grafana"""
        try:
            response = requests.post(
                f"{self.base_url}/api/datasources",
                headers=self.headers,
                json=datasource_data
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erro ao criar fonte de dados: {e}")
            return None
''',

        'scripts/integracao/email_alerts.py': '''
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
import os
from dotenv import load_dotenv

load_dotenv()

class EmailAlerter:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.from_email = os.getenv('SMTP_FROM')
        self.logger = logging.getLogger(__name__)

    def send_alert(self, subject, message, to_email, html=False):
        """Envia alerta via email"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email

            content_type = 'html' if html else 'plain'
            msg.attach(MIMEText(message, content_type))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            return True
        except Exception as e:
            self.logger.error(f"Erro ao enviar email: {e}")
            return False
''',

        'scripts/integracao/alert_manager.py': '''
import logging
from datetime import datetime
import json
import os
from .telegram_alerts import TelegramAlerter
from .email_alerts import EmailAlerter

class AlertManager:
    def __init__(self):
        self.telegram = TelegramAlerter()
        self.email = EmailAlerter()
        self.logger = logging.getLogger(__name__)
        
    async def send_alert(self, alert_data):
        """
        Gerencia o envio de alertas por diferentes canais
        alert_data deve conter:
        - message: mensagem do alerta
        - level: nível do alerta (info, warning, critical)
        - channels: lista de canais para envio (telegram, email)
        """
        timestamp = datetime.now().isoformat()
        
        results = {
            'timestamp': timestamp,
            'alert_data': alert_data,
            'results': {}
        }
        
        if 'telegram' in alert_data.get('channels', []):
            results['results']['telegram'] = await self.telegram.send_alert(
                alert_data['message'],
                alert_data['level']
            )
            
        if 'email' in alert_data.get('channels', []):
            results['results']['email'] = self.email.send_alert(
                f"Alert: {alert_data['level'].upper()}",
                alert_data['message'],
                alert_data.get('email_to', os.getenv('DEFAULT_ALERT_EMAIL'))
            )
            
        # Log dos resultados
        self.logger.info(f"Alert sent: {json.dumps(results)}")
        return results
""
    }

    # Criar diretório de integração se não existir
    integration_dir = BASE_DIR / 'scripts/integracao'
    integration_dir.mkdir(parents=True, exist_ok=True)
    
    # Criar arquivo __init__.py para tornar o diretório um pacote Python
    init_file = integration_dir / '__init__.py'
    init_file.touch()
    
    # Criar cada arquivo de integração
    for filename, content in integracao.items():
        file_path = integration_dir / filename
        with open(file_path, 'w') as f:
            f.write(content.strip())
        logger.info(f'Script de integração criado: {filename}')

    logger.info('✅ Scripts de integração criados com sucesso')
''',
        
        'setup/utils_setup.py': '''import os
from pathlib import Path
from config.settings import BASE_DIR

def create_utility_scripts(logger):
    """Cria scripts utilitários"""
    utils = {
        'backup.sh': """#!/bin/bash
BACKUP_DIR="/monitoramento/backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/data_backup.tar.gz /monitoramento/data
""",
        'health_check.sh': """#!/bin/bash
for service in $(docker ps --format {{.Names}}); do
    echo "Checking $service..."
    docker inspect $service | grep Status
done
"""
    }

    utils_dir = BASE_DIR / 'scripts/utils'
    utils_dir.mkdir(parents=True, exist_ok=True)
    
    for filename, content in utils.items():
        file_path = utils_dir / filename
        with open(file_path, 'w') as f:
            f.write(content.strip())
        os.chmod(file_path, 0o755)
        logger.info(f'Script utilitário criado: {filename}')
''',
         'scripts/utils/backup.sh': '''#!/bin/bash
BACKUP_DIR="/monitoramento/backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/data_backup.tar.gz /monitoramento/data
''',
        'scripts/utils/health_check.sh': '''#!/bin/bash
for service in $(docker ps --format {{.Names}}); do
    echo "Checking $service..."
    docker inspect $service | grep Status
done
''',
    
        # Módulos de utilidades
        'utils/logger.py': '''import logging
from datetime import datetime
from pathlib import Path
from config.settings import BASE_DIR

def setup_logger():
    log_dir = BASE_DIR / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / f'setup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)
''',
        
        'utils/permissions.py': '''import os
from pathlib import Path
from config.settings import BASE_DIR, DIRECTORY_STRUCTURE

def setup_permissions(logger):
    """Configura permissões dos arquivos e diretórios"""
    logger.info("Configurando permissões...")
    
    for directory in DIRECTORY_STRUCTURE:
        path = BASE_DIR / directory
        if path.exists():
            os.chmod(path, 0o755)
            logger.info(f"Permissões configuradas para: {path}")
''',
        
        # Arquivo de requirements
        'requirements.txt': '''# Core dependencies
PyYAML>=5.4.1
python-dotenv>=0.19.2
pathlib>=1.0.1

# Monitoring and metrics
prometheus_client>=0.12.0
elasticsearch>=7.17.9
requests>=2.27.1
# Integration dependencies
python-telegram-bot>=13.7
requests>=2.27.1

# Database connections
mysql-connector-python>=8.0.27
psycopg2-binary>=2.9.3

# Utilities
python-dateutil>=2.8.2
pytz>=2021.3
pyzabbix>=1.1.0
python-telegram-bot>=13.7
requests>=2.27.1
prometheus_client>=0.12.0

# Logging and monitoring
structlog>=21.5.0
logging-formatter-anticrlf>=1.2.0

# Security
cryptography>=36.0.1
python-jose>=3.3.0

# Development tools
black>=22.3.0
flake8>=4.0.1
pytest>=7.1.1
'''
 }
    
    # Cria os diretórios e arquivos
    for file_path, content in project_structure.items():
        # Cria o diretório pai se não existir
        full_path = base_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Escreve o conteúdo no arquivo
        with open(full_path, 'w') as f:
            f.write(content)
        
        # Torna executável se for um script Python
        if file_path.endswith('.py'):
            os.chmod(full_path, 0o755)
    
    print(f"✅ Projeto criado com sucesso em {base_dir}")
    print("\nPara iniciar o setup:")
    print(f"1. cd {base_dir}")
    print("2. export PYTHONPATH=$PYTHONPATH:$(pwd)")
    print("3. pip install -r requirements.txt")
    print("4. python setup.py")

if __name__ == '__main__':
    create_project_structure()
