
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
