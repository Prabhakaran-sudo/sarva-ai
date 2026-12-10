from config.settings import S

_model = None


def embed(texts):
    global _model
    if _model is None:
        from fastembed import TextEmbedding  # downloads the model on first use
        _model = TextEmbedding(model_name=S.EMBED_MODEL)
    return [v.tolist() for v in _model.embed(texts)]
