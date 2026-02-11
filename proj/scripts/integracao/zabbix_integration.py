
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
