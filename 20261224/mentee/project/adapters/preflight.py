"""Day05: 장치·DB·모델 계약 검사. 실제 LLM 호출은 하지 않는다."""
from app.services.errors import ServiceError
from deployment_support import check_device, read_contract, device_name

def require_device(settings):
    try:
        return check_device(device_name())
    except ValueError:
        raise ServiceError('CONFIG_INVALID') from None
    except Exception:
        raise ServiceError('GPU_UNAVAILABLE' if device_name() == 'cuda:0' else 'CONFIG_INVALID') from None

def preflight(settings, repo):
    state = repo.preflight()
    device = require_device(settings)
    if not state['eligible_vectors']:
        raise ServiceError('EMBEDDING_UNAVAILABLE','no_eligible_vectors')
    try:
        contract = read_contract()
    except Exception:
        raise ServiceError('CONFIG_INVALID','model_contract') from None
    return {**state, 'device': device,
            'gpu': device if device == 'cuda:0' else 'not_used',
            'embedding_model': settings.embedding_model,
            'embedding_revision': contract['e5']['revision'],
            'reranker_model': settings.reranker_model,
            'reranker_revision': contract['reranker']['revision'],
            'llm':'configured' if settings.llm_configured else 'disabled','llm_live_verified':False}
