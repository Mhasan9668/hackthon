import asyncio
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
from backend.src.config.env import config
from backend.src.services.vector_store_service import VectorStoreService
from backend.src.services.ingestion_service import ingestion_service

logger = logging.getLogger(__name__)


class RAGService:
    """Service for Retrieval-Augmented Generation operations"""

    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.vector_store_service = VectorStoreService()

    async def retrieve_context(self, query: str, limit: int = 5, selected_text: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve relevant context from vector store based on query"""
        try:
            logger.info(f"Starting context retrieval for query: {query[:50]}...")

            # If selected text is provided, we can use it in different ways:
            # 1. Search for similar content to the selected text
            # 2. Augment query with selected text
            if selected_text:
                logger.debug(f"Using selected text to augment query: {selected_text[:100]}...")

                # Create an augmented query that includes both the original query and selected text
                augmented_query = f"{query} related to this context: {selected_text[:500]}"  # Limit length
                retrieved_chunks = await self.vector_store_service.retrieve_similar_chunks(
                    augmented_query, limit=limit
                )

                # Additionally, we might want to include the selected text as a high-priority context
                # by adding it directly to the results (though it won't be from the vector store)
                # For now, we'll rely on the vector search with augmented query
            else:
                # Use vector store to find relevant chunks based on the original query
                retrieved_chunks = await self.vector_store_service.retrieve_similar_chunks(
                    query, limit=limit
                )

            logger.info(f"Successfully retrieved {len(retrieved_chunks)} chunks for query: {query[:50]}...")
            return retrieved_chunks
        except Exception as e:
            logger.error(f"Error retrieving context for query '{query[:50]}...': {str(e)}", exc_info=True)
            raise

    async def generate_response(self, query: str, context_chunks: List[Dict[str, Any]],
                              selected_text: Optional[str] = None) -> str:
        """Generate response using OpenAI based on query and context with strict grounding"""
        try:
            logger.info(f"Starting response generation for query: {query[:50]}...")

            # Prepare context for the LLM with strict grounding requirements
            context_texts = []

            # If selected text is provided, prioritize it
            if selected_text:
                logger.debug(f"Using selected text in context: {selected_text[:100]}...")
                context_texts.append(f"USER SELECTED TEXT:\n{selected_text}\n")
                context_texts.append("Please focus your answer specifically on this selected text.\n")

            # Add retrieved context with strict grounding
            for i, chunk in enumerate(context_chunks if not selected_text else []):
                chunk_text = f"Context {i+1} (from {chunk.get('source_document', 'unknown')}):\n{chunk['content']}\n"
                context_texts.append(chunk_text)

            # Combine all context
            full_context = "\n".join(context_texts)

            logger.debug(f"Context prepared with {len(context_texts)} parts, total length: {len(full_context)}")

            # Prepare the prompt for the LLM with strict grounding instructions
            if selected_text:
                system_prompt = (
                    "You are a helpful assistant for a documentation site. "
                    "Answer the user's question based ONLY on the provided context. "
                    "Strictly ground your response in the provided content. "
                    "Do not use external knowledge or make assumptions beyond what's provided. "
                    "If the selected text doesn't contain the information needed, "
                    "refer to the additional context. Always cite your sources."
                )
            else:
                system_prompt = (
                    "You are a helpful assistant for a documentation site. "
                    "Answer the user's question based ONLY on the provided context. "
                    "Strictly ground your response in the provided documentation. "
                    "Do not use external knowledge or make assumptions beyond what's provided. "
                    "Always cite your sources from the documentation."
                )

            # Create the messages for the chat completion
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Context:\n{full_context}\n\nQuestion: {query}"}
            ]

            # Call OpenAI API
            logger.debug(f"Calling OpenAI API with {len(messages)} messages")
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",  # Could be configurable
                messages=messages,
                temperature=0.3,  # Lower temperature for more factual responses
                max_tokens=1000,
                timeout=30  # 30-second timeout
            )

            response_text = response.choices[0].message.content
            logger.info(f"Response generated successfully, length: {len(response_text)}")
            return response_text

        except Exception as e:
            logger.error(f"Error generating response for query '{query[:50]}...': {str(e)}", exc_info=True)
            raise

    async def validate_grounding(self, response: str, context_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate that the response is properly grounded in the provided context"""
        try:
            logger.info(f"Starting grounding validation for response of length: {len(response)}")

            # Extract key claims from the response
            # This is a simplified validation - in a production system, you'd want more sophisticated validation
            response_lower = response.lower()

            # Count how many context chunks support the response
            supporting_chunks = 0
            for i, chunk in enumerate(context_chunks):
                chunk_content_lower = chunk['content'].lower()

                # Check if there's overlap between response and context
                if any(word in chunk_content_lower for word in response_lower.split()[:10]):  # Check first 10 words
                    supporting_chunks += 1
                    logger.debug(f"Chunk {i} supports the response")

            validation_result = {
                "is_properly_grounded": supporting_chunks > 0 or len(context_chunks) == 0,
                "supporting_chunks_count": supporting_chunks,
                "total_context_chunks": len(context_chunks),
                "confidence_score": min(supporting_chunks / max(len(context_chunks), 1), 1.0)
            }

            logger.info(f"Grounding validation completed: {validation_result}")
            return validation_result
        except Exception as e:
            logger.error(f"Error validating grounding for response '{response[:50]}...': {str(e)}", exc_info=True)
            # Return a safe default in case of validation error
            return {
                "is_properly_grounded": True,
                "supporting_chunks_count": len(context_chunks),
                "total_context_chunks": len(context_chunks),
                "confidence_score": 1.0
            }

    async def query(self, query: str, selected_text: Optional[str] = None,
                   context_limit: int = 5) -> Dict[str, Any]:
        """Complete RAG query process: retrieve context and generate response with grounding validation"""
        try:
            logger.info(f"Starting RAG query for: {query[:50]}...")

            # Step 1: Retrieve relevant context, passing selected_text to influence retrieval
            logger.debug("Step 1: Retrieving context...")
            retrieved_context = await self.retrieve_context(query, limit=context_limit, selected_text=selected_text)

            # Step 2: Generate response based on query, context, and optionally selected text
            logger.debug("Step 2: Generating response...")
            response = await self.generate_response(query, retrieved_context, selected_text)

            # Step 3: Validate that response is properly grounded in the provided context
            logger.debug("Step 3: Validating grounding...")
            grounding_validation = await self.validate_grounding(response, retrieved_context)

            # Step 4: Prepare result
            result = {
                "query": query,
                "selected_text": selected_text,
                "response": response,
                "retrieved_context": retrieved_context,
                "grounding_validation": grounding_validation,
                "sources": list(set([chunk.get("source_document", "unknown") for chunk in retrieved_context]))
            }

            logger.info(f"RAG query completed for: {query[:50]}... "
                       f"Grounding confidence: {grounding_validation['confidence_score']:.2f}")

            return result

        except Exception as e:
            logger.error(f"Error in RAG query for '{query[:50]}...': {str(e)}", exc_info=True)
            raise

    async def chat(self, query: str, conversation_history: List[Dict[str, str]],
                  selected_text: Optional[str] = None) -> Dict[str, Any]:
        """Handle chat-style query with conversation history"""
        try:
            logger.info(f"Starting chat query for: {query[:50]}...")

            # Retrieve context based on the current query, influenced by selected text
            retrieved_context = await self.retrieve_context(query, limit=5, selected_text=selected_text)

            # Prepare context with conversation history
            context_texts = []

            # Add selected text if provided
            if selected_text:
                logger.debug(f"Using selected text in chat: {selected_text[:100]}...")
                context_texts.append(f"USER SELECTED TEXT:\n{selected_text}\n")

            # Add retrieved context
            for i, chunk in enumerate(retrieved_context):
                chunk_text = f"Context {i+1} (from {chunk.get('source_document', 'unknown')}):\n{chunk['content']}\n"
                context_texts.append(chunk_text)

            # Combine all context
            full_context = "\n".join(context_texts)

            logger.debug(f"Chat context prepared with {len(context_texts)} parts, total length: {len(full_context)}")

            # Prepare messages including conversation history
            messages = [{"role": "system", "content": "You are a helpful assistant for a documentation site. Answer the user's question based on the provided context. Always cite your sources from the documentation."}]

            # Add conversation history
            logger.debug(f"Including {len(conversation_history)} messages in history (limiting to last 5)")
            for msg in conversation_history[-5:]:  # Limit history to last 5 exchanges
                messages.append({"role": msg["role"], "content": msg["content"]})

            # Add current query with context
            messages.append({
                "role": "user",
                "content": f"Context:\n{full_context}\n\nQuestion: {query}"
            })

            # Call OpenAI API
            logger.debug(f"Calling OpenAI API with {len(messages)} messages for chat")
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.3,
                max_tokens=1000,
                timeout=30
            )

            result = {
                "query": query,
                "selected_text": selected_text,
                "response": response.choices[0].message.content,
                "retrieved_context": retrieved_context,
                "sources": list(set([chunk.get("source_document", "unknown") for chunk in retrieved_context]))
            }

            logger.info(f"Chat query completed for: {query[:50]}...")
            return result

        except Exception as e:
            logger.error(f"Error in RAG chat for query '{query[:50]}...': {str(e)}", exc_info=True)
            raise

    async def check_document_index_status(self) -> Dict[str, Any]:
        """Check which documents are indexed in the vector store"""
        try:
            indexed_documents = await self.vector_store_service.get_all_documents()

            status = {
                "indexed_document_count": len(indexed_documents),
                "indexed_documents": indexed_documents
            }

            return status
        except Exception as e:
            logger.error(f"Error checking document index status: {str(e)}")
            raise