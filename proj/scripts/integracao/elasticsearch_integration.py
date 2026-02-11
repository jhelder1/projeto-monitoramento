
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
