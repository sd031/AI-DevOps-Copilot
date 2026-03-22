import boto3
import json
from typing import Dict, List, Optional, AsyncGenerator
import structlog
from app.core.config import settings

logger = structlog.get_logger()


class BedrockService:
    def __init__(self):
        self.client = boto3.client(
            service_name="bedrock-runtime",
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID or None,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY or None,
        )
        self.model_id = settings.BEDROCK_MODEL_ID
        
    async def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = None,
        temperature: float = None,
        context: Optional[List[Dict]] = None,
    ) -> str:
        try:
            max_tokens = max_tokens or settings.BEDROCK_MAX_TOKENS
            temperature = temperature or settings.BEDROCK_TEMPERATURE
            
            messages = []
            if context:
                messages.extend(context)
            
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages,
            }
            
            if system_prompt:
                body["system"] = system_prompt
            
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body),
            )
            
            response_body = json.loads(response["body"].read())
            
            if "content" in response_body and len(response_body["content"]) > 0:
                return response_body["content"][0]["text"]
            
            return response_body.get("completion", "")
            
        except Exception as e:
            logger.error("Bedrock API error", error=str(e))
            raise Exception(f"Failed to generate response: {str(e)}")
    
    async def stream_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = None,
        temperature: float = None,
        context: Optional[List[Dict]] = None,
    ) -> AsyncGenerator[str, None]:
        try:
            max_tokens = max_tokens or settings.BEDROCK_MAX_TOKENS
            temperature = temperature or settings.BEDROCK_TEMPERATURE
            
            messages = []
            if context:
                messages.extend(context)
            
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages,
            }
            
            if system_prompt:
                body["system"] = system_prompt
            
            response = self.client.invoke_model_with_response_stream(
                modelId=self.model_id,
                body=json.dumps(body),
            )
            
            stream = response.get("body")
            if stream:
                for event in stream:
                    chunk = event.get("chunk")
                    if chunk:
                        chunk_data = json.loads(chunk.get("bytes").decode())
                        
                        if chunk_data.get("type") == "content_block_delta":
                            delta = chunk_data.get("delta", {})
                            if delta.get("type") == "text_delta":
                                text = delta.get("text", "")
                                if text:
                                    yield text
                        
        except Exception as e:
            logger.error("Bedrock streaming error", error=str(e))
            raise Exception(f"Failed to stream response: {str(e)}")
    
    async def generate_with_rag(
        self,
        query: str,
        context_documents: List[str],
        system_prompt: Optional[str] = None,
    ) -> str:
        context_text = "\n\n".join([
            f"Document {i+1}:\n{doc}" 
            for i, doc in enumerate(context_documents)
        ])
        
        enhanced_prompt = f"""Based on the following context documents, please answer the question.

Context:
{context_text}

Question: {query}

Please provide a detailed answer based on the context provided. If the context doesn't contain enough information, acknowledge that and provide the best answer you can."""
        
        return await self.generate_response(
            prompt=enhanced_prompt,
            system_prompt=system_prompt,
        )


bedrock_service = BedrockService()
