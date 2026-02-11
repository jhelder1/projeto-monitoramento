import os
from pathlib import Path
from config.settings import BASE_DIR

def create_utility_scripts(logger):
    """Cria scripts utilitários"""
    utils = {
        'backup.sh': """#!/bin/bash
BACKUP_DIR="/monitoramento/backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/data_backup.tar.gz /monitoramento/data
""",
        'health_check.sh': """#!/bin/bash
for service in $(docker ps --format {{.Names}}); do
    echo "Checking $service..."
    docker inspect $service | grep Status
done
"""
    }

    utils_dir = BASE_DIR / 'scripts/utils'
    utils_dir.mkdir(parents=True, exist_ok=True)
    
    for filename, content in utils.items():
        file_path = utils_dir / filename
        with open(file_path, 'w') as f:
            f.write(content.strip())
        os.chmod(file_path, 0o755)
        logger.info(f'Script utilitário criado: {filename}')
