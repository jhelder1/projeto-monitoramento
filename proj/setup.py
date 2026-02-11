#!/usr/bin/env python3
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
        
        logger.info("\n✅ Sistema configurado com sucesso!")
        
    except Exception as e:
        logger.error(f"Erro durante a configuração: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
