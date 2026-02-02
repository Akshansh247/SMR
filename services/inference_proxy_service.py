"""
Inference proxy service for forwarding requests to downstream services.

This service handles:
1. Request transformation from Smart Router format to service-specific formats
2. Proper authentication header forwarding
3. Response transformation and error handling
4. Latency tracking for metrics
"""
import logging
import time
from typing import Optional, Dict, Any, Tuple
import httpx

from models.request_models import SmartRouterRequest, TaskType
from models.database_models import ServiceMetricsDB

logger = logging.getLogger(__name__)

# Mapping of task types to their API endpoints
TASK_ENDPOINT_MAP = {
    TaskType.ASR: "/api/v1/asr/inference",
    TaskType.TTS: "/api/v1/tts/inference",
    TaskType.NMT: "/api/v1/nmt/inference",
    TaskType.NER: "/api/v1/ner/inference",
    TaskType.LLM: "/api/v1/llm/inference",
    TaskType.LANGUAGE_DETECTION: "/api/v1/language-detection/inference",
    TaskType.SPEAKER_DIARIZATION: "/api/v1/speaker-diarization/inference",
    TaskType.PIPELINE: "/api/v1/pipeline/inference",
}

# Default options for each service type
DEFAULT_ASR_OPTIONS = {
    "preProcessors": [],
    "postProcessors": ["itn"],
    "transcriptionFormat": "transcript",
    "bestTokenCount": 0
}

DEFAULT_TTS_OPTIONS = {
    "gender": "female",
    "audioFormat": "wav",
    "samplingRate": 22050,
    "encoding": "base64"
}

DEFAULT_NMT_OPTIONS = {}


