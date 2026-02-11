import yaml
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
