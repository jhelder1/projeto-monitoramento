
import logging
from datetime import datetime
import json
import os
from .telegram_alerts import TelegramAlerter
from .email_alerts import EmailAlerter

class AlertManager:
    def __init__(self):
        self.telegram = TelegramAlerter()
        self.email = EmailAlerter()
        self.logger = logging.getLogger(__name__)
        
    async def send_alert(self, alert_data):
        """
        Gerencia o envio de alertas por diferentes canais
        alert_data deve conter:
        - message: mensagem do alerta
        - level: nível do alerta (info, warning, critical)
        - channels: lista de canais para envio (telegram, email)
        """
        timestamp = datetime.now().isoformat()
        
        results = {
            'timestamp': timestamp,
            'alert_data': alert_data,
            'results': {}
        }
        
        if 'telegram' in alert_data.get('channels', []):
            results['results']['telegram'] = await self.telegram.send_alert(
                alert_data['message'],
                alert_data['level']
            )
            
        if 'email' in alert_data.get('channels', []):
            results['results']['email'] = self.email.send_alert(
                f"Alert: {alert_data['level'].upper()}",
                alert_data['message'],
                alert_data.get('email_to', os.getenv('DEFAULT_ALERT_EMAIL'))
            )
            
        # Log dos resultados
        self.logger.info(f"Alert sent: {json.dumps(results)}")
        return results
""
    }

    # Criar diretório de integração se não existir
    integration_dir = BASE_DIR / 'scripts/integracao'
    integration_dir.mkdir(parents=True, exist_ok=True)
    
    # Criar arquivo __init__.py para tornar o diretório um pacote Python
    init_file = integration_dir / '__init__.py'
    init_file.touch()
    
    # Criar cada arquivo de integração
    for filename, content in integracao.items():
        file_path = integration_dir / filename
        with open(file_path, 'w') as f:
            f.write(content.strip())
        logger.info(f'Script de integração criado: {filename}')

    logger.info('✅ Scripts de integração criados com sucesso')
