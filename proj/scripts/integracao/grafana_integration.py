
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
