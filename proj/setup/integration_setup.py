from pathlib import Path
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