class InferenceProxyService:
    """
    Service for proxying inference requests to downstream services.

    Handles request/response transformation between Smart Router's unified format
    and each downstream service's specific API format.
    """

    def __init__(self, timeout: float = 300.0):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)

    async def forward_request(
        self,
        request: SmartRouterRequest,
        service: ServiceMetricsDB,
        auth_headers: Optional[Dict[str, str]] = None,
        user_id: Optional[int] = None,
        api_key_id: Optional[int] = None
    ) -> Tuple[Dict[str, Any], float]:
        """
        Forward inference request to the selected service.

        Args:
            request: Smart Router request with unified format
            service: Selected service with endpoint info
            auth_headers: Optional authentication headers to forward
            user_id: User ID for downstream service authentication
            api_key_id: API key ID for downstream service authentication

        Returns:
            Tuple of (response_data, inference_latency_ms)
        """
        start_time = time.time()

        # Build the target URL
        endpoint = service.endpoint.rstrip("/")
        api_path = TASK_ENDPOINT_MAP.get(request.config.taskType, "/api/v1/inference")
        target_url = f"{endpoint}{api_path}"

        # Build request body based on task type
        request_body = self._transform_request(request, service.service_id)

        # Build headers with authentication
        headers = self._build_headers(auth_headers, user_id, api_key_id, service.service_id)

        logger.info(
            f"Forwarding {request.config.taskType.value} request to {target_url} "
            f"with service_id={service.service_id}"
        )
        logger.debug(f"Request body: {request_body}")

        try:
            response = await self.client.post(
                target_url,
                json=request_body,
                headers=headers
            )

            inference_latency = (time.time() - start_time) * 1000

            if response.status_code >= 400:
                error_detail = self._extract_error_detail(response)
                logger.error(
                    f"Service {service.service_id} returned error {response.status_code}: {error_detail}"
                )
                raise InferenceServiceError(
                    status_code=response.status_code,
                    message=error_detail,
                    service_id=service.service_id
                )

            response_data = response.json()

            # Transform response to unified format
            unified_response = self._transform_response(
                response_data,
                request.config.taskType
            )

            logger.info(
                f"Inference completed in {inference_latency:.2f}ms from {service.service_id}"
            )

            return unified_response, inference_latency

        except httpx.TimeoutException:
            inference_latency = (time.time() - start_time) * 1000
            logger.error(f"Request to {target_url} timed out after {inference_latency:.2f}ms")
            raise InferenceServiceError(
                status_code=504,
                message=f"Service timeout after {inference_latency:.0f}ms",
                service_id=service.service_id
            )

        except httpx.RequestError as e:
            inference_latency = (time.time() - start_time) * 1000
            logger.error(f"Request to {target_url} failed: {e}")
            raise InferenceServiceError(
                status_code=503,
                message=f"Service connection error: {str(e)}",
                service_id=service.service_id
            )

    def _build_headers(
        self,
        auth_headers: Optional[Dict[str, str]],
        user_id: Optional[int],
        api_key_id: Optional[int],
        service_id: str
    ) -> Dict[str, str]:
        """Build headers for downstream service request."""
        headers = {
            "Content-Type": "application/json",
            "X-Smart-Router": "true",
            "X-Selected-Service": service_id,
        }

        # Add user/API key headers for downstream auth bypass
        if user_id is not None:
            headers["X-User-ID"] = str(user_id)
        if api_key_id is not None:
            headers["X-API-Key-ID"] = str(api_key_id)

        # Forward any additional auth headers
        if auth_headers:
            headers.update(auth_headers)

        return headers

    def _transform_request(
        self,
        request: SmartRouterRequest,
        service_id: str
    ) -> Dict[str, Any]:
        """
        Transform Smart Router request to service-specific format.

        Each downstream service has its own API format. This method handles
        the transformation based on task type.
        """
        task_type = request.config.taskType

        if task_type == TaskType.ASR:
            return self._transform_asr_request(request, service_id)
        elif task_type == TaskType.NMT:
            return self._transform_nmt_request(request, service_id)
        elif task_type == TaskType.TTS:
            return self._transform_tts_request(request, service_id)
        else:
            # Generic transformation for other task types
            return self._transform_generic_request(request, service_id)

    def _transform_asr_request(
        self,
        request: SmartRouterRequest,
        service_id: str
    ) -> Dict[str, Any]:
        """
        Transform to ASR service format.

        ASR expects:
        {
            "audio": [{"audioContent": "...", "audioUri": "..."}],
            "config": {
                "serviceId": "...",
                "language": {"sourceLanguage": "en"},
                "preProcessors": [],
                "postProcessors": ["itn"],
                "transcriptionFormat": "transcript",
                "bestTokenCount": 0
            }
        }
        """
        options = request.options or {}

        config = {
            "serviceId": service_id,
            "language": {
                "sourceLanguage": request.config.language.sourceLanguage,
            },
            "preProcessors": options.get("preProcessors", DEFAULT_ASR_OPTIONS["preProcessors"]),
            "postProcessors": options.get("postProcessors", DEFAULT_ASR_OPTIONS["postProcessors"]),
            "transcriptionFormat": options.get("transcriptionFormat", DEFAULT_ASR_OPTIONS["transcriptionFormat"]),
            "bestTokenCount": options.get("bestTokenCount", DEFAULT_ASR_OPTIONS["bestTokenCount"])
        }

        # Add optional fields
        if options.get("audioFormat"):
            config["audioFormat"] = options["audioFormat"]

        # Build audio array
        audio = []
        if request.audio:
            for audio_input in request.audio:
                audio_item = {}
                if audio_input.audioContent:
                    audio_item["audioContent"] = audio_input.audioContent
                if audio_input.audioUri:
                    audio_item["audioUri"] = str(audio_input.audioUri) if audio_input.audioUri else None
                if audio_item:
                    audio.append(audio_item)

        return {
            "audio": audio,
            "config": config
        }

    def _transform_nmt_request(
        self,
        request: SmartRouterRequest,
        service_id: str
    ) -> Dict[str, Any]:
        """
        Transform to NMT service format.

        NMT expects:
        {
            "input": [{"source": "text to translate"}],
            "config": {
                "serviceId": "...",
                "language": {
                    "sourceLanguage": "en",
                    "targetLanguage": "hi"
                }
            }
        }
        """
        config = {
            "serviceId": service_id,
            "language": {
                "sourceLanguage": request.config.language.sourceLanguage,
                "targetLanguage": request.config.language.targetLanguage or "en"
            }
        }

        # Add optional script codes if provided
        options = request.options or {}
        if options.get("sourceScriptCode"):
            config["language"]["sourceScriptCode"] = options["sourceScriptCode"]
        if options.get("targetScriptCode"):
            config["language"]["targetScriptCode"] = options["targetScriptCode"]

        # Build input array
        input_array = []
        if request.input:
            for text_input in request.input:
                input_array.append({"source": text_input.source})

        return {
            "input": input_array,
            "config": config
        }

    def _transform_tts_request(
        self,
        request: SmartRouterRequest,
        service_id: str
    ) -> Dict[str, Any]:
        """
        Transform to TTS service format.

        TTS expects:
        {
            "input": [{"source": "text to synthesize"}],
            "config": {
                "serviceId": "...",
                "language": {"sourceLanguage": "en"},
                "gender": "female",
                "audioFormat": "wav",
                "samplingRate": 22050,
                "encoding": "base64"
            }
        }
        """
        options = request.options or {}

        config = {
            "serviceId": service_id,
            "language": {
                "sourceLanguage": request.config.language.sourceLanguage,
            },
            "gender": options.get("gender", DEFAULT_TTS_OPTIONS["gender"]),
            "audioFormat": options.get("audioFormat", DEFAULT_TTS_OPTIONS["audioFormat"]),
            "samplingRate": options.get("samplingRate", DEFAULT_TTS_OPTIONS["samplingRate"]),
            "encoding": options.get("encoding", DEFAULT_TTS_OPTIONS["encoding"])
        }

        # Build input array
        input_array = []
        if request.input:
            for text_input in request.input:
                input_item = {"source": text_input.source}
                input_array.append(input_item)

        return {
            "input": input_array,
            "config": config
        }

    def _transform_generic_request(
        self,
        request: SmartRouterRequest,
        service_id: str
    ) -> Dict[str, Any]:
        """Generic request transformation for other task types."""
        config = {
            "serviceId": service_id,
            "language": {
                "sourceLanguage": request.config.language.sourceLanguage,
            }
        }

        if request.config.language.targetLanguage:
            config["language"]["targetLanguage"] = request.config.language.targetLanguage

        body: Dict[str, Any] = {"config": config}

        if request.audio:
            body["audio"] = [
                {k: v for k, v in audio.model_dump().items() if v is not None}
                for audio in request.audio
            ]
        elif request.input:
            body["input"] = [{"source": inp.source} for inp in request.input]

        if request.options:
            body["config"].update(request.options)

        return body

    def _transform_response(
        self,
        response_data: Dict[str, Any],
        task_type: TaskType
    ) -> Dict[str, Any]:
        """
        Transform service response to unified format.

        This ensures consistent response structure regardless of
        which downstream service handled the request.
        """
        if task_type == TaskType.ASR:
            return self._transform_asr_response(response_data)
        elif task_type == TaskType.NMT:
            return self._transform_nmt_response(response_data)
        elif task_type == TaskType.TTS:
            return self._transform_tts_response(response_data)
        else:
            return response_data

    def _transform_asr_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform ASR response to unified format."""
        # ASR returns: {"output": [{"source": "transcribed text"}]}
        return {
            "type": "asr",
            "output": response_data.get("output", []),
            "config": response_data.get("config")
        }

    def _transform_nmt_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform NMT response to unified format."""
        # NMT returns: {"output": [{"source": "original", "target": "translated"}]}
        return {
            "type": "nmt",
            "output": response_data.get("output", [])
        }

    def _transform_tts_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """Transform TTS response to unified format."""
        # TTS returns: {"audio": [{"audioContent": "base64..."}], "config": {...}}
        return {
            "type": "tts",
            "audio": response_data.get("audio", []),
            "config": response_data.get("config")
        }

    def _extract_error_detail(self, response: httpx.Response) -> str:
        """Extract error detail from response."""
        try:
            error_json = response.json()
            if isinstance(error_json, dict):
                # Handle {"detail": {"message": "...", "code": "..."}}
                detail = error_json.get("detail", {})
                if isinstance(detail, dict):
                    return detail.get("message", str(detail))
                return str(detail)
            return str(error_json)
        except Exception:
            return response.text[:500]

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


class InferenceServiceError(Exception):
    """Exception raised when downstream inference service fails."""

    def __init__(self, status_code: int, message: str, service_id: str):
        self.status_code = status_code
        self.message = message
        self.service_id = service_id
        super().__init__(f"Service {service_id} error ({status_code}): {message}")

