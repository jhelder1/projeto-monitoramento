from pathlib import Path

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
