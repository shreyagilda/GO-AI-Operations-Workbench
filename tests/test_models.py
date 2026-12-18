from goai.models import detect_image

def test_model_adapter_is_callable():
    # Actual inference is integration-tested with model weights installed.
    assert callable(detect_image)
