from pathlib import Path
from config.settings import BASE_DIR, DIRECTORY_STRUCTURE

def create_directory_structure(logger):
    """Cria a estrutura de diretórios do projeto"""
    logger.info("Criando estrutura de diretórios...")
    
    for directory in DIRECTORY_STRUCTURE:
        path = BASE_DIR / directory
        path.mkdir(parents=True, exist_ok=True)
        logger.info(f'Diretório criado: {path}')
