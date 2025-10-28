"""LLM configuration and key management service."""

import os
import json
import time
import asyncio
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, or_, func
from sqlalchemy.orm import selectinload
from app.models import (
    User, LlmConfig, LlmAdminDefaults, LlmUserAccess, LlmAuditLog,
    LlmProvider, ResponseFormat, AuditAction
)
from app.core.security import hash_password
import logging
import httpx

logger = logging.getLogger(__name__)


class LlmKeyVault:
    """Secure key storage using Fernet encryption."""
    
    def __init__(self):
        # Get encryption key from environment or generate one
        key = os.getenv("LLM_VAULT_KEY")
        if not key:
            # Generate a key for development (in production, use a proper key management system)
            key = Fernet.generate_key().decode()
            logger.warning("No LLM_VAULT_KEY found, using generated key (not suitable for production)")
        
        if isinstance(key, str):
            key = key.encode()
        
        self.cipher = Fernet(key)
    
    def encrypt_key(self, api_key: str) -> str:
        """Encrypt an API key."""
        return self.cipher.encrypt(api_key.encode()).decode()
    
    def decrypt_key(self, encrypted_key: str) -> str:
        """Decrypt an API key."""
        return self.cipher.decrypt(encrypted_key.encode()).decode()
    
    def generate_vault_ref(self, user_id: str, provider: str) -> str:
        """Generate a vault reference."""
        return f"vault://secret/user-{user_id}-{provider}-key"


