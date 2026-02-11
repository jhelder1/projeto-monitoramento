import os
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
