#!/bin/bash
BACKUP_DIR="/monitoramento/backups/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/data_backup.tar.gz /monitoramento/data