class LlmService:
    """Service for managing LLM configurations and API keys."""
    
    def __init__(self):
        self.vault = LlmKeyVault()
    
    async def test_connection(
        self,
        provider: LlmProvider,
        model: str,
        api_key: str,
        base_url: Optional[str] = None,
        extra_headers: Optional[Dict[str, str]] = None
    ) -> Tuple[bool, Optional[int], Optional[str]]:
        """
        Test LLM API connection.
        
        Returns:
            Tuple of (success, latency_ms, error_message)
        """
        start_time = time.time()
        
        try:
            # Build headers
            headers = {"Content-Type": "application/json"}
            if extra_headers:
                headers.update(extra_headers)
            
            # Provider-specific configuration
            if provider == LlmProvider.OPENAI:
                headers["Authorization"] = f"Bearer {api_key}"
                url = base_url or "https://api.openai.com/v1/chat/completions"
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": "Test"}],
                    "max_tokens": 5
                }
            
            elif provider == LlmProvider.ANTHROPIC:
                headers["x-api-key"] = api_key
                headers["anthropic-version"] = "2023-06-01"
                url = base_url or "https://api.anthropic.com/v1/messages"
                payload = {
                    "model": model,
                    "max_tokens": 5,
                    "messages": [{"role": "user", "content": "Test"}]
                }
            
            elif provider == LlmProvider.GOOGLE:
                url = base_url or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                url += f"?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": "Test"}]}],
                    "generationConfig": {"maxOutputTokens": 5}
                }
            
            else:
                # Generic provider (OpenRouter, custom, etc.)
                headers["Authorization"] = f"Bearer {api_key}"
                url = base_url or "https://openrouter.ai/api/v1/chat/completions"
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": "Test"}],
                    "max_tokens": 5
                }
            
            # Make test request
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                
                latency_ms = int((time.time() - start_time) * 1000)
                
                if response.status_code == 200:
                    return True, latency_ms, None
                else:
                    error_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                    return False, latency_ms, error_msg
        
        except Exception as e:
            latency_ms = int((time.time() - start_time) * 1000)
            return False, latency_ms, str(e)
    
    async def save_config(
        self,
        db: AsyncSession,
        user_id: str,
        provider: LlmProvider,
        model: str,
        api_key: str,
        base_url: Optional[str] = None,
        region: Optional[str] = None,
        deployment: Optional[str] = None,
        extra_headers: Optional[Dict[str, str]] = None,
        response_format: ResponseFormat = ResponseFormat.AUTO,
        daily_limit: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> LlmConfig:
        """Save user LLM configuration."""
        
        # Encrypt API key
        encrypted_key = self.vault.encrypt_key(api_key)
        vault_ref = self.vault.generate_vault_ref(user_id, provider.value)
        key_last_four = api_key[-4:] if len(api_key) >= 4 else "****"
        
        # Check if config exists
        result = await db.execute(
            select(LlmConfig).where(LlmConfig.user_id == user_id)
        )
        existing_config = result.scalar_one_or_none()
        
        if existing_config:
            # Update existing config
            existing_config.provider = provider
            existing_config.model = model
            existing_config.base_url = base_url
            existing_config.region = region
            existing_config.deployment = deployment
            existing_config.extra_headers = extra_headers
            existing_config.response_format = response_format
            existing_config.daily_limit = daily_limit
            existing_config.key_vault_ref = vault_ref
            existing_config.key_last_four = key_last_four
            existing_config.updated_at = datetime.utcnow()
            config = existing_config
            action = AuditAction.UPDATE
        else:
            # Create new config
            config = LlmConfig(
                user_id=user_id,
                provider=provider,
                model=model,
                base_url=base_url,
                region=region,
                deployment=deployment,
                extra_headers=extra_headers,
                response_format=response_format,
                daily_limit=daily_limit,
                key_vault_ref=vault_ref,
                key_last_four=key_last_four,
                is_active=True,
                usage_today=0,
                usage_this_month=0
            )
            db.add(config)
            action = AuditAction.CREATE
        
        # Store encrypted key (in production, use proper vault)
        # For now, store in a simple file-based vault
        await self._store_encrypted_key(vault_ref, encrypted_key)
        
        await db.commit()
        await db.refresh(config)
        
        # Log audit event
        await self._log_audit(
            db, user_id, action, "config", config.id,
            provider=provider, model=model,
            ip_address=ip_address, user_agent=user_agent, success=True
        )
        
        return config
    
    async def get_config(self, db: AsyncSession, user_id: str) -> Optional[LlmConfig]:
        """Get user LLM configuration."""
        result = await db.execute(
            select(LlmConfig).where(
                and_(LlmConfig.user_id == user_id, LlmConfig.is_active == True)
            )
        )
        return result.scalar_one_or_none()
    
    async def delete_config(
        self,
        db: AsyncSession,
        user_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> bool:
        """Delete user LLM configuration."""
        config = await self.get_config(db, user_id)
        if not config:
            return False
        
        # Delete encrypted key from vault
        await self._delete_encrypted_key(config.key_vault_ref)
        
        # Delete config
        await db.delete(config)
        await db.commit()
        
        # Log audit event
        await self._log_audit(
            db, user_id, AuditAction.DELETE, "config", config.id,
            provider=config.provider, model=config.model,
            ip_address=ip_address, user_agent=user_agent, success=True
        )
        
        return True
    
    async def _store_encrypted_key(self, vault_ref: str, encrypted_key: str):
        """Store encrypted key (simple file-based implementation)."""
        # In production, use HashiCorp Vault or AWS Secrets Manager
        vault_dir = "/tmp/llm_vault"
        os.makedirs(vault_dir, exist_ok=True)
        
        # Use hash of vault_ref as filename for security
        import hashlib
        filename = hashlib.sha256(vault_ref.encode()).hexdigest()
        filepath = os.path.join(vault_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(encrypted_key)
    
    async def _delete_encrypted_key(self, vault_ref: str):
        """Delete encrypted key from vault."""
        vault_dir = "/tmp/llm_vault"
        import hashlib
        filename = hashlib.sha256(vault_ref.encode()).hexdigest()
        filepath = os.path.join(vault_dir, filename)

        if os.path.exists(filepath):
            os.remove(filepath)

    async def _retrieve_encrypted_key(self, vault_ref: str) -> str:
        """Retrieve encrypted key from vault."""
        vault_dir = "/tmp/llm_vault"
        import hashlib
        filename = hashlib.sha256(vault_ref.encode()).hexdigest()
        filepath = os.path.join(vault_dir, filename)

        if not os.path.exists(filepath):
            raise ValueError(f"Encrypted key not found for vault reference: {vault_ref}")

        with open(filepath, 'r') as f:
            return f.read().strip()
    
    async def _log_audit(
        self,
        db: AsyncSession,
        user_id: str,
        action: AuditAction,
        resource_type: str,
        resource_id: Optional[str] = None,
        admin_user_id: Optional[str] = None,
        provider: Optional[LlmProvider] = None,
        model: Optional[str] = None,
        old_values: Optional[Dict] = None,
        new_values: Optional[Dict] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        success: bool = True,
        error_message: Optional[str] = None
    ):
        """Log audit event."""
        # Mask IP address for privacy (keep first 3 octets for IPv4)
        masked_ip = None
        if ip_address:
            parts = ip_address.split('.')
            if len(parts) == 4:  # IPv4
                masked_ip = f"{parts[0]}.{parts[1]}.{parts[2]}.xxx"
            else:  # IPv6 or other
                masked_ip = ip_address[:16] + "..."
        
        audit_log = LlmAuditLog(
            user_id=user_id,
            admin_user_id=admin_user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            provider=provider,
            model=model,
            old_values=old_values,
            new_values=new_values,
            ip_address=masked_ip,
            user_agent=user_agent[:500] if user_agent else None,
            success=success,
            error_message=error_message
        )
        
        db.add(audit_log)
        await db.commit()

    async def generate_interpretation(
        self,
        db: AsyncSession,
        user_id: str,
        chart_data: Dict[str, Any],
        include_sections: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate AI interpretation using user's LLM configuration.

        Args:
            db: Database session
            user_id: User ID
            chart_data: Chart data to interpret
            include_sections: Sections to include in interpretation

        Returns:
            Interpretation result with content and metadata
        """
        # Get user's LLM configuration
        config = await self.get_config(db, user_id)
        if not config or not config.is_active:
            return {
                "success": False,
                "error": "No active LLM configuration found"
            }

        # Retrieve and decrypt API key
        encrypted_key = await self._retrieve_encrypted_key(config.key_vault_ref)
        api_key = self.vault.decrypt_key(encrypted_key)

        try:
            # Generate interpretation using the configured provider
            result = await self._generate_with_provider(
                config.provider, api_key, config.model,
                chart_data, "interpretation"
            )

            # Log usage if successful
            if result.get("success"):
                await self._log_audit(
                    db, user_id, AuditAction.TEST, "interpretation",
                    provider=config.provider, model=config.model,
                    success=True
                )

                # Update usage tracking
                config.usage_today += 1
                config.last_used_at = datetime.utcnow()
                await db.commit()

            return result

        except Exception as e:
            logger.error(f"Error generating interpretation: {e}")
            await self._log_audit(
                db, user_id, AuditAction.TEST, "interpretation",
                provider=config.provider, model=config.model,
                success=False, error_message=str(e)
            )
            return {
                "success": False,
                "error": f"Failed to generate interpretation: {str(e)}"
            }

    async def generate_chat_response(
        self,
        db: AsyncSession,
        user_id: str,
        chart_data: Dict[str, Any],
        question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate AI chat response using user's LLM configuration.

        Args:
            db: Database session
            user_id: User ID
            chart_data: Chart data for context
            question: User's question
            conversation_history: Previous conversation messages

        Returns:
            Chat response result with content and metadata
        """
        # Get user's LLM configuration
        config = await self.get_config(db, user_id)
        if not config or not config.is_active:
            return {
                "success": False,
                "error": "No active LLM configuration found"
            }

        # Retrieve and decrypt API key
        encrypted_key = await self._retrieve_encrypted_key(config.key_vault_ref)
        api_key = self.vault.decrypt_key(encrypted_key)

        try:
            # Generate chat response using the configured provider
            result = await self._generate_with_provider(
                config.provider, api_key, config.model,
                {"chart_data": chart_data, "question": question, "history": conversation_history or []},
                "chat"
            )

            # Log usage if successful
            if result.get("success"):
                await self._log_audit(
                    db, user_id, AuditAction.TEST, "chat",
                    provider=config.provider, model=config.model,
                    success=True
                )

                # Update usage tracking
                config.usage_today += 1
                config.last_used_at = datetime.utcnow()
                await db.commit()

            return result

        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            await self._log_audit(
                db, user_id, AuditAction.TEST, "chat",
                provider=config.provider, model=config.model,
                success=False, error_message=str(e)
            )
            return {
                "success": False,
                "error": f"Failed to generate chat response: {str(e)}"
            }

    async def generate_compatibility_analysis(
        self,
        db: AsyncSession,
        user_id: str,
        primary_chart_data: Dict[str, Any],
        partner_chart_data: Dict[str, Any],
        analysis_focus: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate AI compatibility analysis between two charts.

        Args:
            db: Database session
            user_id: User ID
            primary_chart_data: Primary person's chart data
            partner_chart_data: Partner's chart data
            analysis_focus: Areas to focus on (emotional, intellectual, etc.)

        Returns:
            Compatibility analysis result with content and metadata
        """
        # Get user's LLM configuration
        config = await self.get_config(db, user_id)
        if not config or not config.is_active:
            return {
                "success": False,
                "error": "No active LLM configuration found"
            }

        # Retrieve and decrypt API key
        encrypted_key = await self._retrieve_encrypted_key(config.key_vault_ref)
        api_key = self.vault.decrypt_key(encrypted_key)

        try:
            # Generate compatibility analysis using the configured provider
            result = await self._generate_with_provider(
                config.provider, api_key, config.model,
                {
                    "primary_chart": primary_chart_data,
                    "partner_chart": partner_chart_data,
                    "focus_areas": analysis_focus or []
                },
                "compatibility"
            )

            # Log usage if successful
            if result.get("success"):
                await self._log_audit(
                    db, user_id, AuditAction.TEST, "compatibility",
                    provider=config.provider, model=config.model,
                    success=True
                )

                # Update usage tracking
                config.usage_today += 1
                config.last_used_at = datetime.utcnow()
                await db.commit()

            return result

        except Exception as e:
            logger.error(f"Error generating compatibility analysis: {e}")
            await self._log_audit(
                db, user_id, AuditAction.TEST, "compatibility",
                provider=config.provider, model=config.model,
                success=False, error_message=str(e)
            )
            return {
                "success": False,
                "error": f"Failed to generate compatibility analysis: {str(e)}"
            }

    async def _generate_with_provider(
        self,
        provider: LlmProvider,
        api_key: str,
        model: str,
        data: Dict[str, Any],
        request_type: str
    ) -> Dict[str, Any]:
        """
        Generate content using the specified provider.

        Args:
            provider: LLM provider enum
            api_key: Decrypted API key
            model: Model name
            data: Request data (chart_data for interpretation, or combined data for chat)
            request_type: "interpretation" or "chat"

        Returns:
            Generation result with content and metadata
        """
        try:
            if provider == LlmProvider.OPENROUTER:
                return await self._generate_openrouter(api_key, model, data, request_type)
            elif provider == LlmProvider.OPENAI:
                return await self._generate_openai(api_key, model, data, request_type)
            elif provider == LlmProvider.ANTHROPIC:
                return await self._generate_anthropic(api_key, model, data, request_type)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported provider: {provider}"
                }
        except Exception as e:
            logger.error(f"Error in _generate_with_provider: {e}")
            return {
                "success": False,
                "error": f"Provider error: {str(e)}"
            }

    async def _generate_openrouter(
        self, api_key: str, model: str, data: Dict[str, Any], request_type: str
    ) -> Dict[str, Any]:
        """Generate content using OpenRouter API."""
        try:
            import openai

            client = openai.OpenAI(
                api_key=api_key,
                base_url="https://openrouter.ai/api/v1"
            )

            if request_type == "interpretation":
                prompt = self._build_interpretation_prompt(data)
            elif request_type == "chat":
                prompt = self._build_chat_prompt(data["chart_data"], data["question"], data["history"])
            elif request_type == "compatibility":
                prompt = self._build_compatibility_prompt(data["primary_chart"], data["partner_chart"], data["focus_areas"])
            else:
                raise ValueError(f"Unknown request type: {request_type}")

            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.7
            )

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0

            return {
                "success": True,
                "content": content,
                "model": model,
                "tokens": tokens,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"OpenRouter API error: {e}")
            return {
                "success": False,
                "error": f"OpenRouter API error: {str(e)}"
            }

    async def _generate_openai(
        self, api_key: str, model: str, data: Dict[str, Any], request_type: str
    ) -> Dict[str, Any]:
        """Generate content using OpenAI API."""
        try:
            import openai

            client = openai.OpenAI(api_key=api_key)

            if request_type == "interpretation":
                prompt = self._build_interpretation_prompt(data)
            elif request_type == "chat":
                prompt = self._build_chat_prompt(data["chart_data"], data["question"], data["history"])
            elif request_type == "compatibility":
                prompt = self._build_compatibility_prompt(data["primary_chart"], data["partner_chart"], data["focus_areas"])
            else:
                raise ValueError(f"Unknown request type: {request_type}")

            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000,
                temperature=0.7
            )

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0

            return {
                "success": True,
                "content": content,
                "model": model,
                "tokens": tokens,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return {
                "success": False,
                "error": f"OpenAI API error: {str(e)}"
            }

    async def _generate_anthropic(
        self, api_key: str, model: str, data: Dict[str, Any], request_type: str
    ) -> Dict[str, Any]:
        """Generate content using Anthropic API."""
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=api_key)

            if request_type == "interpretation":
                prompt = self._build_interpretation_prompt(data)
            elif request_type == "chat":
                prompt = self._build_chat_prompt(data["chart_data"], data["question"], data["history"])
            elif request_type == "compatibility":
                prompt = self._build_compatibility_prompt(data["primary_chart"], data["partner_chart"], data["focus_areas"])
            else:
                raise ValueError(f"Unknown request type: {request_type}")

            response = client.messages.create(
                model=model,
                max_tokens=2000,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text
            tokens = response.usage.input_tokens + response.usage.output_tokens

            return {
                "success": True,
                "content": content,
                "model": model,
                "tokens": tokens,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return {
                "success": False,
                "error": f"Anthropic API error: {str(e)}"
            }

    def _build_interpretation_prompt(self, chart_data: Dict[str, Any]) -> str:
        """Build prompt for chart interpretation."""
        prompt = """Provide a comprehensive Vedic astrology interpretation of this birth chart:

Chart Data:
"""

        # Add birth info
        if "birth_info" in chart_data:
            birth_info = chart_data["birth_info"]
            prompt += f"Name: {birth_info.get('name', 'Unknown')}\n"
            prompt += f"Date: {birth_info.get('date', 'Unknown')}\n"
            prompt += f"Time: {birth_info.get('time', 'Unknown')}\n"
            prompt += f"Location: {birth_info.get('location', 'Unknown')}\n\n"

        # Add planetary positions
        if "planets" in chart_data:
            prompt += "Planetary Positions:\n"
            planets = chart_data["planets"]
            if isinstance(planets, list):
                # Handle list format (from frontend)
                for planet_data in planets:
                    name = planet_data.get('name', 'Unknown')
                    sign = planet_data.get('sign', 'Unknown')
                    longitude = planet_data.get('sidereal_longitude', planet_data.get('longitude', 0))
                    prompt += f"  {name}: {sign} {longitude:.2f}°\n"
            elif isinstance(planets, dict):
                # Handle dict format (legacy)
                for planet, data in planets.items():
                    prompt += f"  {planet}: {data.get('sign', 'Unknown')} {data.get('longitude', 0):.2f}°\n"
            prompt += "\n"

        prompt += """Please provide interpretation covering:
1. **Personality & Character** - Based on Ascendant and Moon
2. **Mental Nature** - Based on Mercury and Moon
3. **Career & Profession** - Based on 10th house and its lord
4. **Relationships** - Based on 7th house and Venus
5. **Health & Vitality** - Based on 6th house and Mars
6. **Wealth & Resources** - Based on 2nd and 11th houses
7. **Discipline & Karma** - Based on Saturn
8. **Key Life Themes** - Based on overall chart patterns

Be specific with planetary positions and astrological principles."""

        return prompt

    def _build_chat_prompt(self, chart_data: Dict[str, Any], question: str, history: List[Dict[str, str]]) -> str:
        """Build prompt for chat response."""
        prompt = f"""You are an expert Vedic astrologer. Answer the following question about this birth chart:

Chart Data:
"""

        # Add birth info
        if "birth_info" in chart_data:
            birth_info = chart_data["birth_info"]
            prompt += f"Name: {birth_info.get('name', 'Unknown')}\n"
            prompt += f"Date: {birth_info.get('date', 'Unknown')}\n"
            prompt += f"Time: {birth_info.get('time', 'Unknown')}\n"
            prompt += f"Location: {birth_info.get('location', 'Unknown')}\n\n"

        # Add planetary positions
        if "planets" in chart_data:
            prompt += "Planetary Positions:\n"
            planets = chart_data["planets"]
            if isinstance(planets, list):
                # Handle list format (from frontend)
                for planet_data in planets:
                    name = planet_data.get('name', 'Unknown')
                    sign = planet_data.get('sign', 'Unknown')
                    longitude = planet_data.get('sidereal_longitude', planet_data.get('longitude', 0))
                    prompt += f"  {name}: {sign} {longitude:.2f}°\n"
            elif isinstance(planets, dict):
                # Handle dict format (legacy)
                for planet, data in planets.items():
                    prompt += f"  {planet}: {data.get('sign', 'Unknown')} {data.get('longitude', 0):.2f}°\n"
            prompt += "\n"

        # Add conversation history
        if history:
            prompt += "Previous Conversation:\n"
            for msg in history[-5:]:  # Last 5 messages for context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                prompt += f"{role.title()}: {content}\n"
            prompt += "\n"

        prompt += f"Question: {question}\n\n"
        prompt += "Please provide a detailed answer based on Vedic astrology principles and the chart data above."

        return prompt

    def _build_compatibility_prompt(
        self,
        primary_chart: Dict[str, Any],
        partner_chart: Dict[str, Any],
        focus_areas: List[str]
    ) -> str:
        """Build prompt for compatibility analysis."""
        prompt = """Provide a comprehensive Vedic astrology compatibility analysis between these two birth charts:

PRIMARY PERSON'S CHART:
"""

        # Add primary person's birth info
        if "birth_info" in primary_chart:
            birth_info = primary_chart["birth_info"]
            prompt += f"Name: {birth_info.get('name', 'Person 1')}\n"
            prompt += f"Date: {birth_info.get('date', 'Unknown')}\n"
            prompt += f"Time: {birth_info.get('time', 'Unknown')}\n"
            prompt += f"Location: {birth_info.get('location', 'Unknown')}\n\n"

        # Add primary person's planetary positions
        if "planets" in primary_chart:
            prompt += "Planetary Positions:\n"
            planets = primary_chart["planets"]
            if isinstance(planets, list):
                for planet_data in planets:
                    name = planet_data.get('name', 'Unknown')
                    sign = planet_data.get('sign', 'Unknown')
                    longitude = planet_data.get('sidereal_longitude', planet_data.get('longitude', 0))
                    prompt += f"  {name}: {sign} {longitude:.2f}°\n"
            elif isinstance(planets, dict):
                for planet, data in planets.items():
                    prompt += f"  {planet}: {data.get('sign', 'Unknown')} {data.get('longitude', 0):.2f}°\n"
            prompt += "\n"

        prompt += """
PARTNER'S CHART:
"""

        # Add partner's birth info
        if "birth_info" in partner_chart:
            birth_info = partner_chart["birth_info"]
            prompt += f"Name: {birth_info.get('name', 'Person 2')}\n"
            prompt += f"Date: {birth_info.get('date', 'Unknown')}\n"
            prompt += f"Time: {birth_info.get('time', 'Unknown')}\n"
            prompt += f"Location: {birth_info.get('location', 'Unknown')}\n\n"

        # Add focus areas if specified
        if focus_areas:
            prompt += f"Focus Areas: {', '.join(focus_areas)}\n\n"

        prompt += """Please provide a detailed compatibility analysis covering:

1. **Overall Compatibility Score** (1-10 scale with explanation)
2. **Emotional Compatibility** - Moon signs, emotional needs, nurturing styles
3. **Intellectual Compatibility** - Mercury positions, communication styles, mental approach
4. **Physical/Attraction Compatibility** - Mars and Venus positions, physical chemistry
5. **Spiritual Compatibility** - Jupiter positions, life philosophy, growth potential
6. **Relationship Dynamics** - 7th house analysis, relationship patterns
7. **Challenges & Growth Areas** - Potential conflicts and how to overcome them
8. **Long-term Potential** - Marriage compatibility, family life, shared goals
9. **Remedial Suggestions** - Gemstones, mantras, or practices to enhance compatibility

Use traditional Vedic astrology principles including:
- Guna Milan (Ashtakoot matching)
- Manglik Dosha analysis
- Planetary aspects between charts
- House overlays and synastry
- Dasha compatibility

Be specific about planetary positions and provide practical relationship advice."""

        return prompt
