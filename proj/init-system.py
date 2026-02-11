#!/usr/bin/env python3

import os
import sys
import logging
import subprocess
from pathlib import Path
import yaml
import docker
from dotenv import load_dotenv

class SystemInitializer:
    def __init__(self):
        self.base_dir = Path('/monitoramento')
        self.setup_logging()
        load_dotenv(self.base_dir / '.env')
        self.docker_client = docker.DockerClient()
        
    def setup_logging(self):
        """Configura o sistema de logging"""
        log_dir = self.base_dir / 'logs' / 'init'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'initialization.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('SystemInitializer')

    def check_dependencies(self):
        """Verifica se todas as dependências necessárias estão instaladas"""
        self.logger.info("Verificando dependências do sistema...")
        
        dependencies = {
            'docker': 'docker --version',
            'python3': 'python3 --version',
            'pip': 'pip --version'
        }
        
        for dep, cmd in dependencies.items():
            try:
                subprocess.run(cmd.split(), check=True, capture_output=True)
                self.logger.info(f"✅ {dep} encontrado")
            except subprocess.CalledProcessError:
                self.logger.error(f"❌ {dep} não encontrado")
                raise SystemExit(f"Dependência {dep} não encontrada")

    def create_network(self):
        """Cria a rede Docker se não existir"""
        try:
            networks = self.docker_client.networks.list(names=['monitoring_net'])
            if not networks:
                self.docker_client.networks.create(
                    'monitoring_net',
                    driver='bridge'
                )
                self.logger.info("✅ Rede Docker 'monitoring_net' criada")
            else:
                self.logger.info("✅ Rede Docker 'monitoring_net' já existe")
        except Exception as e:
            self.logger.error(f"Erro ao criar rede Docker: {e}")
            raise

    def create_directories(self):
        """Cria a estrutura de diretórios necessária"""
        directories = [
            'scripts/init',
            'scripts/integracao',
            'scripts/utils',
            'data/elasticsearch',
            'data/grafana',
            'data/prometheus',
            'data/zabbix',
            'data/glpi',
            'data/nagios',
            'logs/app',
            'logs/services',
            'logs/access',
            'backups',
            'docker/elasticsearch/config',
            'docker/grafana/provisioning',
            'docker/prometheus/config',
            'docker/zabbix/config',
            'docker/glpi/config',
            'docker/nagios/config'
        ]
        
        for dir_path in directories:
            full_path = self.base_dir / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            self.logger.info(f"✅ Diretório criado: {full_path}")

    def initialize_services(self):
        """Inicializa todos os serviços de monitoramento"""
        services = [
            'elasticsearch',
            'grafana',
            'prometheus',
            'zabbix',
            'glpi',
            'nagios'
        ]
        
        for service in services:
            init_script = self.base_dir / 'scripts' / 'init' / f'init_{service}.sh'
            if init_script.exists():
                try:
                    subprocess.run(['bash', str(init_script)], check=True)
                    self.logger.info(f"✅ Serviço {service} inicializado")
                except subprocess.CalledProcessError as e:
                    self.logger.error(f"❌ Erro ao inicializar {service}: {e}")
                    raise

    def start_services(self):
        """Inicia os serviços usando docker-compose"""
        try:
            subprocess.run(
                ['docker', 'compose', 'up', '-d'],
                cwd=self.base_dir,
                check=True
            )
            self.logger.info("✅ Todos os serviços iniciados")
        except subprocess.CalledProcessError as e:
            self.logger.error(f"❌ Erro ao iniciar serviços: {e}")
            raise

    def verify_services(self):
        """Verifica se todos os serviços estão funcionando"""
        try:
            result = subprocess.run(
                ['docker', 'compose', 'ps','-a'],
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                check=True
            )
            
            services = result.stdout.strip().split('\n')[1:]
            for service in services:
                if 'Up' not in service:
                    self.logger.error(f"❌ Serviço não está rodando: {service}")
                    raise Exception(f"Serviço não iniciou corretamente: {service}")
            
            self.logger.info("✅ Todos os serviços verificados e funcionando")
        except Exception as e:
            self.logger.error(f"Erro na verificação dos serviços: {e}")
            raise

    def run(self):
        """Executa todo o processo de inicialização"""
        try:
            self.logger.info("Iniciando setup do sistema de monitoramento...")
            self.check_dependencies()
            self.create_network()
            self.create_directories()
            self.initialize_services()
            self.start_services()
            self.verify_services()
            self.logger.info("✅ Sistema de monitoramento inicializado com sucesso!")
        except Exception as e:
            self.logger.error(f"❌ Erro durante a inicialização: {e}")
            raise

if __name__ == '__main__':
    initializer = SystemInitializer()
    initializer.run()
