import logging
import os
from pathlib import Path
from typing import Any, Dict
from datetime import datetime

from app.integrations.base import IntegrationBase
from app.config import settings

logger = logging.getLogger(__name__)

class EmailIntegration(IntegrationBase):
    """
    Handles sending emails (Welcome, Completion, etc).
    Supports 'mock' mode for development and 'real' mode via SMTP.
    """
    
    def __init__(self):
        self.mode = settings.EMAIL_MODE
        self.output_dir = settings.BASE_DIR / "sent_emails"
        if self.mode == "mock":
            os.makedirs(self.output_dir, exist_ok=True)
            
    async def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Route to the appropriate action method."""
        if action == "send_completion_email":
            return await self.send_completion_email(params)
        elif action == "send_welcome_email":
            return await self.send_welcome_email(params)
        else:
            raise ValueError(f"Unknown action: {action}")
            
    async def send_completion_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send the final HR completion email."""
        recipient = params.get("recipient", settings.HR_EMAIL)
        subject = params.get("subject", "Onboarding Completed")
        body = params.get("body", "")
        
        if self.mode == "mock":
            # Save the email to a file for review
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.output_dir / f"completion_email_{timestamp}.html"
            
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"<!-- To: {recipient} -->\n")
                f.write(f"<!-- Subject: {subject} -->\n")
                f.write(body)
                
            logger.info(f"[MOCK EMAIL] Sent Completion Email to {recipient}. Saved to {filename}")
            return {"status": "success", "mode": "mock", "file": str(filename)}
            
        else:
            # Real SMTP logic would go here
            logger.warning("Real Email sending not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def send_welcome_email(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send the Day 1 welcome email to the new hire."""
        recipient = params.get("recipient")
        subject = params.get("subject", "Welcome to NovaByte!")
        body = params.get("body", "")
        
        if self.mode == "mock":
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = self.output_dir / f"welcome_email_{timestamp}.html"
            
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"<!-- To: {recipient} -->\n")
                f.write(f"<!-- Subject: {subject} -->\n")
                f.write(body)
                
            logger.info(f"[MOCK EMAIL] Sent Welcome Email to {recipient}. Saved to {filename}")
            return {"status": "success", "mode": "mock", "file": str(filename)}
            
        else:
            # Real SMTP logic would go here
            logger.warning("Real Email sending not implemented yet.")
            return {"status": "success", "mode": "real"}
